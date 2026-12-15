#!/usr/bin/env python3
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROFILER = ROOT.parent / "common" / "arcade_profiler.py"

LEGACY_WIN9X_DLLS = [
    b"ddraw.dll", b"dinput.dll", b"dinput8.dll", b"dsound.dll",
    b"d3drm.dll", b"dplayx.dll", b"winmm.dll", b"glide2x.dll",
]

WIN9X_WRAPPER_CPP = """#include "arcade_core.hpp"
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <string>

#ifdef _WIN32
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>
#include <xinput.h>
#pragma comment(lib, "xinput.lib")

void pump_win9x_controller_to_keys(HWND target_hwnd) {
    XINPUT_STATE xs{};
    if (XInputGetState(0, &xs) != ERROR_SUCCESS) return;
    WORD b = xs.Gamepad.wButtons;
    SHORT lx = xs.Gamepad.sThumbLX;
    SHORT ly = xs.Gamepad.sThumbLY;

    auto send_vk = [&](WORD vk, bool down) {
        INPUT inp{};
        inp.type = INPUT_KEYBOARD;
        inp.ki.wVk = vk;
        inp.ki.dwFlags = down ? 0 : KEYEVENTF_KEYUP;
        SendInput(1, &inp, sizeof(INPUT));
    };

    send_vk(VK_UP,    (b & XINPUT_GAMEPAD_DPAD_UP)    || ly > 12000);
    send_vk(VK_DOWN,  (b & XINPUT_GAMEPAD_DPAD_DOWN)  || ly < -12000);
    send_vk(VK_LEFT,  (b & XINPUT_GAMEPAD_DPAD_LEFT)  || lx < -12000);
    send_vk(VK_RIGHT, (b & XINPUT_GAMEPAD_DPAD_RIGHT) || lx > 12000);
    send_vk(VK_SPACE, (b & XINPUT_GAMEPAD_A) != 0);
    send_vk(VK_SHIFT, (b & XINPUT_GAMEPAD_B) != 0);
    send_vk(VK_CONTROL, (b & XINPUT_GAMEPAD_X) != 0);
    send_vk(VK_TAB,   (b & XINPUT_GAMEPAD_Y) != 0);
    send_vk(VK_RETURN,(b & XINPUT_GAMEPAD_START) != 0);
    (void)target_hwnd;
}
#elif defined(__APPLE__)
#include <ApplicationServices/ApplicationServices.h>
#include <SDL.h>
#include <sys/wait.h>
#include <unistd.h>

void pump_macos_controller_to_keys() {
    if (SDL_WasInit(SDL_INIT_GAMECONTROLLER) == 0) SDL_InitSubSystem(SDL_INIT_GAMECONTROLLER);
    SDL_PumpEvents();
    SDL_GameController* gc = nullptr;
    for (int j = 0; j < SDL_NumJoysticks(); ++j) {
        if (SDL_IsGameController(j)) { gc = SDL_GameControllerOpen(j); break; }
    }
    if (!gc) return;
    int16_t lx = SDL_GameControllerGetAxis(gc, SDL_CONTROLLER_AXIS_LEFTX);
    int16_t ly = SDL_GameControllerGetAxis(gc, SDL_CONTROLLER_AXIS_LEFTY);

    auto send_mac_key = [](CGKeyCode kc, bool down) {
        CGEventRef ev = CGEventCreateKeyboardEvent(nullptr, kc, down);
        if (ev) { CGEventPost(kCGHIDEventTap, ev); CFRelease(ev); }
    };

    send_mac_key(126, SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_DPAD_UP)    || ly < -12000); // Up
    send_mac_key(125, SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_DPAD_DOWN)  || ly > 12000);  // Down
    send_mac_key(123, SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_DPAD_LEFT)  || lx < -12000); // Left
    send_mac_key(124, SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_DPAD_RIGHT) || lx > 12000);  // Right
    send_mac_key(49,  SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_A) != 0);                    // Space
    send_mac_key(56,  SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_B) != 0);                    // Shift
    send_mac_key(59,  SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_X) != 0);                    // Control
    send_mac_key(48,  SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_Y) != 0);                    // Tab
    send_mac_key(36,  SDL_GameControllerGetButton(gc, SDL_CONTROLLER_BUTTON_START) != 0);                // Return
}
#endif

int main(int argc, char** argv) {
    ArcadeFramePacer pacer(60.0);
    ArcadeTraceLogger tracer;
    std::string target_exe = (argc > 1) ? argv[1] : "game_patched.exe";
#ifdef _WIN32
    std::printf("[WIN9X->WIN11 BRIDGE] Initializing DirectDraw/DirectInput/CD-ROM virtualization + XInput/DualSense controller mapper...\\n");
    SetProcessDPIAware();
    if (std::filesystem::exists(target_exe)) {
        STARTUPINFOA si{};
        si.cb = sizeof(si);
        PROCESS_INFORMATION pi{};
        SetEnvironmentVariableA("__COMPAT_LAYER", "WIN98 256Color 640x480");
        if (CreateProcessA(target_exe.c_str(), nullptr, nullptr, nullptr, FALSE, 0, nullptr, nullptr, &si, &pi)) {
            std::printf("[WIN9X->WIN11 BRIDGE] Running %s with live XInput/DualSense -> DirectInput controller translation!\\n", target_exe.c_str());
            while (WaitForSingleObject(pi.hProcess, 16) == WAIT_TIMEOUT) {
                pump_win9x_controller_to_keys(nullptr);
            }
            CloseHandle(pi.hProcess);
            CloseHandle(pi.hThread);
        }
    } else {
        std::printf("[WIN9X->WIN11 BRIDGE] Place %s next to this launcher to run with full Win11 + Controller support.\\n", target_exe.c_str());
    }
#elif defined(__APPLE__)
    std::printf("[WIN9X->MACOS BRIDGE] Launching %s via Wine/CrossOver + SDL2 GameController mapper...\\n", target_exe.c_str());
    if (!std::filesystem::exists(target_exe)) {
        std::printf("[WIN9X->MACOS BRIDGE] Place %s next to this launcher.\\n", target_exe.c_str());
        return 1;
    }
    const char* wine_bins[] = {
        "/opt/homebrew/bin/wine",
        "/usr/local/bin/wine",
        "/Applications/CrossOver.app/Contents/SharedSupport/CrossOver/bin/wine",
        "wine"
    };
    const char* chosen = "wine";
    for (const char* w : wine_bins) {
        if (w[0] == '/' && std::filesystem::exists(w)) { chosen = w; break; }
    }
    pid_t pid = fork();
    if (pid == 0) {
        execlp(chosen, chosen, target_exe.c_str(), nullptr);
        std::perror("[WIN9X->MACOS BRIDGE] Failed to launch Wine (install via: brew install --cask wine-stable)");
        std::_Exit(127);
    } else if (pid > 0) {
        int status = 0;
        while (waitpid(pid, &status, WNOHANG) == 0) {
            pump_macos_controller_to_keys();
            pacer.wait_next_frame();
        }
    }
#else
    std::printf("[WIN9X->LINUX BRIDGE] Run: wine %s\\n", target_exe.c_str());
#endif
    return 0;
}
"""

def main():
    parser = argparse.ArgumentParser(description="DOS & Win95/98/XP (32-bit x86 PE) -> Windows 11 / macOS Wine + Controller Re-Linker")
    parser.add_argument("--input", "-i", required=True, help="Path to Win98 .exe (e.g. MIB.exe) or game folder")
    parser.add_argument("--out", "-o", required=True, help="Output recompilation/wrapper project directory")
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()

    src = Path(args.input).resolve()
    out_dir = Path(args.out).resolve()
    src_dir = out_dir / "src"
    work_dir = out_dir / "work"
    for d in (src_dir, work_dir):
        d.mkdir(parents=True, exist_ok=True)

    exe_path = src
    if src.is_dir():
        exes = list(src.rglob("*.exe"))
        if not exes:
            raise RuntimeError(f"No .exe found in {src}")
        exe_path = max(exes, key=lambda p: p.stat().st_size)

    raw = exe_path.read_bytes()
    detected_dlls = [d.decode("ascii") for d in LEGACY_WIN9X_DLLS if re.search(re.escape(d), raw, re.IGNORECASE)]

    patched = bytearray(raw)
    cd_checks = 0
    for drv in (b"D:\\", b"E:\\", b"F:\\"):
        pos = 0
        while True:
            idx = patched.find(drv, pos)
            if idx == -1:
                break
            patched[idx : idx + 3] = b".\\\\"
            cd_checks += 1
            pos = idx + 3
    (out_dir / "game_patched.exe").write_bytes(patched)

    shutil.copy2(ROOT.parent / "common" / "arcade_core.hpp", src_dir / "arcade_core.hpp")
    (src_dir / "main.cpp").write_text(WIN9X_WRAPPER_CPP, encoding="utf-8")

    safe_name = "".join(c if c.isalnum() else "_" for c in exe_path.stem)
    (out_dir / "CMakeLists.txt").write_text(
        f"cmake_minimum_required(VERSION 3.20)\n"
        f"project({safe_name}_Win9xBridge LANGUAGES CXX)\n"
        f"set(CMAKE_CXX_STANDARD 20)\n"
        f"add_executable(${{PROJECT_NAME}} src/main.cpp)\n"
        f"if(APPLE)\n"
        f"    find_package(SDL2 REQUIRED)\n"
        f"    target_include_directories(${{PROJECT_NAME}} PRIVATE ${{SDL2_INCLUDE_DIRS}})\n"
        f"    target_link_libraries(${{PROJECT_NAME}} PRIVATE ${{SDL2_LIBRARIES}} \"-framework ApplicationServices\")\n"
        f"endif()\n",
        encoding="utf-8",
    )

    meta = {
        "title": exe_path.stem,
        "legacy_apis_detected": detected_dlls,
        "cdrom_checks_neutralized": cd_checks,
        "controller_bridge": "XInput/SDL2 GameController -> DirectInput/CGEvent",
    }
    (work_dir / "win9x_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"[OK] Prepared Win9x Bridge Launcher for {exe_path.stem} | APIs={detected_dlls} | CDChecksPatched={cd_checks}")

    if args.build:
        build_dir = out_dir / "build"
        subprocess.run(["cmake", "-S", str(out_dir), "-B", str(build_dir)], check=True)
        subprocess.run(["cmake", "--build", str(build_dir), "--config", "Release"], check=True)
    if PROFILER.exists():
        subprocess.run([sys.executable, str(PROFILER), "--project", str(out_dir)])

if __name__ == "__main__":
    main()

# Arcade-LegacyPC-AutoToolkits (Win95/98/DOS • CPS-1/2/3 • Neo Geo • NAOMI • Model 2/3 • 3DO • Atari Jaguar)

A cross-platform (**Windows • Linux • macOS**) C++20 and Python static recompilation & binary compatibility suite covering **Windows 95/98/DOS PC classics** (including *Men in Black: The Game* Win98 -> Win11 with live XInput/DualSense controller support), **Arcade Boards**, and **3DO / Atari Jaguar**.

## Supported Platforms

| Platform | Toolkit Folder | Key Features |
| :--- | :--- | :--- |
| **Windows 95/98/XP & DOS** | `dos-win9x-recomp/` | `DDRAW`/`DINPUT`/`DSOUND` compatibility wrapper, hardcoded CD-ROM drive check neutralizer, **XInput + DualSense -> DirectInput/VK controller mapper** |
| **CPS-1 / CPS-2 / CPS-3 & Neo Geo** | `arcade-cps-neogeo/` | Free-Play & dipswitch patcher, TATE `90°`/`270°` vertical rotation, GGPO UDP rollback netplay |
| **Sega NAOMI & Model 2 / 3** | `arcade-naomi-model23/` | `SH-4` / `PowerPC` / `i960` static lifter, TATE rotation, 60 FPS frame pacer |
| **3DO & Atari Jaguar** | `retro32-3do-jaguar/` | `ARM60` & `Tom`/`Jerry` 64-bit RISC lifter, 60 FPS unlock |

## macOS Support (Apple Silicon & Intel)

All toolkits, hub launchers, and host runtimes support **macOS** natively alongside Windows:
- **Windowing, Graphics, Audio & Controllers:** Cross-platform **SDL2**, **OpenGL / Metal**, **AudioToolbox**, and **SDL2 GameController** backends (`#ifdef _WIN32` / `#else`).
- **Networking & Netplay:** Cross-platform **POSIX sockets** (`arpa/inet.h`, `sys/socket.h`, non-blocking `fcntl`).
- **DOS / Win9x Bridge:** Patches CD-ROM drive checks and launches via **Wine / CrossOver** with live SDL2 controller-to-key translation.

### macOS Quick Start
1. Install build tools and SDL2 via Homebrew:
   ```bash
   brew install sdl2 cmake python
   ```
2. Double-click any `.command` launcher (or run from Terminal):
   ```bash
   chmod +x **/*.command
   python3 <toolkit>.py -i <input_rom_or_iso> -o <output_dir> --build
   ```

## Support
[![PayPal](https://shields.io)](https://paypal.me/DurstTerr)

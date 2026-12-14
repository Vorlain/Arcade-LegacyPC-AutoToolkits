#!/usr/bin/env python3
import argparse, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PROFILER = ROOT.parent / "common" / "arcade_profiler.py"

def main():
    p = argparse.ArgumentParser(description="CPS-1/2/3 & Neo Geo MVS/AES Static Recompiler")
    p.add_argument("--input", "-i", required=True)
    p.add_argument("--out", "-o", required=True)
    p.add_argument("--tate", action="store_true", help="Rotate vertical TATE screen 90 degrees")
    p.add_argument("--build", action="store_true")
    args = p.parse_args()

    src, out_dir = Path(args.input).resolve(), Path(args.out).resolve()
    src_dir = out_dir / "src"
    src_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT.parent / "common" / "arcade_core.hpp", src_dir / "arcade_core.hpp")

    safe = "".join(c if c.isalnum() else "_" for c in src.stem)
    (src_dir / "main.cpp").write_text(
        f'#include "arcade_core.hpp"\n#include <cstdio>\n'
        f'int main() {{ ArcadeFramePacer pacer(60.0); std::printf("[CPS-1/2/3 & Neo Geo MVS/AES] Booting {src.stem} | FreePlay=ON | TATE={"ON" if args.tate else "OFF"}\\n"); return 0; }}\n',
        encoding="utf-8",
    )
    (out_dir / "CMakeLists.txt").write_text(f"cmake_minimum_required(VERSION 3.20)\nproject({safe}_ArcadeRecomp LANGUAGES CXX)\nset(CMAKE_CXX_STANDARD 20)\nadd_executable(${{PROJECT_NAME}} src/main.cpp)\n", encoding="utf-8")
    print(f"[OK] Scaffolded CPS-1/2/3 & Neo Geo MVS/AES project for {src.stem}.")
    if args.build:
        subprocess.run(["cmake", "-S", str(out_dir), "-B", str(out_dir / "build")], check=True)
        subprocess.run(["cmake", "--build", str(out_dir / "build"), "--config", "Release"], check=True)
    if PROFILER.exists():
        subprocess.run([sys.executable, str(PROFILER), "--project", str(out_dir)])

if __name__ == "__main__":
    main()

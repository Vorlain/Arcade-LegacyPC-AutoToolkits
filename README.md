# Arcade-LegacyPC-AutoToolkits (Win95/98/DOS • CPS-1/2/3 • Neo Geo • NAOMI • Model 2/3 • 3DO • Atari Jaguar)

A cross-platform (**Windows • Linux • macOS**) C++20 and Python static recompilation & binary compatibility suite covering **Windows 95/98/DOS PC classics** (including *Men in Black: The Game* Win98 -> Win11 with live XInput/DualSense controller support), **Arcade Boards**, and **3DO / Atari Jaguar**.

## Supported Platforms

| Platform | Toolkit Folder | Key Features |
| :--- | :--- | :--- |
| **Windows 95/98/XP & DOS** | `dos-win9x-recomp/` | `DDRAW`/`DINPUT`/`DSOUND` compatibility wrapper, hardcoded CD-ROM drive check neutralizer, **XInput + DualSense -> DirectInput/VK controller mapper** |
| **CPS-1 / CPS-2 / CPS-3 & Neo Geo** | `arcade-cps-neogeo/` | Free-Play & dipswitch patcher, TATE `90°`/`270°` vertical rotation, GGPO UDP rollback netplay |
| **Sega NAOMI & Model 2 / 3** | `arcade-naomi-model23/` | `SH-4` / `PowerPC` / `i960` static lifter, TATE rotation, 60 FPS frame pacer |
| **3DO & Atari Jaguar** | `retro32-3do-jaguar/` | `ARM60` & `Tom`/`Jerry` 64-bit RISC lifter, 60 FPS unlock |

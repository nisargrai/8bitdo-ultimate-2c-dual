# 8BitDo Ultimate 2C Wireless — macOS + Android Bluetooth patch

A small, AI-assisted firmware add-on that fixes Bluetooth input interpretation on Android while preserving the native Xbox-style macOS support from [Alan Gomes' 8bitdo-macos project](https://github.com/Alan-Gomes/8bitdo-macos).

**Latest: v0.2 — recommended candidate for the tested setup.** Tested by Nisarg Rai on an M1 MacBook Air and Motorola Moto Pad 70 Pro. The author reported that v0.2 passed the macOS controller checks, the native Android gamepad test and Tomb Raider (2013) camera controls. This is an unofficial, hardware-tested experimental release, not broad device or game certification.

## Credit and dependency

This project **requires** the excellent original [Alan-Gomes/8bitdo-macos](https://github.com/Alan-Gomes/8bitdo-macos) project. It supplies the Xbox BLE emulation, input conversion, rumble support, original firmware image and USB flashing tools. All credit for those features goes to Alan Gomes. This repository contains only our additional descriptor patch generators; no third-party firmware binaries, upstream flasher source, or private backups are redistributed.

## What it fixes

After installing the original Mac patch, Android connected but showed a permanently pressed D-pad Up, swapped LT/RT and digital-only triggers. The v0.1 add-on corrected these problems, but subsequent testing revealed an additional issue: the right stick worked in a browser gamepad tester yet was unresponsive in a native Android tester and Tomb Raider (2013). v0.2 changes the right-stick usages to match Android's documented second-stick axes. Neither patch changes executable firmware code.

| Field | Original Mac patch | Dual v0.2 |
| --- | --- | --- |
| D-pad logical range | 0–8 | 1–8, retaining null state |
| Left trigger usage | Accelerator | Brake |
| Right trigger usage | Brake | Accelerator |
| Trigger logical maximum | 65535 | 1023 |
| Right stick horizontal | Rx (0x33) | Z (0x32) |
| Right stick vertical | Ry (0x34) | Rz (0x35) |
| Xbox BLE identity | 045E:0B22 | Unchanged |
| Input report length | 19 data bytes | Unchanged |
| Input conversion and rumble code | Upstream | Unchanged |

Binary comparison of the upstream image and v0.1 confirmed 64 changed bytes, confined to the descriptor, its length and CRC. v0.2 changes exactly six additional byte positions relative to v0.1: two HID stick usage bytes and four CRC bytes. The firmware length (74,780 bytes), report bit offsets, Xbox identity and executable code stay unchanged. Android's [controller input documentation](https://developer.android.com/games/sdk/game-controller/controller-input) explains the Brake/Gas trigger conventions and Z/RZ right-stick axes.

| Hardware / test | v0.1 | v0.2 |
| --- | --- | --- |
| M1 MacBook Air | Working | Passed |
| Moto Pad 70 Pro Bluetooth, D-pad and triggers | Working | Passed |
| Native Android right-stick test | Right stick movement not detected | Passed |
| Tomb Raider (2013) Android camera | Right stick unresponsive | Passed |

Results are from one physical controller and the author's testing; other devices and games may behave differently.

**Scope:** Bluetooth only. This does not fix Android USB or 2.4 GHz receiver compatibility. It is specifically for the Ultimate 2C Wireless model 0x301B, not similarly named wired, Switch or Ultimate C models. Vibration and other OS/controller combinations have not been comprehensively tested.

## Before you start

Modified firmware can brick hardware. Recovery is not guaranteed. If your controller works and you don't need this fix, don't flash it. Use a Mac, Python 3, Xcode command-line tools, a charged controller, and a reliable USB data cable. Read the [upstream flashing instructions and warnings](https://github.com/Alan-Gomes/8bitdo-macos#flashing) first. If needed, install command-line tools with `xcode-select --install`. Do not proceed if the bootloader is inaccessible or a checksum differs.

## Installation on macOS

### 1. Get the original project and Mac-patched firmware

If you already used Alan's patch, open your existing project folder in Terminal; you do not need to flash the original again. Otherwise:

```sh
git clone https://github.com/Alan-Gomes/8bitdo-macos.git
cd 8bitdo-macos
curl -fL -o ultimate2c-1.06beta-xbox-full.dat https://github.com/Alan-Gomes/8bitdo-macos/releases/download/0.02/ultimate2c-1.06beta-xbox-full.dat
```

Verify the source:

```sh
shasum -a 256 ultimate2c-1.06beta-xbox-full.dat
```

Expected: `18e2c710def1832177b17dbade1f81b9f2aa8c11bf7e5ce71567d0e6d05f34c1`. Keep this file for rollback.

### 2. Download the add-on and generate the dual firmware

Download [dual_compat_v01.py](./dual_compat_v01.py) and [dual_compat_v02.py](./dual_compat_v02.py) using each file's Raw/download button and put both in the upstream 8bitdo-macos folder. From that folder, generate v0.1 first, then v0.2:

If you already have a verified v0.1 image, skip the first Python command. The generators refuse to overwrite existing output files.

```sh
python3 dual_compat_v01.py ultimate2c-1.06beta-xbox-full.dat ultimate2c-dual-v01.dat
python3 dual_compat_v02.py ultimate2c-dual-v01.dat ultimate2c-dual-v02.dat
shasum -a 256 ultimate2c-dual-v0*.dat
```

Expected SHA-256 values:

- v0.1: `ef9a731364e7c0452d57c13e8016481350f4de3b2fc6164a476d4d888e8ac14c`
- v0.2: `72953798fd2c1e1fdcc515f4b0b55297ef3223d6281124fd1a82596e5f803683`

Both generators validate their input and output hashes, and never flash hardware. Keep the v0.1 image for rollback.

### 3. Prepare a separate flasher

The upstream flashing script accepts only its original firmware hash. Preserve it for rollback. Use separate scripts for v0.1 (rollback) and v0.2 (recommended); do not remove checksum, backup or readback safeguards.

```sh
sed 's/18e2c710def1832177b17dbade1f81b9f2aa8c11bf7e5ce71567d0e6d05f34c1/ef9a731364e7c0452d57c13e8016481350f4de3b2fc6164a476d4d888e8ac14c/g' flash-firmware.sh > flash-dual-v01.sh
sed 's/18e2c710def1832177b17dbade1f81b9f2aa8c11bf7e5ce71567d0e6d05f34c1/72953798fd2c1e1fdcc515f4b0b55297ef3223d6281124fd1a82596e5f803683/g' flash-firmware.sh > flash-dual-v02.sh
I_UNDERSTAND_BRICK_RISK=0 bash flash-dual-v02.sh ultimate2c-dual-v02.dat
```

Expect “firmware ok” followed by refusal to flash. This is intentional. Stop if it does not behave this way.

### 4. Enter BOOT mode and flash (at your own risk)

Turn off the controller; hold LB + RB while connecting the USB data cable. In macOS System Information > USB, confirm **8BitDo Boot**, VID 0x2DC8 / PID 0x3208. A blinking LED or charging alone doesn't prove bootloader access. If the device is missing, try a data cable or another port; do not flash.

Only if you accept the risk:

```sh
I_UNDERSTAND_BRICK_RISK=1 bash flash-dual-v02.sh ultimate2c-dual-v02.dat
```

The upstream tool is designed to back up the controller, write the image, and verify readback. Do not unplug during the operation. If an error occurs, preserve the log; do not randomly flash other images.

### 5. Forget, re-pair and test

Disconnect USB once the tool has finished successfully. Switch to BT mode, forget the previous Bluetooth pairing on both devices, and pair again. Test each device separately using [Gamepad Tester](https://hardwaretester.com/gamepad) and an actual game. Confirm D-pad neutral state, direction mapping, triggers and analog values, face buttons, sticks, and rumble where supported.

## Rollback

Keep your original patched firmware, v0.1 firmware, separate flashing scripts and all backups. If v0.2 fails and the USB bootloader still works, enter BOOT mode again and restore v0.1:

```sh
I_UNDERSTAND_BRICK_RISK=1 bash flash-dual-v01.sh ultimate2c-dual-v01.dat
```

Alternatively, restore the original Mac-only patch by running the **unmodified** upstream tool:

```sh
I_UNDERSTAND_BRICK_RISK=1 ./flash-firmware.sh ultimate2c-1.06beta-xbox-full.dat
```

Forget and re-pair Bluetooth afterwards. To restore official stock firmware instead, consult [8BitDo's firmware updater](https://support.8bitdo.com/firmware-updater.html) or the upstream recovery documentation. Stock firmware removes the Mac emulation. Neither route guarantees recovery from a damaged or inaccessible bootloader.

## Changelog

- **v0.2:** right-stick HID usages changed from Rx/Ry to Z/Rz; fixes the reported native Android right-stick and Tomb Raider camera issue while retaining the earlier changes. Passed the author's Mac and Android tests.
- **v0.1:** corrected D-pad neutral state, trigger usage order and analog range; retained as a rollback option. Native Android right-stick issue remains in this version.

## Feedback

If you test it, please report your exact controller model, OS/version, whether D-pad and analog trigger values work, and any regressions. This was built with ChatGPT assistance and tested on one physical controller by the project author. Thanks again to Alan Gomes for making the original macOS patch possible.

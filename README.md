# 8BitDo Ultimate 2C Wireless — macOS + Android Bluetooth patch

A small, AI-assisted firmware add-on that fixes Bluetooth input interpretation on Android while preserving the native Xbox-style macOS support from [Alan Gomes' 8bitdo-macos project](https://github.com/Alan-Gomes/8bitdo-macos).

**Tested by Nisarg Rai on an M1 MacBook Air and Motorola Moto Pad 70 Pro.** Both devices worked after flashing and re-pairing in this initial test. This is an unofficial experimental release (v0.1), not broad device certification.

## Credit and dependency

This project **requires** the excellent original [Alan-Gomes/8bitdo-macos](https://github.com/Alan-Gomes/8bitdo-macos) project. It supplies the Xbox BLE emulation, input conversion, rumble support, original firmware image and USB flashing tools. All credit for those features goes to Alan Gomes. This repository contains only our additional descriptor patch generator; no third-party firmware binaries, upstream flasher source, or private backups are redistributed.

## What it fixes

After installing the original Mac patch, Android connected but showed a permanently pressed D-pad Up, swapped LT/RT and digital-only triggers. The add-on corrects the BLE HID descriptor without changing executable firmware code.

| Field | Original Mac patch | Dual v0.1 |
| --- | --- | --- |
| D-pad logical range | 0–8 | 1–8, retaining null state |
| Left trigger usage | Accelerator | Brake |
| Right trigger usage | Brake | Accelerator |
| Trigger logical maximum | 65535 | 1023 |
| Xbox BLE identity | 045E:0B22 | Unchanged |
| Input report length | 19 data bytes | Unchanged |
| Input conversion and rumble code | Upstream | Unchanged |

Binary comparison confirmed 64 changed bytes in the descriptor, descriptor length and CRC only. The full 74,780-byte image, input fields and motor code are otherwise unchanged. Android's [controller input documentation](https://developer.android.com/games/sdk/game-controller/controller-input) explains the Brake/Gas trigger conventions.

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

Download [dual_compat_v01.py](./dual_compat_v01.py) using the Raw/download button and put it in the upstream 8bitdo-macos folder. From that folder:

```sh
python3 dual_compat_v01.py ultimate2c-1.06beta-xbox-full.dat ultimate2c-dual-v01.dat
```

Expected output SHA-256: `ef9a731364e7c0452d57c13e8016481350f4de3b2fc6164a476d4d888e8ac14c`. The script validates both hashes and refuses to overwrite an existing output. It never flashes hardware.

### 3. Prepare a separate flasher

The upstream flashing script accepts only its original firmware hash. Preserve it for rollback. Use a separate script with the exact hash of the tested dual image; do not remove checksum, backup or readback safeguards.

```sh
sed 's/18e2c710def1832177b17dbade1f81b9f2aa8c11bf7e5ce71567d0e6d05f34c1/ef9a731364e7c0452d57c13e8016481350f4de3b2fc6164a476d4d888e8ac14c/g' flash-firmware.sh > flash-dual-v01.sh
I_UNDERSTAND_BRICK_RISK=0 bash flash-dual-v01.sh ultimate2c-dual-v01.dat
```

Expect “firmware ok” followed by refusal to flash. This is intentional. Stop if it does not behave this way.

### 4. Enter BOOT mode and flash (at your own risk)

Turn off the controller; hold LB + RB while connecting the USB data cable. In macOS System Information > USB, confirm **8BitDo Boot**, VID 0x2DC8 / PID 0x3208. A blinking LED or charging alone doesn't prove bootloader access. If the device is missing, try a data cable or another port; do not flash.

Only if you accept the risk:

```sh
I_UNDERSTAND_BRICK_RISK=1 bash flash-dual-v01.sh ultimate2c-dual-v01.dat
```

The upstream tool is designed to back up the controller, write the image, and verify readback. Do not unplug during the operation. If an error occurs, preserve the log; do not randomly flash other images.

### 5. Forget, re-pair and test

Disconnect USB once the tool has finished successfully. Switch to BT mode, forget the previous Bluetooth pairing on both devices, and pair again. Test each device separately using [Gamepad Tester](https://hardwaretester.com/gamepad) and an actual game. Confirm D-pad neutral state, direction mapping, triggers and analog values, face buttons, sticks, and rumble where supported.

## Rollback

Keep both your original patched firmware and all backups. If the new patch fails and the USB bootloader still works, enter BOOT mode again and run the **unmodified** upstream tool:

```sh
I_UNDERSTAND_BRICK_RISK=1 ./flash-firmware.sh ultimate2c-1.06beta-xbox-full.dat
```

Forget and re-pair Bluetooth afterwards. To restore official stock firmware instead, consult [8BitDo's firmware updater](https://support.8bitdo.com/firmware-updater.html) or the upstream recovery documentation. Stock firmware removes the Mac emulation. Neither route guarantees recovery from a damaged or inaccessible bootloader.

## Feedback

If you test it, please report your exact controller model, OS/version, whether D-pad and analog trigger values work, and any regressions. This was built with ChatGPT assistance and tested on one physical controller by the project author. Thanks again to Alan Gomes for making the original macOS patch possible.

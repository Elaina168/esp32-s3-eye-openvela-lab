#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
port=${1:?请给出板卡串口路径}
image=firmware/candidate-40-patched.bin
echo "0dd598445555a4ce8a821252ac8fe29eebae3f731107ff1a299f7ff90f7e33e3  $image" | sha256sum -c -
args=(--chip esp32s3 --port "$port" --baud 460800 --before usb-reset --after watchdog-reset)
esptool "${args[@]}" write-flash 0x0 "$image"
esptool "${args[@]}" verify-flash 0x0 "$image"

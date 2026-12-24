#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/xtensa-esp32s3-elf/bin:$PATH"
cd src
test -f nuttx/.config
command -v esptool.py
make -C apps/examples/camera TOPDIR="$PWD/nuttx" APPDIR="$PWD/apps" register
# HAL 和无线子模块已经随源码提供。
make -C nuttx USE_NXTMPDIR_ESP_REPO_DIRECTLY=y EXTRAFLAGS="-Wno-cpp -Wno-deprecated-declarations" -j"${JOBS:-6}"
sha256sum nuttx/nuttx.bin

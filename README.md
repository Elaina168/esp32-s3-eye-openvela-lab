# ESP32-S3-EYE openVela 课程实验

嵌入式操作系统课程期末项目。基于 `dev-ai-contest-2026` 的 ESP32-S3-EYE 板级适配，完成基础正确性验证和摄像头、屏幕、录音三条链路的优化。

- 方向 A：摄像头采集、帧缓冲与内存优化。
- 方向 B：LCD 的 SPI DMA 与预览显示优化。
- 方向 C：麦克风录音与采集显示并发优化。

## 下载最终工程

[完整工程包（约 561 MiB）](https://github.com/Elaina168/esp32-s3-eye-openvela-lab/releases/download/cp4-40mhz/ESP32-S3-EYE-40MHz-engineering.zip)  ·  [40 MHz 验收固件](https://github.com/Elaina168/esp32-s3-eye-openvela-lab/releases/download/cp4-40mhz/candidate-40-patched.bin)  ·  [SHA-256 校验值](https://github.com/Elaina168/esp32-s3-eye-openvela-lab/releases/download/cp4-40mhz/SHA256SUMS.txt)

需要在 Ubuntu 上重建时，下载上方完整工程包，解压后进入 `eye40/`，先按包内 README 安装依赖，再运行 `bash scripts/configure.sh` 和 `bash scripts/build.sh`。包内含已集成修改的源码、Linux x86_64 Xtensa GCC 12.2.0、配置、烧录工具和已隐去设备标识的验收记录。GitHub 自动生成的 Source code 压缩包只含本仓库的跟踪文件。

仅烧录时，可将验收固件放入本仓库的 `firmware/`，安装 esptool 5.6.0，确认目标板和端口后执行 `bash scripts/flash.sh /dev/ttyACM0`。该命令会写入 Flash 并读回校验。进入 NSH 后执行 `camera preview 8 2`。并发录音与 WAV 导出见完整工程包的 README 和 [主机脚本](tools/board-demo.py)。

[构建脚本](scripts/build.sh) 和 [配置脚本](scripts/configure.sh) 按完整工程包布局运行。[配置目录](firmware/) 包含验收版完整配置及 defconfig，[源码版本](source-versions.txt) 列出导出时使用的上游提交。

## 当前进度

CP1 已完成真机启动、原版外设观察和 Goldfish ARM64 的 NSH 验证。CP2 已修复 D1–D4 及复核发现的帧错位。

CP3 完成双缓冲、采集 DMA 余量调整及 SPI DMA 带步长送屏。CP4 完成双核启动、任务组退出、I2S 停录和 RT Timer 链表修复。最终演示版采用 40 MHz 八线 PSRAM 和两个 4088 B 录音缓冲。真机复测完成 100 次预览启停、30 分钟专项连续预览及音视频并发录音，17 项 xTS 通用用例有通过记录。

- [CP1 环境检查表](docs/CP1环境检查表.md)
- [实验过程与验收记录](docs/实验记录.md)
- [CP2 缺陷修复与复测](docs/CP2缺陷修复与复测.md)
- [CP2 帧同步修复与复测](docs/CP2帧同步修复与复测.md)
- [CP3 纯采集基线](docs/CP3纯采集基线.md)
- [CP3 采集与显示对照](docs/CP3采集与显示对照.md)
- [CP3 后续 A/B 优化](docs/CP3后续AB优化.md)
- [CP3 构建与复测](tests/cp3/README.md)
- [方向 C 录音与并发阶段报告](docs/方向C录音与并发验证.md)
- [ABC 优化候选版对照](docs/ABC优化复核.md)
- [CP4 内核回归与演示基线](docs/CP4内核回归记录.md)
- [CP4 最终版验收结果](docs/CP4最终版验收结果.md)
- [CP4 交付自查](docs/CP4交付自查.md)
- [摄像头连续取帧定位 skill](skills/esp32-s3-eye-camera-triage/SKILL.md)
- [已核对的基线源码版本](baseline-versions.txt)

完整 Linux 平台清单包含 250 个仓库，见[版本锁定清单](version-lock.txt)和[固定 manifest](manifest-pinned.xml)。`baseline-versions.txt` 保留初次真机构建直接核对的仓库和依赖。

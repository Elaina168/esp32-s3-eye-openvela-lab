# ESP32-S3-EYE openVela 课程实验

嵌入式操作系统课程期末项目。基于 `dev-ai-contest-2026` 的 ESP32-S3-EYE 板级适配，完成基础正确性验证和摄像头、屏幕、录音三条链路的优化。

- 方向 A：摄像头采集、帧缓冲与内存优化。
- 方向 B：LCD 的 SPI DMA 与预览显示优化。
- 方向 C：麦克风录音与采集显示并发优化。

## 当前进度

CP1 已完成真机启动、原版外设观察和 Goldfish ARM64 的 NSH 验证。CP2 已修复 D1–D4 及复核发现的帧错位。

CP3 完成双缓冲、采集 DMA 余量调整，以及 SPI DMA 下的带步长批量送屏。通过 100 次采集启停，组员确认真机预览画面完整。CP4 修复了 ROM 启动栈、CPU1 首次上下文恢复和子任务退出计数。新增 I2S 停录完成和 RT Timer 链表加锁修复。80 MHz PSRAM／3584 字节候选通过五项内核必测，短时并发和停录通过 9/10。最终演示版为保留全部修复的 40 MHz／4088 字节镜像（`candidate-40-patched.bin`），五轮并发和独立 xTS 五项通过。30 分钟连续预览暂缓，板卡丝印和 XCLK 波形待补。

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
- [CP4 交付自查](docs/CP4交付自查.md)
- [摄像头连续取帧定位 skill](skills/esp32-s3-eye-camera-triage/SKILL.md)
- [已核对的基线源码版本](baseline-versions.txt)

完整 Linux 平台清单包含 250 个仓库，见[版本锁定清单](version-lock.txt)和[固定 manifest](manifest-pinned.xml)。`baseline-versions.txt` 保留初次真机构建直接核对的仓库和依赖。

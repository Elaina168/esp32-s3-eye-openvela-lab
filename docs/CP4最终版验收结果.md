# CP4 最终版验收结果

最终演示镜像为 `candidate-40-patched.bin`，使用 40 MHz 八线 PSRAM 和两个 4088 B 录音缓冲。测试在 ESP32-S3-EYE 真机上完成，主机使用 Ubuntu 22.04 VMware，经 USB Serial/JTAG 操作板卡。

镜像 SHA-256 为 `0dd598445555a4ce8a821252ac8fe29eebae3f731107ff1a299f7ff90f7e33e3`。

## 真机验证

| 项目 | 实测结果 |
| --- | --- |
| 最终镜像烧录校验 | Flash 读回摘要与最终镜像一致。恢复后 8 秒预览获得 121 个有效帧、0 个驱动判定错误帧，15.043 FPS。 |
| 最终镜像反复启停 | 100 次复测全部通过。每次运行 5 秒预览测量窗口，结束后正常返回 NSH。 |
| 最终镜像音视频并发 | 既有 5 轮并发验证通过。追加一轮取得 121 个有效帧、0 个驱动判定错误帧，15.039 FPS。停录后导出 3 秒 WAV，单声道 11,025 Hz、16 位 PCM，共 33,075 个采样帧。 |
| 30 分钟连续预览 | 专项镜像沿用最终版的配置和驱动，将单次预览上限扩展至 1800 秒并按分钟输出进度。实际运行 1,800.064 秒，共 27,012 个有效帧、0 个驱动判定错误帧，平均 15.006 FPS，30 个进度点齐全，正常返回 NSH。 |

## xTS 已通过用例

| 编号 | 用例 | 镜像与结果 |
| --- | --- | --- |
| 1.1.1 | 系统内存管理 | 独立 40 MHz xTS 镜像，`cmocka_mm_test` 三轮各 8/8。 |
| 1.1.2 | 系统调度 | 独立 40 MHz xTS 镜像，`cmocka_sched_test` 16/16。 |
| 1.1.3 | 系统调用 | 独立 40 MHz xTS 镜像，在 `/data` 挂载 tmpfs 后运行 `cmocka_syscall_test`，83/83。 |
| 1.1.4 | 内核 `ostest` | 独立 40 MHz xTS 镜像，退出状态为 0。 |
| 1.1.5 | 素数计算 | 独立 40 MHz xTS 镜像，`getprime` 找到 1,230 个素数，耗时 1,280 ms。 |
| 1.1.6 | 内核 `mm` | 独立 40 MHz xTS 镜像，输出重定向到板端 tmpfs，日志尾部包含 `TEST COMPLETE`。 |
| 1.1.8 | C 示例 | 最终镜像，`hello` 输出 `Hello, World!!`。 |
| 1.1.9 | C++ 示例 | 40 MHz 补测镜像，`helloxx` 正常输出构造函数及问候信息。 |
| 1.1.10 | `popen` | 40 MHz 补测镜像，示例执行并正常进入 `pclose()`。 |
| 1.1.11 | 管道 | 40 MHz 补测镜像，FIFO、互锁和管道重定向通过。 |
| 1.1.12 | MD5 | 40 MHz 补测镜像，使用仓库原 `md5_test` 对 RAM 盘文件计算 100 次，摘要均与主机计算一致。 |
| 1.1.13 | C++ 功能 | 开启 libc++、TLS 和 RTTI 的 40 MHz 补测镜像，vector、map、C++17 与 RTTI 示例正常完成。 |
| 1.2.3 | RAM 资源占用统计 | 40 MHz 补测镜像，分别在两颗 CPU 上运行 `free`，两核报告同一共享堆容量 8,599,916 B。 |
| 1.3.1 | 烧写 | 写入并校验最终镜像，进入 NSH 并完成短预览。 |
| 1.3.2 | RAM 读写 | 40 MHz 补测镜像，在 tmpfs 上执行 `fstest -n 10`，汇总 20 项全部通过。 |
| 1.3.4 | RAM 随机读写 | 40 MHz 补测镜像，在 `/dev/ram10` 运行 `cmocka_driver_block`，3/3。 |
| 1.3.13 | 定时器 | 40 MHz 补测镜像，在 `/dev/timer0` 运行 `cmocka_driver_timer`，1/1。 |

## 补充真机验证

- ESP32-S3 芯片 AES 自测覆盖 ECB、CBC、CTR、XTS，8 个硬件测试向量全部通过。
- 板载 USB Serial/JTAG 控制台双向传输 528 字节文件，收发内容逐字节一致。

原始证据归档名称为 `start-stop-retry-evidence.tar.gz`、`long-preview-evidence.tar.gz`、`prior-40mhz-xts-logs.tar.gz` 和 `xts-supplement-evidence.tar.gz`，保存在小组本地。

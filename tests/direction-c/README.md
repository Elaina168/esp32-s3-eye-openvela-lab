# 方向 C 短时录音与预览复现

以 CP3 最终 A+B 源码为起点，沿用 [CP3 构建步骤](../cp3/README.md)。把 [NuttX 补丁](../../patches/direction-c/nuttx.patch) 和 [apps 补丁](../../patches/direction-c/apps.patch) 分别应用到对应源码树。

1. 启用 `CONFIG_SYSTEM_NXRECORDER`、`CONFIG_NXRECORDER_COMMAND_LINE`。若要导出 PCM 片段，再启用 `CONFIG_NETUTILS_CODECS` 和 `CONFIG_CODECS_BASE64`。
2. 用 [bench-av.c](bench-av.c) 临时替换摄像头示例的 `camera_main.c`，在示例 Makefile 中将任务栈设为 8192 字节并重新注册后构建。保留 CP3 的 SPI DMA 和双缓冲设置。演示检查点使用 40 MHz 八线 PSRAM，并设置 `CONFIG_AUDIO_BUFFER_NUMBYTES=4088`，保留两个音频缓冲。复做前期大小对照时，分别设为 `8192` 和 `2048`。RX 专用 I2S 在 8192 配置下的实际缓冲为 4092 字节。
3. 烧录后，在 NSH 运行下面三条命令建立 4 MiB FAT RAM 盘。板卡重启后需重新建立。

   ```text
   mkrd -m 19 -s 512 8192
   mkfatfs /dev/ram19
   mount -t vfat /dev/ram19 /mnt/sd0
   ```

4. 运行 `camera preview 5 2` 测单独预览，记录 `AB RESULT` 的帧率、错误帧和送屏时间，以及 `C CAM_HEAP` 的在用堆快照。本程序不使用 CP3 采集时间戳插桩和 CPU 计时配置，预览路径耗时和 CPU 字段无测量值。
5. 在连接板卡的 Ubuntu 中，关闭其他串口客户端，执行以下录音对照。脚本读取板上的文件长度，回到 NSH 后清除本轮临时文件。

   ```bash
   python3 record-bounded.py solo solo1 7.5 -1 2 32
   python3 record-bounded.py joint joint1 7.5 -1 2 32
   ```

   并发命令先后台启动 `camera preview 5 2`，在 2 秒预热内启动录音。若要抽样导出，将 `-1` 改为以 8192 字节为单位的块偏移。选取位于实际文件长度内的完整块，例如 `python3 record-bounded.py solo sample1 3.7 16 2 32`。

6. 口令回放时，使用 `python3 record-bounded.py solo voice 7 -1 2 32 keep` 保留原始录音。在 NSH 执行 `camera micclip /mnt/sd0/voice.pcm /mnt/sd0/clip.pcm 22050 44100`，从第 0.5 秒起提取 4 秒文件。按 8192 字节分块用 `dd` 和 `base64enc -f` 导出片段，按 11,025 Hz、16 位、单声道封装成 WAV。
7. 执行 `python3 record-bounded.py joint-long long1 10.3 -1 2 32` 可复测 8 秒预览窗口。录音长度可除以 352,800 得到按格式推算的秒数，再与 `STOP_REQUEST_SEC` 对照。

实验结束后恢复摄像头示例入口、Makefile 和正式构建配置。结果见 [方向 C 阶段报告](../../docs/方向C录音与并发验证.md)。

后续曾对照 80 MHz PSRAM 和 3072 字节录音缓冲，详见 [ABC 优化复核](../../docs/ABC优化复核.md)。演示镜像与 CP4 镜像的状态见 [CP4 内核回归记录](../../docs/CP4内核回归记录.md)。

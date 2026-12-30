# 硬件接入与分阶段运行

[返回首页](../README.md) · [默认设置](../sdkconfig.defaults.esp32p4) · [分区表](../partitions.csv) · [板级驱动](../components/board_display)

| 组件 | 参考配置 | 核对位置 |
| --- | --- | --- |
| 控制器 | ESP32-P4，32 MB Flash，32 MB PSRAM | `sdkconfig.defaults.esp32p4` |
| 触摸屏 | 480 × 640，ST7701S，MIPI-DSI | `main/Kconfig.projbuild` 和板级 HAL |
| 摄像头 | MIPI-CSI，SC2336 或 OV5647 | `components/example_video_common` |
| 称重 | HX711，DOUT 接 GPIO22，SCK 接 GPIO23 | `components/perception/src/perception_camera.c` |
| 联网 | ESP32-C6，ESP-Hosted，4 位 SDIO | `sdkconfig.defaults.esp32p4` 中的 SDIO 引脚组 |

先按板卡原理图核对供电、逻辑电平、排线方向和引脚复用。不同开发板可能使用不同触控、摄像头复位脚或电源使能脚。P4 固件不会替你烧写 C6 协处理器固件。

## 构建与存储

在 ESP-IDF 5.5.x 环境运行首页命令，参考版本为 5.5.4。首次构建需联网获取组件。切换目标前先保存自定义设置，已有 `sdkconfig` 可能覆盖仓库默认值。默认关闭云上传。不要提交本机配置、构建目录或带凭据的固件。

| 区域 | 用途 |
| --- | --- |
| factory · 6 MiB | 应用固件及嵌入的 NutriCook 二进制树表 |
| yolo_model · 6 MiB | 单独烧录 `models/food_yolo.espdl` |
| storage · 0x13E0000 字节 | 预留数据空间，不代表上传队列已持久化 |

首次运行使用 `idf.py flash`，只更新应用分区可能漏掉识别模型。监视器中先核对模式与初始化状态，再执行下列步骤。

## 将问题限定在一个子系统内

1. 在 `AI Scale Run Mode` 选 `Display and nutrition only`。输入 `beef:180,potato:120` 后回车，在触屏上选择做法，查看结果。输入 `clear` 或 `0` 结束本餐。该模式适合检查菜单、树模型和结算。
2. 切换为 `Perception only`。空秤启动，等待去皮，再放上已知重量。若示值稳定但整体成比例偏差，在 `AI Scale Perception` 调整 `HX711 scale factor`。新系数约等于旧系数乘以显示克数再除以参考克数。若示值一直为零，先查接线、受力方向与去皮。
3. 切换回 `Full AI scale`。逐份增重、整份取走、重新选择做法并清空秤面。摄像头失败时，检查传感器型号、排线与 SCCB。界面仍可使用时可先走串口路径。
4. 最后才开启上传。没有自建 HTTPS 服务时保持默认。出现排队失败应分别查看初始化、Wi-Fi、证书与 HTTP 状态，参阅[上传协议](cloud.md)。

这些是移植检查步骤。当前版本仅执行了电脑端测试。

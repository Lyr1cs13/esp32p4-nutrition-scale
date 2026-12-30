![膳衡智枢概念图，摄像头与秤盘配合，屏上显示 300 克](docs/scale.svg)

# 膳衡智枢 · ESP32-P4 智能营养秤

**物联网大赛作品**　[English](docs/README.en.md) · [电脑演示](#先在电脑上算一餐) · [硬件与烧录](docs/hardware.md) · [系统设计](docs/system.md) · [上传协议](docs/cloud.md) · [授权范围](NOTICE.md)

往秤上放一块牛肉，再加一颗土豆。秤盘知道增加了多少克，摄像头识别新放入的食材，触屏让人选择做法。ESP32-P4 在本地完成识别和营养估算，取走整餐后才结束这条记录。**默认离线运行。**

## 先在电脑上算一餐

只需 Python 3.10+ 和支持 C++17 的 `g++`，也可用环境变量 `CXX` 指定 `clang++`。不需要接秤、装 ESP-IDF 或下载额外权重。

```sh
git clone https://github.com/Lyr1cs13/esp32p4-nutrition-scale.git
cd esp32p4-nutrition-scale
python tools/replay.py beef:180 potato:120 --method steam
```

[演示程序](tools/replay.py)把仓库中的 11 份 LightGBM 模型打包，编译[固件使用的同一份 C++ 推理代码](components/nutrition_model/src/nutricook_inference.cpp)，输出两组 JSON。`raw` 使用每百克成分表，`steam` 走烹饪模型。它从已知食材与克重开始，不模拟摄像头或称重传感器。

![180 克牛肉和 120 克土豆。生食估算 300 克、305.64 千卡，蒸制估算 284.08 克、321.92 千卡。每行单独定标。](docs/meal.svg)

**为什么重量下降，估算热量却升高？** 成品重量、蛋白质、脂肪和碳水化合物分别由独立模型估算。程序再按 `4 × 蛋白质 + 9 × 脂肪 + 4 × 碳水化合物` 计算千卡。模型没有质量或能量守恒约束。图中差值体现两条估算路径的差异，不能据此推断蒸制增加了食物的热量。

[重画上图](tools/plot_meal.py) · [31 种食材与做法](docs/system.md#食材和做法) · [查看测试](tests/test_replay.py)

## 从一次增重到一条餐食记录

```mermaid
flowchart LR
    W["HX711 · 重量变化"] --> S{"稳定后判断"}
    S -->|增重| C["相机 + ESP-DL YOLO"]
    S -->|减重| R["匹配已放入的食材"]
    C --> M["本餐食材和克重"]
    R --> M
    M --> U["LVGL · 选择做法"]
    U --> N["NutriCook · 11 项输出"]
    N --> D["触屏结果和本地记录"]
    S -->|归零| F["结束当前餐食"]
    D --> F
    F -. 已启用且已有结果 .-> Q["队列 → ESP32-C6 → HTTPS"]
```

| 设计问题 | 工程处理 | 从哪里读代码 |
| --- | --- | --- |
| 画面里不止一种食材，重量归谁？ | 稳定增重触发识别，把此次重量变化归到新食材。减重按已记录项匹配。 | [称重](components/perception/src/perception_camera.c) · [食材账本](components/perception/src/food_yolo.cpp) |
| 选完做法又加了食材怎么办？ | 更新当前餐的版本和推理输入，归零后再结算。最近 5 条记录保存在内存中。 | [餐食状态与界面](components/nutrition_ui/src/nutrition_app.cpp) |
| 为什么启动时不解析文本模型？ | 构建时生成二进制树表，推理时映射节点、阈值与叶值。 | [打包工具](tools/pack_nutricook_models.py) · [推理实现](components/nutrition_model) |
| 断网会卡住秤吗？ | 联网独立处理，队列满时立即返回。默认每餐最多尝试 3 次，失败会丢弃上传副本。 | [上传任务](components/cloud_upload/src/cloud_upload.c) |

## 在板端运行

参考硬件为 ESP32-P4、32 MB Flash、32 MB PSRAM、HX711、MIPI-CSI 摄像头和 480 × 640 触控屏。板载 ESP32-C6 通过 SDIO 联网。先核对[接线、板卡差异与标定](docs/hardware.md)，再在 ESP-IDF 5.5.x 环境中运行以下命令。将 `COM7` 换成开发板实际串口。

```sh
idf.py set-target esp32p4
idf.py menuconfig
idf.py build
idf.py -p COM7 flash monitor
```

| 选择的模式 | 可以观察什么 |
| --- | --- |
| Display and nutrition only | 串口输入 `beef:180,potato:120`，触屏选择蒸制，查看结果后输入 `clear`。 |
| Perception only | 空秤去皮，再逐样放入食材，观察稳定克重和识别日志。 |
| Full AI scale（默认） | 从实物称重、识别到触屏选做法和结算。云上传需[另行配置](docs/cloud.md)。 |

## 开放范围与验证

```sh
python -m unittest discover -s tests -v
python tools/plot_meal.py
```

电脑端测试覆盖 8 种做法、异常输入、损坏的模型包、Flash 分区布局、上传字段和离线默认值。**本次整理未编译整套 ESP-IDF 固件，也没有重新上板、连接云服务或评估识别精度。** 示例是软件输出，训练侧使用合成数据。项目用于教学和竞赛展示，不能替代实物营养测定。

- [系统设计与可编辑原图](docs/system.md) · [移植与故障定位](docs/hardware.md) · [如何贡献](CONTRIBUTING.md)
- 项目原创程序代码按 [AGPL-3.0-only](LICENSE) 开放。第三方组件、模型、字体与参赛材料详见 [NOTICE](NOTICE.md)。

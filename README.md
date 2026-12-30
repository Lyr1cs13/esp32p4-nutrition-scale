# ESP32-P4 营养秤

[English](docs/README.en.md) · [系统设计](docs/system.md) · [硬件与烧录](docs/hardware.md) · [上传协议](docs/cloud.md) · [许可](NOTICE.md)

![营养秤设计示意图。摄像头朝向秤盘，屏幕显示 300 克。](docs/scale.svg)

HX711 测量总重，摄像头识别新放入的食材。先放 180 g 牛肉，再放土豆，读数稳定在 300 g 时，系统把新增的 120 g 记到土豆名下。用户在触屏选择做法后，ESP32-P4 在本地估算成品重量和营养成分。

## 桌面复现

安装 Python 3.10 或更高版本和支持 C++17 的 `g++`。如用 `clang++`，将环境变量 `CXX` 设为编译器路径。

```sh
git clone https://github.com/Lyr1cs13/esp32p4-nutrition-scale.git
cd esp32p4-nutrition-scale
python tools/replay.py beef:180 potato:120 --method steam
```

[演示程序](tools/replay.py)打包 11 份 LightGBM 模型，编译[固件使用的同一份 C++ 推理代码](components/nutrition_model/src/nutricook_inference.cpp)，输出两组 JSON。`raw` 使用每百克成分表，`steam` 使用蒸制模型。示例直接输入食材和克重，跳过相机与称重传感器。

<picture>
  <source media="(max-width: 620px)" srcset="docs/meal-mobile.svg">
  <img src="docs/meal.svg" width="100%" alt="180 克牛肉和 120 克土豆。生食估算 300 克、305.64 千卡，蒸制估算 284.08 克、321.92 千卡。每行单独定标。">
</picture>

**图 1　同一份食材的两种估算。** 蒸制模型给出的重量低了 15.92 g，热量却高了 16.28 kcal。脂肪和碳水化合物的估算值分别增加 1.31 g 和 5.03 g，抵消了蛋白质减少 3.91 g 的影响。图中数值保留两位小数。

程序按每克蛋白质、脂肪和碳水化合物分别折算 4、9 和 4 kcal。各成分由独立模型预测，没有能量守恒约束。两组结果的差值不能解释为蒸制使食物增加了热量。

[绘图代码](tools/plot_meal.py) · [食材和做法](docs/system.md#食材和做法) · [回放测试](tests/test_replay.py)

## 称重与识别

![稳定增重触发识别，减重时匹配已放入的食材。触屏选择做法后推理，秤盘归零后结束本餐。](docs/pipeline.svg)

**图 2　餐食记录的更新。** 两份重量相近的食材同时取走一部分时，单凭总重无法确定分别取走多少。实际使用时逐份放入，整份取走。

| 模块 | 实现 |
| --- | --- |
| [称重](components/perception/src/perception_camera.c)与[识别](components/perception/src/food_yolo.cpp) | 稳定增重触发相机识别。减重时，程序比较已放入食材的重量组合。 |
| [触屏](components/nutrition_ui/src/nutrition_app.cpp) | 食材改变时更新本餐记录和模型输入。内存保留最近 5 条记录。 |
| [模型打包](tools/pack_nutricook_models.py)与[推理](components/nutrition_model) | 构建时将树模型转成二进制表。推理时直接读取节点、阈值和叶值。 |
| [上传](components/cloud_upload/src/cloud_upload.c) | 默认关闭。启用后，已结算的餐食进入独立队列。队列满时跳过上传，称重继续。 |

## 营养估算

<picture>
  <source media="(max-width: 640px)" srcset="docs/nutrition-mobile.svg">
  <img src="docs/nutrition.svg" width="100%" alt="熟食路径将食材与做法编码为 41 个特征。生食查表与熟食回归均用三大营养素折算热量。">
</picture>

**图 3　从食材到热量。** (a) 每个色块表示一个输入位置。牛肉和土豆各占一个食材标记，重量依次填入前两个重量槽，剩余两槽填零。(b) 生食按每百克成分表累加，熟食用 11 个独立的 LightGBM 回归模型估算。两条路径都用蛋白质、脂肪和碳水化合物的克数（P、F、C）重新计算热量。

[输入顺序与编码](docs/system.md#从-41-个输入到-11-个输出) · [成分表](components/nutrition_model/src/nutricook_raw_table.hpp) · [推理代码](components/nutrition_model/src/nutricook_inference.cpp)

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

桌面测试覆盖 8 种做法、异常输入、模型包损坏、Flash 分区布局、上传字段和离线默认值。当前版本尚未完整编译 ESP-IDF 固件或验证板端与云端联调。营养模型的训练使用合成数据，示例只能验证计算过程。

- [系统设计与可编辑原图](docs/system.md) · [移植与故障定位](docs/hardware.md) · [如何贡献](CONTRIBUTING.md)
- 项目原创程序代码按 [AGPL-3.0-only](LICENSE) 开放。第三方组件、模型、字体与项目资料详见 [NOTICE](NOTICE.md)。

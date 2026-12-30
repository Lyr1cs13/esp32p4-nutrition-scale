# 系统设计 · 一份餐食的数据路径

[返回首页](../README.md) · [四层物联网架构源图](膳衡智枢_四层物联网架构图.drawio) · [精简版源图](膳衡智枢_四层物联网架构图_精简版.drawio)

两份 draw.io 源图包含设备、服务端和移动端。当前代码默认离线，服务端与移动端不在本仓库内。

## 称重时序

| 操作 | 稳定读数 | 这次变动 | 界面里的食材 |
| --- | ---: | ---: | --- |
| 空秤去皮 | 0 g | — | 无 |
| 放入牛肉 | 180 g | +180 g | 牛肉 180 g |
| 加入土豆 | 300 g | +120 g | 牛肉 180 g、土豆 120 g |
| 拿走牛肉 | 120 g | −180 g | 土豆 120 g |
| 清空秤盘 | 0 g | −120 g | 结束本餐 |

表中是假定识别正确的输入示例。单个传感器只能报告总重量。若两种食材重量相近，同时拿走一部分，程序不能唯一确定被移除的组合。为此应逐份放入、整份取走，必要时清空后重称。

1. [称重与相机](../components/perception/src/perception_camera.c)等待读数稳定后处理重量变化。默认每 20 ms 轮询，取样平均次数为 2，改变阈值 15 g，冷却 500 ms。阈值用于触发事件，不代表传感器精度。
2. [食材账本](../components/perception/src/food_yolo.cpp)为每次放入建立记录。减重时枚举现有项的组合，比较其总重与移除量。保留的是整项归属。
3. [桥接任务](../components/perception/src/perception_bridge.c)通过信号量接收更新，按类别汇总并传递给界面。模型每次最多处理 4 项，应避免一次放入更多种食材。
4. [界面](../components/nutrition_ui/src/nutrition_app.cpp)根据餐食状态更新页面。确认做法后推理，归零时结束本餐。上传回调仅在启用并成功启动后注册，未形成结果的餐食不上传。

## 食材和做法

| 分组 | 串口及电脑端使用的名称 |
| --- | --- |
| 水果 | `apple banana grape kiwi kumquat lemon orange peach pineapple strawberry watermelon` |
| 肉、蛋、水产与豆制品 | `beef chicken egg fish pork shrimp tofu` |
| 蔬菜、薯类与调味食材 | `bell_pepper cabbage carrot cauliflower cucumber eggplant garlic ginger onion pepper potato small_pepper tomato` |

电脑端每项用空格分隔，固件串口用逗号分隔。每项格式为 `名称:克数`，限 1 到 4 项，保留放入顺序。可用做法为 `raw boil braise deep_fry pan_fry roast steam stir_fry`。

## 从 41 个输入到 11 个输出

| 下标，从 0 开始 | 特征 |
| --- | --- |
| 0–30 | 31 个食材是否出现 |
| 31–34 | 按输入顺序排列的 4 个重量槽位，空位填 0 |
| 35–37 | 总重、平均重量、项数 |
| 38–40 | 含水果、含肉类、做法编号 |

[生食路径](../components/nutrition_model/src/nutricook_raw_table.hpp)按每百克成分表累加。[熟食路径](../components/nutrition_model/src/nutricook_inference.cpp)读取 11 个独立树模型，构建时由[打包脚本](../tools/pack_nutricook_models.py)写入 `JFB1` 格式。头部保存模型数、每个模型的树数与位置。树中依次存储分裂特征、左右子节点、阈值、叶值。两条路径最终都用三大营养素重新计算能量。

工程保留了[原始模型说明](../nutricook/README.md)。训练资料中的拟合指标仅描述合成数据实验。食材摆放、重量标定、品种和烹饪过程都会影响真实误差，当前演示不提供营养准确率承诺。

![Concept illustration of the ESP32-P4 nutrition scale](scale.svg)

# Nutrition Scale · ESP32-P4

[中文](../README.md) · [System design](system.md) · [Hardware](hardware.md) · [Upload contract](cloud.md) · [Licensing](../NOTICE.md)

This IoT competition project combines an HX711 load cell interface with a MIPI camera. The scale tracks changes in mass as ingredients are added or removed. A local ESP-DL detector identifies food, and the touchscreen lets the user select a cooking method. The board can estimate nutrition with cloud upload disabled, the default for new builds.

## Try a meal on your computer

Install Python 3.10+ and a C++17 compiler. Set `CXX` if the executable is not named `g++`. Run these commands from the repository root.

```sh
python tools/replay.py beef:180 potato:120 --method steam
python -m unittest discover -s tests -v
```

The script packs the eleven models in this repository into a temporary file and compiles the [firmware inference code](../components/nutrition_model/src/nutricook_inference.cpp). The host adapter supplies a clock, logging and access to the packed model. No image or load cell is involved.

![Mass and nutrition estimated by the host demo. Each row is scaled separately.](meal.svg)

A raw meal uses a per-100-gram table. For cooked food, separate regression models estimate mass and nutrients. Energy is recomputed from protein, fat and carbohydrate using factors of 4, 9 and 4 kcal/g. The model can predict an increase in energy after steaming because these estimates do not enforce conservation. These examples are for engineering demonstrations and do not establish nutritional accuracy.

## On the device

Use ESP-IDF 5.5.x with an ESP32-P4 board, 32 MB flash and 32 MB PSRAM. Check [the board wiring](hardware.md) before flashing. Replace `COM7` with your serial port.

```sh
idf.py set-target esp32p4
idf.py menuconfig
idf.py build
idf.py -p COM7 flash monitor
```

Select **Display and nutrition only** to enter `beef:180,potato:120` on the serial console. Choose a method on the screen and send `clear` to end the meal. **Perception only** isolates the camera, weight sensor and detector. **Full AI scale** connects both paths.

Once configured, the optional ESP32-C6 path queues completed meals for HTTPS delivery. Up to five records can wait in RAM. An exhausted retry budget discards the queued copy. Provide your own authentication, deduplication and trusted endpoint before real deployment.

Host tests cover replay and project configuration. The revised firmware has not been rebuilt or run on hardware in this release.

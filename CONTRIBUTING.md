# 提交改动

先运行 `python -m unittest discover -s tests -v`。涉及估算结果时，请同时运行 `python tools/plot_meal.py`，核对示例图与 JSON 输出，解释数值变化的原因。改动模型顺序时同步核对 C++ 输出、主程序映射和上传字段。

硬件改动请说明板卡版本、ESP-IDF 版本、所用模式、预期结果与实际现象。只做了电脑测试时注明范围即可。用合成输入复现问题，避免上传个人餐食、设备标识、真实服务地址、密码和本机构建目录。

Keep changes focused. Include reproduction steps, the target board or host environment and the checks you actually ran. Preserve upstream notices and keep personal or deployment data out of commits.

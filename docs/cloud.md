# 可选的餐食上传

[返回首页](../README.md) · [选项](../components/cloud_upload/Kconfig) · [结构体](../components/cloud_upload/include/cloud_upload.h) · [上传实现](../components/cloud_upload/src/cloud_upload.c)

本仓库没有托管服务。新构建默认关闭上传。已有设备升级前请检查本地 `sdkconfig`，旧值不会自动消失。已公开过的凭据应更换后再使用。

## 接入自有服务

在 `idf.py menuconfig` 的 `AI Scale Cloud Upload` 中启用，填写本地网络配置、HTTPS 地址和正整数用户编号。需启用 mbedTLS 证书包并确保设备时间有效。地址不含查询、片段和用户信息，固件追加 `?user_id=…`。上传不开启自动重定向。

```http
POST /meals?user_id=1 HTTP/1.1
Host: example.invalid
Content-Type: application/json

{
  "ingredients": ["beef", "potato"],
  "raw_weights_g": [180, 120],
  "cooking_method": "steam",
  "cooked_weight_g": 284.082,
  "cooked_energy_kcal": 321.924,
  "cooked_protein_g": 34.311,
  "cooked_fat_g": 9.110,
  "cooked_carbohydrate_g": 25.674,
  "cooked_sodium_mg": 491.131,
  "cooked_cholesterol_mg": 148.547,
  "cooked_vitamin_c_mg": 18.866,
  "cooked_calcium_mg": 36.735,
  "cooked_iron_mg": 6.841,
  "cooked_potassium_mg": 722.828,
  "cooking_time_minutes": 10
}
```

示例为电脑端估算值，采用保留三位小数的展示精度。食材与生重按下标对应。`cooking_time_minutes` 为配置值，默认 10 分钟，设备不计量烹饪时长。摄像头画面不在请求中。

## 失败时会怎样

- 仅在已有结果的餐食结束后尝试入队。队列最多等待 5 条，满时立即返回失败。队列和最近餐食使用内存，断电会丢失。
- Wi-Fi 等待与 HTTP 请求各设 15 秒超时，2xx 为成功。默认每餐最多 3 次尝试，间隔 10 秒。耗尽后舍弃该上传副本，继续下一条。
- 服务器收到请求但设备没收到响应时可能产生重复。上线前应实现设备认证、授权和幂等写入。`user_id` 只标识记录归属，不能用于验证身份。
- 本地凭据可能保留在构建产物中。不要公开 `sdkconfig`、固件、串口日志和个人餐食记录。

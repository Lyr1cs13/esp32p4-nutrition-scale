// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

inline std::vector<uint8_t> host_model;
inline int64_t esp_timer_get_time() {
    using namespace std::chrono;
    return duration_cast<std::chrono::microseconds>(steady_clock::now().time_since_epoch()).count();
}
#define ESP_LOGE(tag, ...) do { std::fprintf(stderr, "%s: ", tag); std::fprintf(stderr, __VA_ARGS__); std::fputc('\n', stderr); } while (0)
#define ESP_LOGI(tag, ...) do { if (false) std::fprintf(stderr, __VA_ARGS__); } while (0)

// SPDX-License-Identifier: AGPL-3.0-only
#include "host.hpp"
#include "nutricook_inference.hpp"
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <string>

using namespace nutricook;

int main(int argc, char **argv) {
    if (argc < 4 || argc > 7) return 2;
    std::ifstream in(argv[1], std::ios::binary);
    if (!in) return 2;
    host_model.assign(std::istreambuf_iterator<char>(in), {});
    if (host_model.size() < 8 + 8 * kOutputCount) return 2;
    int method = -1;
    for (; method < 7; ++method) {
        if (std::string(argv[2]) == cooking_method_name(static_cast<CookingMethod>(method))) break;
    }
    if (method == 7) return 2;
    IngredientWeight items[kMaxIngredientsPerDish]{};
    for (int i = 3; i < argc; ++i) {
        std::string arg(argv[i]);
        auto pos = arg.find(':');
        if (pos == std::string::npos) return 2;
        int id = 0;
        for (; id < static_cast<int>(Ingredient::Count); ++id) {
            if (arg.substr(0, pos) == ingredient_name(static_cast<Ingredient>(id))) break;
        }
        if (id == static_cast<int>(Ingredient::Count)) return 2;
        char *end = nullptr;
        float grams = std::strtof(arg.c_str() + pos + 1, &end);
        if (*end || !std::isfinite(grams) || grams <= 0) return 2;
        items[i-3] = {static_cast<Ingredient>(id), grams};
    }
    Prediction p{};
    if (!predict(items, argc-3, static_cast<CookingMethod>(method), &p)) return 1;
    const float fields[] = {p.cooked_weight_g, p.cooked_energy_kcal, p.cooked_protein_g,
        p.cooked_fat_g, p.cooked_carbohydrate_g, p.cooked_sodium_mg, p.cooked_cholesterol_mg,
        p.cooked_vitamin_c_mg, p.cooked_calcium_mg, p.cooked_iron_mg, p.cooked_potassium_mg};
    static_assert(sizeof(fields) / sizeof(float) == kOutputCount);
    std::cout << std::fixed << std::setprecision(3);
    for (float field : fields) {
        if (!std::isfinite(field) || field < 0) return 1;
        std::cout << field << '\n';
    }
}

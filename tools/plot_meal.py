"""Regenerate the README figure from the same C++ code used by the scale."""
from pathlib import Path
import tempfile
import replay

with tempfile.TemporaryDirectory() as folder:
    program = replay.build(Path(folder))
    raw, steam = [replay.predict(program, method, ["beef:180", "potato:120"])
                  for method in ["raw", "steam"]]

rows = [
    ("Mass", "weight_g", "g"),
    ("Energy", "energy_kcal", "kcal"),
    ("Protein", "protein_g", "g"),
    ("Fat", "fat_g", "g"),
    ("Carbohydrate", "carbohydrate_g", "g"),
]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 410">
<title>Beef 180 g and potato 120 g, raw and steamed predictions. Independent scales per row.</title>
<rect width="1080" height="410" rx="18" fill="#f2f6f2"/>
<g fill="#163736" font-family="Segoe UI,Arial,sans-serif">
<text x="38" y="49" font-size="25" font-weight="bold">Beef 180 g + potato 120 g</text>
<text x="38" y="80" font-size="17">NutriCook   /   Host replay   /   Each row has its own scale</text>
<g font-size="18" font-weight="bold">
<circle cx="758" cy="53" r="7" fill="#86aca4"/><text x="774" y="60">Raw</text>
<circle cx="900" cy="53" r="7" fill="#147162"/><text x="916" y="60">Steamed</text></g>''']
for i, (label, key, unit) in enumerate(rows):
    y = 134 + i * 56
    a, b = raw["cooked_" + key], steam["cooked_" + key]
    svg.append(f'<text x="38" y="{y+6}" font-size="20">{label} ({unit})</text>')
    for j, (value, color) in enumerate(((a, "#86aca4"), (b, "#147162"))):
        width = 434 * value / max(a, b)
        svg.append(f'<rect x="250" y="{y-12+14*j}" width="{width:.2f}" height="10" rx="5" fill="{color}"/>')
        svg.append(f'<text x="{827+166*j}" y="{y+7}" font-size="20" text-anchor="end">{value:.2f}</text>')
svg.append("</g></svg>")
(replay.ROOT / "docs/meal.svg").write_bytes(("\n".join(svg) + "\n").encode())

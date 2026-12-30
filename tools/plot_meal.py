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
<rect width="1080" height="410" rx="0" fill="#ffffff"/>
<g fill="#163736" font-family="Segoe UI,Arial,sans-serif">
<text x="38" y="49" font-size="25" font-weight="bold">Beef 180 g + potato 120 g</text>
<text x="38" y="80" font-size="20">Host estimates. Each row has its own scale.</text>
<g font-size="21" font-weight="bold">
<circle cx="758" cy="53" r="7" fill="#7743a6"/><text x="774" y="60">Raw</text>
<circle cx="900" cy="53" r="7" fill="#006d88"/><text x="916" y="60">Steamed</text></g>''']
for i, (label, key, unit) in enumerate(rows):
    y = 134 + i * 56
    a, b = raw["cooked_" + key], steam["cooked_" + key]
    svg.append(f'<text x="38" y="{y+6}" font-size="20">{label} ({unit})</text>')
    for j, (value, color) in enumerate(((a, "#7743a6"), (b, "#006d88"))):
        width = 434 * value / max(a, b)
        svg.append(f'<rect x="250" y="{y-12+14*j}" width="{width:.2f}" height="10" rx="1" fill="{color}"/>')
        svg.append(f'<text x="{827+166*j}" y="{y+7}" font-size="20" text-anchor="end">{value:.2f}</text>')
svg.append("</g></svg>")
(replay.ROOT / "docs/meal.svg").write_bytes(("\n".join(svg) + "\n").encode())

# The narrow layout aligns the two estimates above each pair of bars.
compact = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="540" height="486" viewBox="0 0 540 486">',
    '<rect width="540" height="486" fill="#fff"/>',
    '<g font-family="Arial,Helvetica,sans-serif" font-size="20" fill="#141d20">',
    '<text x="16" y="33" font-weight="700">Host estimates</text>',
    '<text x="360" y="33" text-anchor="end" fill="#7743a6">Raw</text>',
    '<text x="520" y="33" text-anchor="end" fill="#006d88">Steamed</text>',
]
for i, (label, key, unit) in enumerate(rows):
    y = 79 + 79 * i
    compact.append(f'<text x="16" y="{y}">{label} ({unit})</text>')
    values = [report["cooked_" + key] for report in (raw, steam)]
    for j, (value, color) in enumerate(zip(values, ("#7743a6", "#006d88"))):
        width = 504 * value / max(values)
        compact.append(f'<text x="{360+160*j}" y="{y}" text-anchor="end">{value:.2f}</text>')
        compact.append(f'<rect x="16" y="{y+11+13*j}" width="{width:.2f}" height="9" fill="{color}"/>')
compact.append('<text x="16" y="464">Each row has its own scale.</text></g></svg>')
(replay.ROOT / "docs/meal-mobile.svg").write_bytes(("\n".join(compact) + "\n").encode())

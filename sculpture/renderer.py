"""Render a deterministic SVG from the recorded state; standard library only."""
import json, math, re
from pathlib import Path
from html import escape
root = Path(__file__).resolve().parents[1]
state = json.loads((root / "docs/state.json").read_text())
v = state["visual"]
color = v["color"]
if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
    raise ValueError("Invalid color")
flow = max(0.1, min(1, float(v["flow"])))
gravity = max(0, min(1, float(v["gravity"])))
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" viewBox="0 0 900 420"><rect width="900" height="420" rx="12" fill="#080f18"/>']
for i in range(220):
    t, k = (i % 31)/30, (i % 17)/17
    x = 450 + (1 if i % 2 else -1)*t*(60+180*k)
    if v["pattern"] == "spiral":
        x += math.sin(t*12)*45
    y = 340-math.sin(math.pi*t)*(80+210*k)*(.5+flow*.5)*(1.2-gravity*.4)
    parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{.6+k*1.3:.2f}" fill="{color}" opacity=".65"/>')
parts.append(f'<text x="25" y="395" fill="#b9c9d4" font-family="monospace" font-size="12">{escape(str(state["epoch"]))} / {int(state["drops"])} AUTONOMOUS DROPS</text></svg>')
(root / "sculpture/sculpture.svg").write_text("".join(parts))

"""Render a deterministic SVG from the recorded state; standard library only."""
import json, math, re
from pathlib import Path
from html import escape
root = Path(__file__).resolve().parents[1]
def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError("Non-finite JSON constant")

with (root / "docs/state.json").open("rb") as source:
    raw = source.read(8193)
if len(raw) > 8192:
    raise ValueError("State exceeds byte limit")
state = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                   parse_constant=reject_constant)
if not isinstance(state, dict):
    raise ValueError("Invalid state")
epoch = state.get("epoch")
drops = state.get("drops")
if (not isinstance(epoch, str) or not 1 <= len(epoch) <= 80
        or any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF or ord(c) in (0xFFFE, 0xFFFF) for c in epoch)
        or type(drops) is not int or not 0 <= drops <= 9007199254740991):
    raise ValueError("Invalid state metadata")
v = state["visual"]
if not isinstance(v, dict) or set(v) != {"color", "flow", "gravity", "pattern"}:
    raise ValueError("Invalid visual state")
if v["pattern"] not in ("arc", "spiral"):
    raise ValueError("Invalid pattern")

def bounded_number(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError("Invalid numeric value")
    return value

color = v["color"]
if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
    raise ValueError("Invalid color")
flow = bounded_number(v["flow"], 0.1, 1)
gravity = bounded_number(v["gravity"], 0, 1)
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

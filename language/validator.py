"""Bounded TFL 0.1 parser. Text is data, never instructions or executable code."""
import json
import re
from pathlib import Path

MAX_BYTES = 8192

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate key")
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError("Nonfinite constant")

def exact(value, keys):
    if type(value) is not dict or set(value) != set(keys.split()):
        raise ValueError("Invalid object fields")

def number(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError("Invalid number")

def text(value, low, high):
    if type(value) is not str or not low <= len(value) <= high:
        raise ValueError("Invalid text")
    if any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF for c in value):
        raise ValueError("Invalid text character")

def parse(raw):
    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        raise ValueError("Invalid input size or type")
    try:
        v = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                       parse_constant=reject_constant)
    except (UnicodeError, RecursionError, ValueError) as exc:
        raise ValueError("Invalid JSON") from exc
    exact(v, "version title intention matter form motion palette energy space time")
    if v["version"] != "0.1":
        raise ValueError("Unsupported version")
    text(v["title"], 1, 100)
    text(v["intention"], 0, 500)
    for key, choices in (
        ("matter", ("water", "light", "mist", "particles")),
        ("form", ("arc", "spiral", "wave", "ring")),
        ("motion", ("flow", "pulse", "float", "still")),
    ):
        if v[key] not in choices:
            raise ValueError("Invalid artistic parameter")
    p = v["palette"]
    if type(p) is not list or not 1 <= len(p) <= 5:
        raise ValueError("Invalid palette")
    if any(type(c) is not str or not re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in p):
        raise ValueError("Invalid color")
    number(v["energy"], 0, 1)
    exact(v["space"], "density extent symmetry")
    for value in v["space"].values():
        number(value, 0, 1)
    exact(v["time"], "period_seconds")
    number(v["time"]["period_seconds"], 2, 120)
    return v

def load(path):
    with Path(path).open("rb") as source:
        return parse(source.read(MAX_BYTES + 1))

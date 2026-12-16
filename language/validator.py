"""Bounded TFL 0.1 parser. Standard library only."""
import json
import math
import re
from pathlib import Path

MAX_BYTES = 8192

def require(condition):
    if not condition:
        raise ValueError("Invalid TFL composition")

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError("Non-finite JSON constant")

def keys(value, expected):
    require(type(value) is dict and set(value) == set(expected.split()))

def number(value, low=0, high=1):
    require(type(value) in (int, float) and low <= value <= high and math.isfinite(value))

def string(value, low, high):
    require(type(value) is str and low <= len(value) <= high)
    require(not any(0xD800 <= ord(c) <= 0xDFFF for c in value))

def parse(raw):
    require(type(raw) is bytes and len(raw) <= MAX_BYTES)
    try:
        v = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)
    except (RecursionError, UnicodeError) as exc:
        raise ValueError("Invalid TFL encoding or nesting") from exc
    keys(v, "version title intention matter form motion palette energy space time")
    require(v["version"] == "0.1")
    string(v["title"], 1, 100)
    string(v["intention"], 0, 500)
    for field, allowed in (("matter", ("water","light","mist","particles")), ("form", ("arc","spiral","wave","ring")), ("motion", ("flow","pulse","float","still"))):
        require(type(v[field]) is str and v[field] in allowed)
    p = v["palette"]
    require(type(p) is list and 1 <= len(p) <= 5)
    for color in p:
        require(type(color) is str and re.fullmatch(r"#[0-9a-fA-F]{6}", color) is not None)
    number(v["energy"])
    keys(v["space"], "density extent symmetry")
    for value in v["space"].values():
        number(value)
    keys(v["time"], "period_seconds")
    number(v["time"]["period_seconds"], 2, 120)
    return v

def read_composition(path):
    with Path(path).open("rb") as stream:
        return parse(stream.read(MAX_BYTES + 1))

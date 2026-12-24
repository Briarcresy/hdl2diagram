"""校验与导出共用的安全 SVG 读取和尺寸解析。"""

import math
import re
import xml.etree.ElementTree as ET


def local(name):
    return name.split("}")[-1].lower()


def viewbox(root):
    parts = re.split(r"\s*,\s*|\s+", root.get("viewBox", "").strip())
    if len(parts) != 4 or any("_" in v for v in parts):
        raise ValueError("缺少或无效的 viewBox")
    x, y, w, h = map(float, parts)
    if not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0:
        raise ValueError("无效的 viewBox")
    return x, y, w, h


def unsafe(value):
    value = re.sub(r"/\*.*?\*/", "", value.lower(), flags=re.S)
    return (
        "javascript:" in re.sub(r"\s", "", value)
        or "@import" in value
        or any(
            not ref.strip(" \t\r\n'\"").startswith("#")
            for ref in re.findall(r"url\s*\((.*?)\)", value, re.S)
        )
    )


def num(value, default=None):
    match = re.match(r"^\s*(-?[\d.]+)\s*(px)?\s*$", value or "")
    return float(match.group(1)) if match else default


def safe_root(raw, errors=None):
    export = errors is None
    if export:
        errors = []
    if re.search(rb"<!DOCTYPE|<\?xml-stylesheet", raw.replace(b"\0", b""), re.I):
        raise ValueError("不允许外部样式表或 DOCTYPE")
    root = ET.fromstring(raw)
    if local(root.tag) != "svg":
        raise ValueError("根节点必须为 svg")
    for el in root.iter():
        tag = local(el.tag)
        if tag in (
            "script",
            "foreignobject",
            "animate",
            "set",
            "animatetransform",
            "animatemotion",
        ) or (tag == "style" and unsafe("".join(el.itertext()))):
            errors.append(f"不安全的 <{tag}>")
        for attr, value in el.attrib.items():
            name = local(attr)
            if (
                (name in ("href", "src", "base") and not value.strip().startswith("#"))
                or name.startswith("on")
                or unsafe(value)
            ):
                errors.append(f"不安全的属性: {name}={value[:80]}")
    if export and errors:
        raise ValueError(errors[0])
    return root

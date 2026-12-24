import re


def integer(literal):
    """返回已知整数，保留未知态和非整数的原始表示。"""
    m = re.fullmatch(r"(\d+)'(s?)([bdho])([0-9a-f]+)", literal.lower())
    if not m:
        return int(literal) if literal.isdecimal() else None
    width, signed, radix, digits = m.groups()
    value = int(digits, {"h": 16, "o": 8, "d": 10, "b": 2}[radix])
    if signed and value and value.bit_length() == int(width):
        value -= 1 << int(width)
    return value

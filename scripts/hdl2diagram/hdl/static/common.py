from __future__ import annotations

import ast as py_ast
import re


def strip_comments(text: str) -> str:
    """移除 // 和 /* ... */ 注释，保留换行符以便行号对齐。"""

    def _repl(match: re.Match[str]) -> str:
        s = match.group(0)
        if s.startswith('"'):
            return s
        return "\n" * s.count("\n")

    pattern = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/')
    return pattern.sub(_repl, text)


def find_matching_delim(text: str, start: int, open_ch: str, close_ch: str) -> int:
    """从 open_ch 位置起找到配对的 close_ch 下标，找不到返回 -1。"""
    depth = 0
    in_str = False
    i = start
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
        elif not in_str:
            if ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def split_top_level(text: str, sep: str = ",") -> list[str]:
    """按顶层分隔符切分，忽略括号内的分隔符。"""
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    in_str = False
    for i, ch in enumerate(text):
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
            buf.append(ch)
        elif not in_str:
            if ch in "([{":
                depth += 1
                buf.append(ch)
            elif ch in ")]}":
                depth = max(0, depth - 1)
                buf.append(ch)
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
            else:
                buf.append(ch)
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def safe_eval_int(expr: str, env: dict[str, int]) -> int | None:
    """安全求值简单整数算术表达式（支持 + - * / () 及已知参数名）。"""
    s = expr.strip()
    if not s:
        return None
    if len(s) > 256:
        return None

    def visit(node):
        if isinstance(node, py_ast.Name):
            return env[node.id]
        if isinstance(node, py_ast.Constant) and type(node.value) is int:
            return node.value
        if isinstance(node, py_ast.UnaryOp) and isinstance(node.op, py_ast.USub):
            return -visit(node.operand)
        if isinstance(node, py_ast.BinOp):
            a, b = visit(node.left), visit(node.right)
            if isinstance(node.op, py_ast.Add):
                return a + b
            if isinstance(node.op, py_ast.Sub):
                return a - b
            if isinstance(node.op, py_ast.Mult):
                return a * b
            if isinstance(node.op, py_ast.Div):
                return a // b
        raise ValueError

    try:
        return visit(py_ast.parse(s, mode="eval").body)
    except (SyntaxError, KeyError, ValueError, ArithmeticError, TypeError):
        return None


def delimited(text: str, start: int, opener: str) -> tuple[str, int] | None:
    """读取一组可能嵌套的参数，返回内容和下一处非空白字符的位置。"""
    if not text.startswith(opener, start):
        return None
    end = find_matching_delim(text, start, opener, {"(": ")", "[": "]"}[opener])
    if end < 0:
        return None
    pos = end + 1
    while pos < len(text) and text[pos].isspace():
        pos += 1
    return text[start + 1 : end], pos

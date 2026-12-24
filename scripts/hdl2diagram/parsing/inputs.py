from __future__ import annotations

import os
import re
import shlex
from pathlib import Path

from ..rtl_snapshot import require_inside
from .static.python_hdl import is_hdl_python_file
from .static.scala import detect_scala_hdl_lang

HDL_EXTENSIONS = {".v", ".sv"}


def collect_files(inputs: list[str]) -> list[Path]:
    """收集输入路径下的所有 .v / .sv 文件。"""
    files: list[Path] = []
    for raw in inputs:
        p = Path(raw)
        if not p.exists():
            raise FileNotFoundError(f"输入路径不存在：{p}")
        if p.is_file():
            files.append(p.resolve())
        else:
            files.extend(
                order_files(
                    sorted(
                        f.resolve()
                        for f in p.rglob("*")
                        if f.suffix.lower() in HDL_EXTENSIONS
                    )
                )
            )
    if not files:
        raise ValueError("未在输入路径中找到任何 .v 或 .sv 文件。")
    return files


def order_files(files: list[Path]) -> list[Path]:
    """仅在扫描目录时，将可识别的包依赖移到使用者之前。"""
    pkg_re = re.compile(r"^\s*package\s+(?:(?:automatic|static)\s+)?(\w+)", re.M)
    texts, defined = {}, {}
    for f in files:
        try:
            texts[f] = re.sub(
                r"//[^\n]*|/\*[\s\S]*?\*/",
                " ",
                f.read_text(encoding="utf-8", errors="replace"),
            )
        except OSError:
            texts[f] = ""
        for name in pkg_re.findall(texts[f]):
            defined[name] = f
    dependencies = re.compile(r"\b(\w+)\s*::")
    ordered, state = [], {}

    def visit(f: Path) -> None:
        if state.get(f):
            return
        state[f] = True
        for name in dependencies.findall(texts[f]):
            owner = defined.get(name)
            if owner and owner != f:
                visit(owner)
        ordered.append(f)

    for f in files:
        visit(f)
    return ordered


def expand_lists(tokens, lists, stack=(), snapshot_root=None):
    """在原位置展开文件列表。列表内路径相对于列表所在目录。"""
    it = iter(tokens)
    for token in it:
        if token == "--":
            yield token
            yield from it
            return
        if token in ("-f", "--filelist", "-F"):
            name = next(it, "")
        elif token.startswith(("-f", "-F", "--filelist=")):
            name = token.split("=", 1)[1] if token.startswith("--") else token[2:]
        else:
            yield token
            continue
        if not name:
            raise ValueError("缺少文件列表路径")
        path = Path(name).resolve()
        if snapshot_root is not None:
            require_inside(snapshot_root, [path])
        if path in stack:
            raise ValueError(f"文件列表循环引用：{path}")
        lists.add(path)
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                lexer = shlex.shlex(line, posix=True)
                lexer.whitespace_split = True
                if os.name == "nt":
                    lexer.escape = ""
                words = iter(lexer)

                def relative(v):
                    return str(path.parent / os.path.expandvars(v))

                for word in words:
                    if word.startswith("//"):
                        break
                    if word.startswith(("-I", "-D", "-f", "-F")):
                        flag = word[:2]
                        val = word[2:] or next(words, "")
                        if not val or val.startswith("//"):
                            raise ValueError(f"{flag} 缺少参数")
                        if flag in ("-f", "-F"):
                            yield from expand_lists(
                                [flag, relative(val)],
                                lists,
                                stack + (path,),
                                snapshot_root,
                            )
                        else:
                            yield flag + (relative(val) if flag == "-I" else val)
                    elif word.startswith(("+incdir+", "+define+")):
                        for val in word[8:].split("+"):
                            if val:
                                yield (
                                    "-I" + relative(val)
                                    if word.startswith("+incdir+")
                                    else "-D" + val
                                )
                    elif word.startswith(("-", "+")):
                        raise ValueError(f"不支持的文件列表选项 {word}")
                    else:
                        yield relative(word)
            except ValueError as exc:
                raise ValueError(f"{path}:{n}：{exc}") from exc


EXT = {".vhd", ".vhdl", ".scala", ".py", ".bsv"} | HDL_EXTENSIONS


def collect(inputs):
    files = {}
    for name in inputs:
        p = Path(name)
        if not p.exists():
            raise FileNotFoundError(p)
        for f in sorted(p.rglob("*")) if p.is_dir() else [p]:
            if not f.is_file() or f.suffix.lower() not in EXT:
                continue
            if f.suffix.lower() == ".py" and not is_hdl_python_file(f):
                continue
            if (
                f.suffix.lower() == ".scala"
                and p.is_dir()
                and not detect_scala_hdl_lang(
                    f.read_text(encoding="utf-8", errors="replace")
                )
            ):
                continue
            files[f.resolve()] = None
    if not files:
        raise ValueError("没有识别到支持的 HDL 文件")
    return list(files)

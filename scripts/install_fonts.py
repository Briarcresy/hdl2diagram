#!/usr/bin/env python3
"""下载并安装 rtl2diagram 推荐的免费开源字体（SIL OFL），支持 Windows / macOS / Linux。

默认安装到当前用户字体目录（无需管理员权限）：
- Windows: %LOCALAPPDATA%\\Microsoft\\Windows\\Fonts（并写入 HKCU 字体注册表）
- macOS:   ~/Library/Fonts
- Linux:   ~/.local/share/fonts（并尝试刷新 fc-cache）
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

# 均来自 Google Fonts 官方 GitHub 仓库（SIL Open Font License 1.1，100% 免费商用/学术使用）
FONT_CATALOG: dict[str, dict[str, object]] = {
    "ibm-plex-sans": {
        "display": "IBM Plex Sans",
        "desc": "硬核工程与芯片论文首选无衬线体（强烈推荐）",
        "files": {
            "IBMPlexSans-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsans/IBMPlexSans%5Bwdth%2Cwght%5D.ttf",
            "IBMPlexSans-Italic.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsans/IBMPlexSans-Italic%5Bwdth%2Cwght%5D.ttf",
        },
    },
    "ibm-plex-mono": {
        "display": "IBM Plex Mono",
        "desc": "配套等宽字体，适合位宽、参数表与格式标注",
        "files": {
            "IBMPlexMono-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Regular.ttf",
            "IBMPlexMono-Medium.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Medium.ttf",
            "IBMPlexMono-SemiBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-SemiBold.ttf",
        },
    },
    "inter": {
        "display": "Inter",
        "desc": "现代高可读无衬线体，小字号锐利且带等宽数字",
        "files": {
            "Inter-Variable.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf",
        },
    },
    "barlow": {
        "display": "Barlow",
        "desc": "微窄工业风无衬线体，适合高密度阵列与窄模块框",
        "files": {
            "Barlow-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/barlow/Barlow-Regular.ttf",
            "Barlow-Medium.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/barlow/Barlow-Medium.ttf",
            "Barlow-SemiBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/barlow/Barlow-SemiBold.ttf",
            "Barlow-Bold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/barlow/Barlow-Bold.ttf",
        },
    },
    "space-grotesk": {
        "display": "Space Grotesk",
        "desc": "几何科技感字体，适合标题带与汇报插图",
        "files": {
            "SpaceGrotesk-Variable.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
        },
    },
}


def default_font_dir() -> Path:
    system = platform.system().lower()
    if system == "windows":
        local = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local) / "Microsoft" / "Windows" / "Fonts"
    if system == "darwin":
        return Path.home() / "Library" / "Fonts"
    return Path.home() / ".local" / "share" / "fonts" / "rtl2diagram"


def is_installed(font_dir: Path, filename: str) -> bool:
    if (font_dir / filename).is_file():
        return True
    if platform.system().lower() == "windows":
        sys_dir = Path(r"C:\Windows\Fonts")
        if (sys_dir / filename).is_file():
            return True
    return False


def register_windows_font(font_path: Path) -> None:
    """将字体写入当前用户的 Windows 字体注册表（无需管理员权限）。"""
    import winreg  # type: ignore[import-not-found]

    reg_path = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
    value_name = f"{font_path.stem} (TrueType)"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
        winreg.SetValueEx(key, value_name, 0, winreg.REG_SZ, str(font_path.resolve()))


def download_file(url: str, dest: Path, timeout: int = 30) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "rtl2diagram-font-installer/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp, dest.open("wb") as out:
        shutil.copyfileobj(resp, out)


def list_fonts(font_dir: Path) -> None:
    print(f"目标字体目录：{font_dir}\n")
    for key, meta in FONT_CATALOG.items():
        files: dict[str, str] = meta["files"]  # type: ignore[assignment]
        installed = sum(1 for fn in files if is_installed(font_dir, fn))
        status = f"已安装 ({installed}/{len(files)})" if installed else "未安装"
        print(f"- {key:<15} | {meta['display']:<14} | {status:<12} | {meta['desc']}")


def install_selected(keys: list[str], font_dir: Path, register: bool, dry_run: bool) -> int:
    system = platform.system().lower()
    installed_any = False
    for key in keys:
        if key not in FONT_CATALOG:
            print(f"错误：未知字体标识 '{key}'，可用项：{', '.join(FONT_CATALOG)}", file=sys.stderr)
            return 1
        meta = FONT_CATALOG[key]
        files: dict[str, str] = meta["files"]  # type: ignore[assignment]
        print(f"==> {meta['display']} ({key})")
        for filename, url in files.items():
            dest = font_dir / filename
            if dry_run:
                print(f"  [dry-run] {url} -> {dest}")
                continue
            try:
                download_file(url, dest)
                if register and system == "windows":
                    register_windows_font(dest)
                installed_any = True
                print(f"  [OK] {dest}")
            except Exception as exc:
                print(f"  [FAIL] {filename}: {exc}", file=sys.stderr)
                return 1

    if installed_any and not dry_run and system == "linux" and shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f", str(font_dir)], check=False)
    if installed_any and not dry_run:
        print("\n字体安装完成！若浏览器/编辑器正在运行，重启后即可在 SVG 渲染中生效。")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="列出所有推荐免费开源字体及安装状态")
    parser.add_argument(
        "--fonts",
        default="ibm-plex-sans,ibm-plex-mono",
        help="逗号分隔的字体标识（默认：ibm-plex-sans,ibm-plex-mono）",
    )
    parser.add_argument("--all", action="store_true", help="下载并安装全部 5 组推荐字体")
    parser.add_argument("--dir", type=Path, default=None, help="自定义保存目录（不写注册表）")
    parser.add_argument("--dry-run", action="store_true", help="仅打印下载计划，不实际下载")
    args = parser.parse_args(argv)

    font_dir = args.dir.resolve() if args.dir else default_font_dir()
    register = args.dir is None

    if args.list:
        list_fonts(font_dir)
        return 0

    keys = list(FONT_CATALOG.keys()) if args.all else [k.strip() for k in args.fonts.split(",") if k.strip()]
    if not keys:
        print("错误：未指定要安装的字体。", file=sys.stderr)
        return 1
    return install_selected(keys, font_dir, register=register, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())

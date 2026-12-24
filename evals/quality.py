"""校验历史 SVG、准备匿名对照图或汇总人工评分。用法见 README.md。"""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import secrets
import subprocess
import sys

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
WEIGHTS = {"语义": 30, "抽象": 20, "连接": 15, "构图": 15, "可读性": 10, "出版质量": 10}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(path):
    cmd = [
        sys.executable,
        SCRIPTS / "cli.py", "validation", "svg",
        "--svg",
        path,
        "--bbox-check",
        "--english-only",
        "--warn-instance-names",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode not in (0, 1) or not result.stdout:
        raise ValueError(f"{path} 检查失败 {result.stderr}")
    return {"file": str(path), "sha256": digest(path), **json.loads(result.stdout)}


def prepare(paths, out):
    reports = [inspect(p) for p in paths]
    if any(d["errors"] for d in reports):
        raise ValueError("存在 SVG 规范错误，请先用 audit 定位并记录失败")
    if secrets.randbelow(2):
        reports.reverse()
    out.mkdir(parents=True, exist_ok=False)
    public = out / "review"
    public.mkdir()
    keys = {}
    for name, report in zip("AB", reports):
        keys[name] = report
        subprocess.run(
            [
                sys.executable,
                SCRIPTS / "cli.py", "visualization", "export",
                "--svg",
                report["file"],
                "-o",
                public / f"{name}.png",
                "--width",
                "1000",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    (out / "key.json").write_text(
        json.dumps(keys, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (public / "scores.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["图", *WEIGHTS, "重大错误", "依据"])
        for name in keys:
            writer.writerow([name, *([""] * (len(WEIGHTS) + 2))])


def score(path):
    results = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = row["图"]
            if name not in {"A", "B"} or name in results:
                raise ValueError("每份评分表应各含一行 A、B")
            if row["重大错误"] not in ("是", "否") or not (row["依据"] or "").strip():
                raise ValueError("须注明有无重大错误及评分依据")
            total = 0
            for metric, weight in WEIGHTS.items():
                value = int(row[metric])
                if not 0 <= value <= 4:
                    raise ValueError(f"{metric} 应为 0 至 4 的整数")
                total += value * weight / 4
            results[name] = {"加权分": total, "需修正后复评": row["重大错误"] == "是"}
    if set(results) != {"A", "B"}:
        raise ValueError("缺少对照图评分")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("audit").add_argument("svg", nargs="+", type=Path)
    pair = sub.add_parser("pair")
    pair.add_argument("svg", nargs=2, type=Path)
    pair.add_argument("out", type=Path)
    sub.add_parser("score").add_argument("csv", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "audit":
            reports = [inspect(p) for p in args.svg]
            print(json.dumps(reports, ensure_ascii=False, indent=2))
            return int(any(r["errors"] or r["checks_skipped"] for r in reports))
        if args.action == "pair":
            prepare(args.svg, args.out)
        else:
            print(json.dumps(score(args.csv), ensure_ascii=False, indent=2))
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.CalledProcessError,
    ) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())

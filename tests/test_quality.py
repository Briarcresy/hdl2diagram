import unittest
import json
import shutil
import tempfile
from pathlib import Path

from cli_helpers import CommandCase, run, FIX


class Commands(CommandCase):
    def test_score(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            scores = folder / "scores.csv"
            header = "图,语义,抽象,连接,构图,可读性,出版质量,重大错误,依据\n"
            scores.write_text(
                header + "A,4,4,4,4,4,4,否,已核对\nB,0,4,4,4,4,4,是,配置错误\n",
                encoding="utf-8",
            )
            result = run("evals/quality.py", "score", scores)
            grades = json.loads(result.stdout)
            self.check(
                "权重及重大错误独立记录",
                grades["A"]["加权分"] == 100
                and grades["B"]["加权分"] == 70
                and grades["B"]["需修正后复评"],
            )
            scores.write_text(
                header + "A,5,4,4,4,4,4,否,越界\nB,1,1,1,1,1,1,否,测试\n",
                encoding="utf-8",
            )
            self.check(
                "拒绝越界评分", run("evals/quality.py", "score", scores).returncode != 0
            )

    @unittest.skipUnless(shutil.which("inkscape"), "缺少所需外部工具")
    def test_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            pair = folder / "blind"
            result = run(
                "evals/quality.py", "pair", FIX / "good.svg", FIX / "good.svg", pair
            )
            self.check(
                "评审文件与版本映射分开",
                result.returncode == 0
                and {f.name for f in (pair / "review").iterdir()}
                == {"A.png", "B.png", "scores.csv"}
                and (pair / "key.json").exists(),
                result.stderr,
            )
            self.check(
                "禁止覆盖已有评审目录",
                run(
                    "evals/quality.py", "pair", FIX / "good.svg", FIX / "good.svg", pair
                ).returncode
                != 0,
            )
            result = run(
                "evals/quality.py",
                "audit",
                FIX / "bad_hard_rules.svg",
                FIX / "good.svg",
            )
            audit = json.loads(result.stdout)
            self.check(
                "批量审图保留失败与成功记录",
                result.returncode == 1 and audit[0]["errors"] and audit[1]["ok"],
            )

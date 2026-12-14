#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""回归测试：四类完整 prompt 应通过，残缺 prompt 应报错。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINT = ROOT / "scripts" / "prompt_lint.py"
FIXTURES = ROOT / "tests" / "fixtures"

CASES = [
    ("visual.md", 0, "视觉"),
    ("code.md", 0, "代码"),
    ("research.md", 0, "研究"),
    ("docs.md", 0, "文档"),
    ("incomplete.md", 1, None),
]


def main():
    failed = 0
    for name, expect, domain in CASES:
        r = subprocess.run([sys.executable, str(LINT), str(FIXTURES / name)],
                           capture_output=True, text=True)
        ok = r.returncode == expect
        if domain:
            ok = ok and domain in r.stdout
        print(f"{'PASS' if ok else 'FAIL'}  {name:<15} exit={r.returncode} expected={expect}")
        if not ok:
            failed = 1
            print(r.stdout[-600:])
            print(r.stderr[-300:])
    return failed


if __name__ == "__main__":
    sys.exit(main())

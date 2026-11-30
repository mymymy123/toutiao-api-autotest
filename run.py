# -*- coding: utf-8 -*-
"""一键执行入口：pytest 跑用例，装了 allure 命令行就顺带生成报告。

用法：
    python run.py                              # 全量
    python run.py -m smoke                     # 只跑冒烟
    python run.py -m "not known_issue"         # 跳过已知缺陷用例
    python run.py testcases/test_user.py -k login
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(ROOT, "allure-results")
REPORT_DIR = os.path.join(ROOT, "allure-report")


def main():
    extra = sys.argv[1:]
    cmd = [sys.executable, "-m", "pytest", "-v",
           "--alluredir=" + RESULTS_DIR, "--clean-alluredir"] + extra
    print("执行命令：" + " ".join(cmd))
    code = subprocess.call(cmd, cwd=ROOT)

    allure_bin = shutil.which("allure")
    if allure_bin and os.path.isdir(RESULTS_DIR):
        print("生成 allure 报告 ...")
        subprocess.call([allure_bin, "generate", RESULTS_DIR, "-o", REPORT_DIR, "--clean"])
        print("报告目录：" + REPORT_DIR)
        print("打开报告：allure open " + REPORT_DIR)
    else:
        print("未检测到 allure 命令行，原始结果目录：" + RESULTS_DIR)
        print("手动生成：allure generate ./allure-results -o ./allure-report --clean")
    return code


if __name__ == "__main__":
    sys.exit(main())

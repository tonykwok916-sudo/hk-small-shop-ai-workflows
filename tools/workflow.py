#!/usr/bin/env python3
"""hk-small-shop-ai-workflows 命令列工具。

零依賴，只用 Python 3 標準函式庫。本機運行，唔連接網絡。

用法：
    python3 tools/workflow.py list
    python3 tools/workflow.py show 02
    python3 tools/workflow.py render 02 --var shop_name="範例店" --var enquiry="..."
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS_DIR = ROOT / "workflows"
VARIABLE_RE = re.compile(r"\{\{(\w+)\}\}")


def workflow_files():
    return sorted(WORKFLOWS_DIR.glob("*.md"))


def find_workflow(key):
    """用編號（例如 02）或者檔名關鍵字搵流程檔案。"""
    for path in workflow_files():
        if path.name.startswith(key) or key in path.stem:
            return path
    return None


def extract_template(text):
    """抽出「提示詞模板」段落入面嘅程式碼區塊。"""
    marker = "## 提示詞模板"
    start = text.find(marker)
    if start == -1:
        raise ValueError("搵唔到「提示詞模板」段落")
    block_start = text.find("```", start)
    if block_start == -1:
        raise ValueError("提示詞模板冇程式碼區塊")
    block_start = text.find("\n", block_start) + 1
    block_end = text.find("```", block_start)
    if block_end == -1:
        raise ValueError("提示詞模板程式碼區塊冇結尾")
    return text[block_start:block_end].rstrip("\n")


def render_template(template, variables):
    """將 {{變數}} 換成提供嘅值；有變數未填就報錯，唔好靜靜雞留低。"""
    needed = set(VARIABLE_RE.findall(template))
    missing = sorted(needed - set(variables))
    if missing:
        raise ValueError("未填變數：" + ", ".join(missing))
    return VARIABLE_RE.sub(lambda m: variables[m.group(1)], template)


def parse_vars(pairs):
    variables = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise ValueError(f"--var 格式要係 key=value，收到：{pair}")
        key, value = pair.split("=", 1)
        variables[key.strip()] = value
    return variables


def main(argv=None):
    parser = argparse.ArgumentParser(description="香港小生意 AI 工作流程模板工具")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="列出所有流程")

    show = sub.add_parser("show", help="顯示一個流程嘅完整內容")
    show.add_argument("key", help="流程編號，例如 02")

    render = sub.add_parser("render", help="填入變數，產生提示詞")
    render.add_argument("key", help="流程編號，例如 02")
    render.add_argument("--var", action="append", default=[],
                        help="變數，格式 key=value，可以重複使用")

    args = parser.parse_args(argv)

    if args.command == "list":
        for path in workflow_files():
            first_line = path.read_text(encoding="utf-8").splitlines()[0]
            print(f"{path.name}  {first_line.lstrip('# ')}")
        return 0

    path = find_workflow(args.key)
    if path is None:
        print(f"搵唔到流程：{args.key}（用 list 睇有邊啲）", file=sys.stderr)
        return 1

    text = path.read_text(encoding="utf-8")
    if args.command == "show":
        print(text)
        return 0

    try:
        template = extract_template(text)
        print(render_template(template, parse_vars(args.var)))
    except ValueError as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

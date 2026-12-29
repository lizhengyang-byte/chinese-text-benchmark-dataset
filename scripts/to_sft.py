#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把统一题库转成 SFT / 指令微调格式（messages 三字段）。

用法:
    python scripts/to_sft.py --input data/all.jsonl --output data/sft.jsonl
    python scripts/to_sft.py --input data/all.jsonl --output data/sft_explained.jsonl --with-explanation
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import format_prompt, iter_jsonl  # noqa: E402

SYSTEM = "你是一个严谨的中文考试答题助手。请先给出答案，再简要说明理由。"


def to_target(rec, with_explanation=False):
    if rec["question_type"] == "fill_blank":
        ans = rec["answer_text"] or rec["answer"]
        head = f"答案：{ans}"
    elif rec["question_type"] == "multi_choice":
        head = f"答案：{rec['answer']}"
        if rec.get("answer_text"):
            head += f"（{rec['answer_text']}）"
    else:
        head = f"答案：{rec['answer']}"
        if rec.get("answer_text"):
            head += f"（{rec['answer_text']}）"
    if with_explanation and rec.get("explanation"):
        return head + "\n解析：" + rec["explanation"]
    return head


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/all.jsonl")
    ap.add_argument("--output", default="data/sft.jsonl")
    ap.add_argument("--with-explanation", action="store_true")
    args = ap.parse_args()

    n = 0
    with open(args.output, "w", encoding="utf-8") as fo:
        for rec in iter_jsonl(args.input):
            obj = {
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": format_prompt(rec, system="").strip()},
                    {"role": "assistant", "content": to_target(rec, args.with_explanation)},
                ],
                "meta": {
                    "id": rec["id"], "benchmark": rec["benchmark"],
                    "subset": rec["subset"], "question_type": rec["question_type"],
                },
            }
            fo.write(json.dumps(obj, ensure_ascii=False) + "\n")
            n += 1
    print("wrote", n, "->", args.output)


if __name__ == "__main__":
    main()

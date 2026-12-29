#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统一题库读取示例。

用法:
    from load import load_dataset
    ds = load_dataset("data/all.jsonl")      # 返回 list[dict]
    print(len(ds), ds[0]["question"])
"""
import json
import os
from typing import Dict, Iterator, List


def iter_jsonl(path: str) -> Iterator[Dict]:
    if path.endswith(".gz"):
        import gzip
        f = gzip.open(path, "rt", encoding="utf-8")
    else:
        f = open(path, "r", encoding="utf-8")
    with f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def load_dataset(path: str) -> List[Dict]:
    if path.endswith(".parquet"):
        import pandas as pd
        return pd.read_parquet(path).to_dict(orient="records")
    return list(iter_jsonl(path))


def format_prompt(rec: Dict, system: str = "你是一个严谨的中文考试答题助手，请直接给出答案。") -> str:
    """把单条记录拼成纯文本 prompt（不含答案）。"""
    parts = [system, ""]
    if rec.get("passage"):
        parts += ["【材料】", rec["passage"], ""]
    parts += ["【题目】", rec["question"]]
    if rec.get("options"):
        parts += ["", "【选项】"] + rec["options"]
    if rec.get("question_type") == "multi_choice":
        parts += ["", "本题为多选题，答案用逗号分隔字母，如 A,C。"]
    elif rec.get("question_type") == "fill_blank":
        parts += ["", "本题为填空题，请直接作答。"]
    return "\n".join(parts)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default=os.path.join(os.path.dirname(__file__), "..", "data", "all.jsonl"))
    a = ap.parse_args()
    ds = load_dataset(a.path)
    print("total:", len(ds))
    print(format_prompt(ds[0]))
    print("--- answer:", ds[0]["answer"], "|", ds[0]["answer_text"])
    print("--- stats:", json.dumps({k: sum(1 for r in ds if r["benchmark"] == k) for k in sorted(set(r["benchmark"] for r in ds))}, ensure_ascii=False))

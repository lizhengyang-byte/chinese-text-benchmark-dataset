#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建中文纯文本评测题库（C-Eval / CMMLU / AGIEval-中文 / M3KE-dev）。

数据来源（均为公开数据集）：
  - C-Eval     : https://huggingface.co/datasets/ceval/ceval-exam      (CC BY-NC-SA 4.0)
  - CMMLU      : https://huggingface.co/datasets/lmlmcat/cmmlu         (CC BY-NC 4.0)
  - AGIEval    : https://github.com/microsoft/AGIEval (镜像 ruixiangcui/AGIEval, MIT)
  - M3KE       : https://github.com/tjunlp-lab/M3KE (仅公开带答案的 dev 集)

用法：
    python scripts/build.py --raw ./raw --out ./data
"""
import argparse
import ast
import glob
import json
import os
import re
from collections import Counter

import pandas as pd

BENCH_ORDER = {"C-Eval": 0, "CMMLU": 1, "AGIEval": 2, "M3KE": 3}
AGI_ZH_SUBSETS = [
    "gaokao-chinese", "gaokao-mathcloze", "gaokao-mathqa",
    "gaokao-biology", "gaokao-chemistry", "gaokao-geography",
    "gaokao-history", "gaokao-physics", "jec-qa-ca", "jec-qa-kd", "logiqa-zh",
]


def norm_ws(s):
    if s is None:
        return ""
    return re.sub(r"\s+", " ", str(s)).strip()


def norm_key(s):
    s = re.sub(r"\s+", "", str(s or ""))
    s = re.sub(r"[，。；：？！、（）()“”\"‘’'\-\.,;:?!]", "", s)
    return s.lower()


def parse_maybe(v):
    if v is None:
        return None
    s = str(v).strip()
    if s in ("None", "", "null"):
        return None
    if s[:1] in "[{":
        try:
            return ast.literal_eval(s)
        except Exception:
            return v
    return v


def build_ceval(raw):
    out = []
    for f in sorted(glob.glob(os.path.join(raw, "hf/ceval/*/*-00000-of-00001.parquet"))):
        sub = os.path.basename(os.path.dirname(f))
        sp = os.path.basename(f).split("-")[0]
        df = pd.read_parquet(f)
        for _, r in df.iterrows():
            opts = [f"{l}. {norm_ws(r[l])}" for l in "ABCD" if pd.notna(r[l])]
            ans = str(r["answer"]).strip().upper()
            out.append(dict(
                id=f"ceval-{sub}-{sp}-{int(r['id'])}", benchmark="C-Eval", subset=sub, split=sp,
                question_type="single_choice", passage=None, question=norm_ws(r["question"]),
                options=opts, answer=ans, answer_text=norm_ws(r.get(ans, "")),
                explanation=norm_ws(r.get("explanation", "")),
                source="https://huggingface.co/datasets/ceval/ceval-exam",
            ))
    return out


def build_cmmlu(raw):
    out = []
    for f in sorted(glob.glob(os.path.join(raw, "hf/cmmlu/x/*/*.csv"))):
        sp = os.path.basename(os.path.dirname(f))
        sub = os.path.basename(f)[:-4]
        df = pd.read_csv(f)
        for i, r in df.iterrows():
            opts = [f"{l}. {norm_ws(r[l])}" for l in "ABCD" if pd.notna(r[l])]
            ans = str(r["Answer"]).strip().upper()
            out.append(dict(
                id=f"cmmlu-{sub}-{sp}-{i}", benchmark="CMMLU", subset=sub, split=sp,
                question_type="single_choice", passage=None, question=norm_ws(r["Question"]),
                options=opts, answer=ans, answer_text=norm_ws(r.get(ans, "")),
                explanation="",
                source="https://huggingface.co/datasets/lmlmcat/cmmlu",
            ))
    return out


def build_agieval(raw):
    out = []
    for sub in AGI_ZH_SUBSETS:
        path = os.path.join(raw, "AGIEval/data/v1_1", f"{sub}.jsonl")
        rows = [json.loads(l) for l in open(path, encoding="utf-8")]
        for i, r in enumerate(rows):
            raw_opts = parse_maybe(r.get("options")) or []
            opts = []
            for j, o in enumerate(raw_opts):
                L = chr(65 + j)  # 以位置为准，修复源数据选项标号重复/错位
                txt = str(o).strip()
                m = re.match(r"^[（(]([A-D])[)）]\s*(.*)$", txt, re.S)
                if m:
                    txt = m.group(2)
                txt = norm_ws(txt)
                txt = re.sub(rf"^{L}\s*[．.、]\s*", "", txt)  # 去掉 "A．" 这类重复标号
                opts.append(f"{L}. {txt}")

            if sub == "gaokao-mathcloze":
                qtype, ans, atext = "fill_blank", norm_ws(r.get("answer")), norm_ws(r.get("answer"))
            else:
                lab = parse_maybe(r.get("label"))
                tokens = [str(x).strip().upper() for x in lab] if isinstance(lab, list) else \
                    [x for x in re.split(r"[\s,]+", str(lab).strip().upper()) if x]
                letters = []
                for t in tokens:
                    if len(t) > 1 and all(c in "ABCD" for c in t):
                        letters.extend(list(t))  # "AC"/"ABD" -> 多选
                    elif t:
                        letters.append(t)
                letters = [x for x in letters if x in "ABCD" and int(ord(x) - 65) < len(opts)]
                ans = ",".join(dict.fromkeys(letters))
                atext = "\n".join(o[3:] for o in opts if o[0] in letters)
                qtype = "multi_choice" if len(letters) > 1 else "single_choice"

            out.append(dict(
                id=f"agieval-{sub}-{i}", benchmark="AGIEval", subset=sub, split="test",
                question_type=qtype, passage=norm_ws(parse_maybe(r.get("passage"))) or None,
                question=norm_ws(r.get("question")), options=opts, answer=ans,
                answer_text=atext, explanation="",
                source="https://github.com/microsoft/AGIEval",
            ))
    return out


def build_m3ke(raw):
    out = []
    for f in sorted(glob.glob(os.path.join(raw, "M3KE/data/dev/*.jsonl"))):
        base = os.path.basename(f)[:-6]  # 学科-大类-学段
        for line in open(f, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            if not str(d.get("answer", "")).strip():
                continue
            opts = [f"{l}. {norm_ws(d[l])}" for l in "ABCD" if d.get(l)]
            ans = str(d["answer"]).strip().upper()
            out.append(dict(
                id=f"m3ke-{base}-{d.get('id')}", benchmark="M3KE", subset=base, split="dev",
                question_type="single_choice", passage=None, question=norm_ws(d["question"]),
                options=opts, answer=ans, answer_text=norm_ws(d.get(ans, "")), explanation="",
                source="https://github.com/tjunlp-lab/M3KE",
            ))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--out", default="data")
    args = ap.parse_args()

    records = build_ceval(args.raw) + build_cmmlu(args.raw) + build_agieval(args.raw) + build_m3ke(args.raw)
    raw_total = len(records)

    # 全局去重：题干 + 选项 + 材料（防止同一题干不同材料/选项被误删）
    seen, kept, dups = {}, [], []
    for r in records:
        key = "|".join([norm_key(r["question"]), norm_key("\n".join(r["options"])), norm_key(r["passage"])])
        if not norm_key(r["question"]):
            continue
        if key in seen:
            dups.append((r["id"], seen[key]))
            continue
        seen[key] = r["id"]
        kept.append(r)

    # 一致性校验
    bad = []
    for r in kept:
        if r["question_type"] == "fill_blank":
            ok = bool(r["answer"])
        else:
            letters = [o[0] for o in r["options"]]
            ok = bool(r["answer"]) and all(a in letters for a in r["answer"].split(","))
        if r["benchmark"] == "AGIEval" and not r["answer"]:
            ok = False  # AGIEval 必须有可判定答案
        if not ok:
            bad.append(r["id"])
    if bad:
        print("WARN 无效答案记录（保留原样，请核查）:", bad[:20], "共", len(bad))

    kept.sort(key=lambda r: (BENCH_ORDER[r["benchmark"]], r["subset"], r["split"], r["id"]))
    os.makedirs(args.out, exist_ok=True)

    def dump(path, rows):
        with open(path, "w", encoding="utf-8") as fo:
            for r in rows:
                fo.write(json.dumps(r, ensure_ascii=False) + "\n")

    dump(os.path.join(args.out, "all.jsonl"), kept)
    for fn, b in [("ceval", "C-Eval"), ("cmmlu", "CMMLU"), ("agieval_zh", "AGIEval"), ("m3ke_dev", "M3KE")]:
        dump(os.path.join(args.out, f"{fn}.jsonl"), [r for r in kept if r["benchmark"] == b])

    # parquet 单文件（可选，便于 pandas 读取）
    try:
        pd.DataFrame(kept).to_parquet(os.path.join(args.out, "all.parquet"), index=False)
    except Exception as e:
        print("parquet skipped:", e)

    stats = {
        "raw_total": raw_total,
        "total": len(kept),
        "duplicates_removed": len(dups),
        "by_benchmark": {},
        "by_type": dict(Counter(r["question_type"] for r in kept)),
        "by_split": dict(Counter(r["split"] for r in kept)),
    }
    for b in BENCH_ORDER:
        rows = [r for r in kept if r["benchmark"] == b]
        stats["by_benchmark"][b] = {
            "count": len(rows),
            "subsets": len(set(r["subset"] for r in rows)),
        }
    json.dump(stats, open(os.path.join(os.path.dirname(args.out.rstrip("/")), "stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in stats.items() if k != "by_benchmark"}, ensure_ascii=False, indent=2))
    for b, v in stats["by_benchmark"].items():
        print(b, v["count"], "subsets:", v["subsets"])


if __name__ == "__main__":
    main()

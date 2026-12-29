#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""下载四个中文纯文本评测集的原始文件到 raw/ 目录。"""
import argparse
import os
import subprocess
import zipfile

from huggingface_hub import hf_hub_download, snapshot_download

REPOS = {
    "AGIEval": ["https://github.com/ruixiangcui/AGIEval.git"],
    "M3KE": ["https://github.com/tjunlp-lab/M3KE.git"],
}


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def git_clone_first(urls, dest):
    if os.path.exists(os.path.join(dest, ".git")):
        print("exists:", dest)
        return
    last = None
    for u in urls:
        try:
            run(["git", "clone", "--depth", "1", "-q", u, dest])
            return
        except Exception as e:  # noqa
            last = e
            print("clone failed:", u, e)
    raise RuntimeError(f"clone failed for {dest}: {last}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="raw")
    args = ap.parse_args()
    raw = args.raw
    os.makedirs(raw, exist_ok=True)

    # 1) C-Eval
    snapshot_download(
        "ceval/ceval-exam", repo_type="dataset",
        local_dir=os.path.join(raw, "hf/ceval"),
        allow_patterns=["*/dev-*.parquet", "*/val-*.parquet", "*/test-*.parquet", "README.md"],
    )

    # 2) CMMLU
    z = hf_hub_download("lmlmcat/cmmlu", "cmmlu_v1_0_1.zip", repo_type="dataset",
                        local_dir=os.path.join(raw, "hf/cmmlu"))
    xdir = os.path.join(raw, "hf/cmmlu/x")
    if not os.path.isdir(xdir):
        with zipfile.ZipFile(z) as zf:
            zf.extractall(xdir)

    # 3) AGIEval（微软官方仓库已下线，使用社区镜像，v1_1 为官方修订版）
    git_clone_first(REPOS["AGIEval"], os.path.join(raw, "AGIEval"))

    # 4) M3KE
    git_clone_first(REPOS["M3KE"], os.path.join(raw, "M3KE"))
    print("raw data ready:", raw)


if __name__ == "__main__":
    main()

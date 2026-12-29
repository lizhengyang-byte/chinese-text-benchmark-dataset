# 中文纯文本评测题库（C-Eval / CMMLU / AGIEval / M3KE）

公开中文纯文本多学科评测题目的统一汇总，全部带标准答案，统一 JSONL 格式，可直接用于 **AI 训练（SFT/继续预训练）与评测跑分**。

- 仅中文、仅纯文字（不含多模态、不含英文任务）
- 统一字段、统一选项标号、全局去重（题干+选项+材料）
- 总量：**29,572 题**（单选题 29,449 / 多选题 7 / 填空题 116）

## 数据构成

| 数据集 | 题量 | 学科/子集 | 划分 | 说明 |
|---|---:|---:|---|---|
| C-Eval | 13,942 | 52 学科 | dev 260 / val 1,345 / test 12,337 | 中小学到大学、职业资格多学科单选 |
| CMMLU | 11,913 | 67 学科 | dev 335 / test 11,578 | 含中国传统文化、法律、公务员等中文特色学科 |
| AGIEval（中文） | 3,362 | 11 子集 | test | 高考语文/数学/理综文综、法考 JEC-QA、中文逻辑推理 |
| M3KE | 355 | 71 任务 | dev | 仅 dev 有公开答案；test 未公开答案故未收 |

AGIEval 中文 11 子集：`gaokao-chinese`、`gaokao-mathcloze`、`gaokao-mathqa`、`gaokao-biology`、`gaokao-chemistry`、`gaokao-geography`、`gaokao-history`、`gaokao-physics`、`jec-qa-ca`、`jec-qa-kd`、`logiqa-zh`。

> 未收录：LHMKE（官方仓库只有 README，数据未发布）、CMMMU（多模态）。详见 [NOTICE.md](NOTICE.md)。

## 文件

```
data/
├── all.jsonl          # 全部题目，统一格式（主文件）
├── all.parquet        # 同上，Parquet 格式
├── ceval.jsonl        # C-Eval
├── cmmlu.jsonl        # CMMLU
├── agieval_zh.jsonl   # AGIEval 中文子集
└── m3ke_dev.jsonl     # M3KE dev
scripts/
├── fetch_data.py      # 拉取原始公开数据到 raw/
├── build.py           # 清洗、统一格式、去重、生成 data/
├── load.py            # 读取与拼 prompt 示例
└── to_sft.py          # 转成 messages 格式的 SFT 数据
stats.json             # 数量统计
```

## 字段说明

```json
{
  "id": "ceval-accountant-dev-0",
  "benchmark": "C-Eval",
  "subset": "accountant",
  "split": "dev",
  "question_type": "single_choice",
  "passage": null,
  "question": "甲公司是国内一家上市公司……乙公司编制____。",
  "options": ["A. 增量预算", "B. 零基预算", "C. 固定预算", "D. 弹性预算"],
  "answer": "B",
  "answer_text": "零基预算",
  "explanation": "……",
  "source": "https://huggingface.co/datasets/ceval/ceval-exam"
}
```

| 字段 | 含义 |
|---|---|
| `id` | 全局唯一 ID（`基准-子集-划分-原序号`） |
| `benchmark` | `C-Eval` / `CMMLU` / `AGIEval` / `M3KE` |
| `subset` | 学科或任务名（原始英文 key） |
| `split` | `dev` / `val` / `test`（本仓库无 train，评测集本身不提供训练集） |
| `question_type` | `single_choice` / `multi_choice` / `fill_blank` |
| `passage` | 阅读材料/题干背景，可为 `null` |
| `question` | 题干 |
| `options` | 选项列表，形如 `["A. xxx", ...]`；填空题为空列表 |
| `answer` | 答案：单选题为字母（`B`）；多选题为逗号分隔字母（`A,C`）；填空题为答案文本 |
| `answer_text` | 答案对应的选项文本；多选以换行连接 |
| `explanation` | 解析，C-Eval 部分带解析，其余多为空串 |
| `source` | 原始数据地址 |

## 快速使用

```bash
git clone https://github.com/lizhengyang-byte/chinese-text-benchmark-dataset.git
cd chinese-text-benchmark-dataset

# 读取
python scripts/load.py data/all.jsonl

# 转 SFT（messages 格式，assistant 仅答案）
python scripts/to_sft.py --input data/all.jsonl --output data/sft.jsonl

# 转 SFT（带 C-Eval 解析）
python scripts/to_sft.py --input data/all.jsonl --output data/sft_explained.jsonl --with-explanation
```

Python 直接读：

```python
import json
rows = [json.loads(l) for l in open("data/all.jsonl", encoding="utf-8")]
print(len(rows), rows[0]["benchmark"], rows[0]["question"])
```

## 自行重建

```bash
pip install pandas pyarrow huggingface_hub
python scripts/fetch_data.py --raw raw   # 从 HF / GitHub 拉原始数据
python scripts/build.py --raw raw --out data
```

本仓库配置了 GitHub Actions（`.github/workflows/build-dataset.yml`），每次 push 自动重新拉取、构建并提交 `data/`，也可在 Actions 页面手动触发。

## 已知问题与使用提醒

1. **许可**：整体为 CC BY-NC-SA 4.0，**仅限非商业用途**；商用请分别取得原作者授权。见 [NOTICE.md](NOTICE.md)。
2. **答案公开**：C-Eval、CMMLU 原始 test 划分在 HF 版本中带答案，本仓库保留全部带答案题目；若用于刷官方榜单，只需按 `split` 字段过滤即可，但注意训练时不要在 test 上微调，否则评测失真。
3. **数据污染**：这些是公开静态题库，模型预训练阶段可能见过，评测结论偏乐观；需要防污染时可只用 `split=test` 且复核，或补充动态题库（LiveBench 等，本仓库不含）。
4. **选项标号**：AGIEval 源数据存在个别选项标号重复（如两个 C），`build.py` 按位置重排为 A/B/C/D，答案字母同步对应。
5. **去重**：按 `题干 + 选项 + 材料` 归一化后全局去重，共去掉 68 条完全重复题。
6. **M3KE**：只含 dev 355 题；其 test 集 20,122 题未公开答案，未纳入。

## 致谢

感谢 C-Eval、CMMLU、AGIEval、M3KE 作者公开数据。请在使用时引用对应论文（见 NOTICE.md）。

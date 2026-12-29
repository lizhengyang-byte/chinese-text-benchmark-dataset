# 许可与来源说明

本仓库是多个公开中文评测数据集的**汇总整理**，统一为 JSONL 格式，仅做字段归一、选项标号修正与去重，不改变原题语义。

**整体许可：CC BY-NC-SA 4.0（仅限非商业研究/学习用途）**，因为主体数据 C-Eval 与 CMMLU 均为非商业许可。若要商用，请逐一联系各数据集作者。

| 数据集 | 来源 | 规模（本仓库） | 许可 | 备注 |
|---|---|---|---|---|
| C-Eval | https://huggingface.co/datasets/ceval/ceval-exam | 13,942 | CC BY-NC-SA 4.0 | 52 学科，dev/val/test 均含答案 |
| CMMLU | https://huggingface.co/datasets/lmlmcat/cmmlu | 11,913 | CC BY-NC 4.0 | 67 学科，dev/test |
| AGIEval（中文子集） | https://github.com/microsoft/AGIEval （镜像 https://github.com/ruixiangcui/AGIEval ，v1_1） | 3,362 | MIT | 仅收 11 个中文任务；排除高考英语、SAT、LSAT、AQuA、MATH 等英文任务 |
| M3KE（dev） | https://github.com/tjunlp-lab/M3KE | 355 | 以原仓库为准 | 仅 dev 带答案；test 20,122 题未公开答案，未收录 |

未收录说明：

- **LHMKE**：官方仓库（tjunlp-lab/LHMKE）仅公开 README，数据与评测脚本未发布，无法下载。
- **CMMMU**：图文多模态，不属于纯文字，按要求排除。
- **OpenCompass / SuperCLUE**：评测平台/榜单，非单一公开题库。

引用：

- C-Eval: Huang et al., C-Eval: A Multi-Level Multi-Discipline Chinese Evaluation Suite for Foundation Models, 2023.
- CMMLU: Li et al., CMMLU: Measuring massive multitask language understanding in Chinese, 2023.
- AGIEval: Zhong et al., AGIEval: A Human-Centric Benchmark for Evaluating Foundation Models, 2023.
- M3KE: Liu et al., M3KE: A Massive Multi-Level Multi-Subject Knowledge Evaluation Benchmark for Chinese Large Language Models, 2023.

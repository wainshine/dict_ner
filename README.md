# dict_ner v4.2.2

中文地名/机构名/POI/品牌识别系统。从非结构化中文文本中切分并标注段落类型，统一分类为 ORG/POI/ADDR/UNKNOWN 四类，输出校准置信度。

- 系统版本: **v4.2.2**（代码版本唯一源: [`VERSION`](VERSION) = `4.2.2`）| 词典: **v1.5.0**（四词典统一编号）| 测试: **207 条全绿**
- 文档导航: [CHANGELOG](CHANGELOG.md) · [HANDOVER](HANDOVER.md) · [AGENTS](AGENTS.md) · [CONTRACTS](CONTRACTS.md) · [docs 文档地图](docs/README.md)

## 这是什么

- **切分（无学习）**：词典 → Trie 树 + 词成本 + 转移代价表，Viterbi 动态规划找全局最优切分路径。
- **分类（机器学习）**：GBDT 梯度提升树（500 树×4 类，78 维手工特征）判 ORG/POI/ADDR/UNKNOWN；置信度经 isotonic 校准（ECE 0.0253 val / 0.0215 test，可直接当概率用）。
- **性能**：无 GPU 依赖，单条约 1.4ms（本机 median），批量（100 条）1.39ms/条。
- 架构/管线/血缘/门禁/重建见 [docs/architecture.md](docs/architecture.md)（§1 架构 · §2 训练与词典 · §3 数据血缘 · §4 评测与门禁 · §5 重建速查）；对外契约见 [CONTRACTS.md](CONTRACTS.md)。

## 快速开始

```bash
cd /Users/wainshine/newAI/dict_ner
pip install -r requirements.txt   # v3 需要 sklearn/numpy/pandas; serve 需要 fastapi/uvicorn

# 分类 (v3 GBDT 模型, 默认入口)
python run.py classify "深圳市南山区华为技术有限公司"     # → ORG 0.98
python run.py classify --batch file.txt                  # 批量 (~1.4ms/条, 100条)
python run.py v3 classify --batch file.txt               # 显式 v3 批量

# 段切分 (三体系视图)
python run.py recognize "北京市朝阳区星巴克咖啡国贸店"
python run.py json "北京市朝阳区星巴克咖啡国贸店"

# 旧版规则链 (v2 冻结 baseline, pipeline_v2.py + /v2/)
python run.py v2 classify "广东省卫健委"

# HTTP 服务 (FastAPI)
uvicorn serve:app --host 0.0.0.0 --port 8000 --workers 4
#   POST /classify {"text": ...} (≤1024字)  POST /classify_batch {"texts": [...]} (≤2048条)
#   GET /health

python run.py info
```

输出示例：

```text
输入: 北京市朝阳区星巴克咖啡国贸店
  地名: [PROVINCE]「北京市」 | [DISTRICT]「朝阳区」 | [POI]「星巴克咖啡国贸店」
  机构: [DISTRICT]「北京市朝阳区」 | [ORG_SUFFIX]「星巴克」 | [INDUSTRY]「咖啡」 | [BRAND]「国贸」 | [ORG_SUFFIX]「店」
  POI:  [CITY]「北京市」 | [DISTRICT]「朝阳区」 | [POI]「星巴克」 | [POI]「咖啡」 | [POI]「国贸店」
```

## 架构与目录

> 原理一句话：**切分靠词典 + Viterbi 动态规划（无学习），分类靠 GBDT 梯度提升树，置信度经 isotonic 校准**。细节见 [docs/architecture.md](docs/architecture.md) §1。

```
输入文本
  │
  ├─ v3/engine/  统一 Viterbi DP 引擎 (Trie + 转移代价 + 钩子链, 三套配置: loc/org/poi)
  ├─ v3/pipeline.py  V3Pipeline 总线 (后处理: ORG_SUFFIX remap / 拆分合并 / 复合机构重识别 / 查表)
  ├─ v3/features.py  78 维特征 (段级/查表/统计/规则信号)
  └─ GBDT 分类器 (models/clf_v3.pkl, 500树×4类 + isotonic 校准)
        v3/fast_predict.py 编译化推理 (numpy 树遍历, 与 sklearn 零误差)
        输出: category + 校准 confidence + best 段切分
```

顶层目录（完整模块清单见 [docs/architecture.md](docs/architecture.md) §0）：

```text
dict_ner/
├── v3/            当前活代码 (engine/ 统一 DP 引擎, pipeline/features/train/eval)
├── v2/ + pipeline_v2.py   v2 冻结 baseline (只读)
├── core/          共享类型和常量 (SegType, Trie, config, csv_index, suffix_*)
├── run.py / serve.py     CLI 入口 / FastAPI 服务
├── models/        模型 pkl + manifest (clf_v3.pkl 现役; baseline_v39/v42/v420 归档; compact 备选)
├── dicts/         词典 pkl + export/ 审计表 + MANIFEST/SHA256SUMS (现行 v1.5.0)
├── data/          语料与切分 (不入 git)
├── scripts/ tools/      门禁/清单脚本; v3 时代训练与词典工具
├── tests/         207 条用例 (tests/legacy/ 71 条 v2 锚定 + 根目录 136 条)
├── docs/          文档地图 + 专题 (architecture/decisions/artifacts)
├── audit/         各代审计/方案报告 (只追加; 回执在 review-*/ 与 r01/)
└── VERSION / CONTRACTS.md / HANDOVER.md / AGENTS.md / CHANGELOG.md
```

## 词典与产物

| 词典 | 条目 | 大小 | 说明 |
|------|------|:--:|------|
| `dicts/loc_v1.5.0.pkl` | VILLAGE 449K / ROAD 424K / COMMUNITY 228K / CITY 90K / TOWN 67K | 29MB | NUMERIC/POI_SUB 从零建模 |
| `dicts/org_v1.5.0.pkl` | d1=57K d3=20K d4=8.7K | 1.5MB | v1.4.3 引擎重统词频 + 补丁固化 |
| `dicts/poi_v1.5.0.pkl` | d1=49K d3=4.7K d4=23.6K | 1.2MB | 位置证据剪枝 (203 词 d1→d4) |
| `dicts/brand_v1.5.0.pkl` | 91万 bigram | 9.7MB | 基于 v1.5.0 org d2 统计重训 |

**统一版本号政策**：任一词典变更，四词典版本号一起升。旧版保留：v1.2.x（v2 baseline）、v1.1.x（兜底，不可删）。

**产物哈希**：词典 42 个 pkl + 证据 JSON 的 sha256/来源/生成命令见 `dicts/MANIFEST.json` 与 `dicts/SHA256SUMS`；模型 5 个 pkl 见 `models/SHA256SUMS`；校验 `python3 scripts/gen_artifact_manifests.py --check`（说明见 [docs/artifacts.md](docs/artifacts.md)）。**可读审计面**：`dicts/export/{org,poi}_{d1,d3,d4}_export.csv` 词频表。

运行时数据表（不入 git；缺失时静默降级，见 [docs/architecture.md](docs/architecture.md) §3.5）：`dicts/d4_category_map.pkl`（8,299 条 Gaode 标注）、`dicts/suffix_category_gaode.csv`（1,520 条后缀→类别）、`data/{addr,trade,suffix}_segments_sql.csv`（200万/4万/2.4万条 SQL 三表）。

## 识别质量

### 分类评测 (test 集 38,512 条, v4.2.2 分组切分 clean 口径)

| 指标 | v4.2.2 clean (当前) | v4.1.2 旧口径 (含泄漏) | v2.2.1 规则链 |
|------|:---:|:---:|:---:|
| macro-F1 | **0.9035** | 0.9092 | 0.3702 |
| accuracy | **0.9076** | 0.9098 | 0.4463 |
| ORG F1 | 0.8605 | 0.8650 | 0.5203 |
| POI F1 | 0.9103 | 0.9115 | 0.5419 |
| ADDR F1 | 0.9276 | 0.9270 | 0.4163 |
| UNKNOWN F1 | 0.9156 | 0.9331 | 0.0024 |

> 口径说明: v4.2.0 起 test 采用**文本分组切分**（train/val/test 文本重叠 0）；旧 v4.1.2 的 0.9092 来自含 9.49% train/test 文本重叠的旧切分，两者不可直接比较。v4.2.0 模型归档 `models/clf_v3_baseline_v420.pkl`，更早的旧模型归档 `models/clf_v3_baseline_v42.pkl`。v2.2.1 规则链为旧切分历史值。v4.0.4 的标签治理（风景名胜/休闲娱乐倒挂 1,846 条）仍保留在新切分中。
>
> **seed 分布（4 seeds 42-45, 同一 final_train7 + held-out calib）**: test 0.9032~0.9053（均值 **0.9041**）、clean 0.9674~0.9703（均值 **0.9689**）、诚实子集 test 0.8972~0.9005（均值 **0.8983**）；seed42 接近均值，seed43 是最高值。v4.2.2 固定 seed42，不按 val 挑 seed；原审计的诚实子集 -0.0047/-0.0043 与 4-seed 均值 -0.0033/-0.0039 同向同量级，真实回退成立；`honest_gate` vs 上一代生产模型 v42 **FAIL**（-0.0047/-0.0043），v4.2.2 不掩盖该缺口（详见 `audit/audit_v422_self_audit.md`）。

### 三视角补充指标

| 视角 | 值 | 说明 |
|------|---|------|
| clean 子集 accuracy | **0.9689** | test 集查表确认标签的子集 (12,463 条/32.4%; 含噪标签占 ~13%)。v4.2.2 复跑，见 output/v3_clean_eval_report.md |
| ORG 纯净召回 | 74.5% (有效 ≈100%) | org_company 5200万公司名抽样100万; v4.2.0 模型复跑值，v4.2.2 未复跑（方法不变） |
| POI 纯净召回 | 59.3% (有效 **86.8~88.5%**) | split/poi 4000万抽样100万; v4.2.0 模型复跑值，v4.2.2 未复跑（方法不变）; 口径见 output/v4_poi_recall_audit.md |
| 置信度校准 | ECE=0.0253 (val) | confidence 可直接作概率路由; test ECE 0.0215 |

### 段健康度 (20万样本, `v3/seg_quality.py`; 现役产物 output/v3_seg_v412_{org,loc}.json)

| 指标 | 值 |
|------|---:|
| org 末段 ORG_SUFFIX 率 | 97.8% |
| org 后缀验证率 / 行业验证率 | 97.9% / 99.2% |
| org 地址验证率 | **98.6%** |
| LOC unknown 字符率 | 3.6% |
| 低频序列率 (org) | 4.4% |

## 文档地图

| 想了解 | 看这里 |
|---|---|
| 为什么做 / 怎么用 / 效果 | 本 README |
| 状态、待办、坑、验证命令 | [HANDOVER.md](HANDOVER.md) |
| Agent 纪律与速通 | [AGENTS.md](AGENTS.md) |
| 改了什么、哪个版本 | [CHANGELOG.md](CHANGELOG.md) |
| 入向/出向/不变量/失败模式 | [CONTRACTS.md](CONTRACTS.md) |
| 架构/管线/血缘/门禁/重建 | [docs/architecture.md](docs/architecture.md) |
| 决策与踩坑全录 | [docs/decisions.md](docs/decisions.md) |
| 产物哈希/来源/外置计划 | [docs/artifacts.md](docs/artifacts.md) |
| 全部文档位置与维护约定 | [docs/README.md](docs/README.md) |
| 各轮审计回执 | `audit/`（本轮 `audit/review-1214/AUDIT-RECEIPT.md`） |

## 重建、评估与门禁

- 完整重建流程（词典 v1.5.0 链 → 特征 → 分类器 → 门禁）：[docs/architecture.md](docs/architecture.md) §5（管线细节见 §2.1/§2.2）。
- 评估工具与产物、迭代工作流：[docs/architecture.md](docs/architecture.md) §4.4/§4.5；段级门禁标准见 §4.2。
- 已知失败不掩盖：`v3/engine/gate.py` 现状 FAIL（v1.5.0 vs legacy v1.2.x 词典代差，非引擎回归）；`v3/honest_gate.py` vs 上一代生产模型 `clf_v3_baseline_v42.pkl` 现状 FAIL（own -0.0047 val / -0.0043 test，P1 未修复，见 [HANDOVER.md](HANDOVER.md) §2）。

## 段类型说明

| 类型 | 含义 | 识别器 |
|------|------|--------|
| PROVINCE/CITY/DISTRICT/TOWN/VILLAGE/COMMUNITY/ROAD | 行政区划 | loc |
| LOCATION / ORIENTATION | 方位/位置描述 | loc |
| NUMERIC | 数字段 (门牌/楼层) | loc |
| POI_SUB | 子级点位 (号/层/栋/组) | loc |
| ORG_SUFFIX | 机构后缀段 | org |
| POI | POI后缀 | org/poi |
| INDUSTRY | 行业/业态类别 | org/poi |
| BRAND | 专名/品牌段 | org/poi |
| UNKNOWN | 未识别 | loc |

## 测试与验证

Python 3.10+（实测环境 3.14）。v2 模块 (`/v2/` + `pipeline_v2.py`) 纯标准库；`v3/` 需 scikit-learn≥1.5,<2.0（fast_predict 依赖 1.x 内部树结构）, numpy, pandas；`serve.py` 需 fastapi, uvicorn。

```bash
bash scripts/check.sh                        # 门禁：版本/文档 + 产物哈希 + 207 测试 + CLI 冒烟（末行 SUMMARY）
python3 -m unittest discover -v -s tests/    # 207 条 (tests/legacy/ 71 + 根目录 136)
```

> 门禁状态（2026-12-14，review-1214 自审）：`bash scripts/check.sh` → `ok=14 fail=0`；`--full` → `ok=15 fail=2`（仅已知 gate 词典代差 / honest_gate P1，见 [HANDOVER](HANDOVER.md) §4）。

## 已知限制

- `honest_gate` vs 上一代生产模型 v42 **FAIL**（真实回退 ~0.35~0.4pt）；cross-fit 可收回但 OOF 校准尺度待解。
- `gate.py` 词典代差 FAIL（20K diff loc 1976 / org 4249 / poi 2783）。
- 47 个 pkl（458.4MB）已入库；外置/历史清理待业主 GIT-06 批准（[docs/artifacts.md](docs/artifacts.md) §5）。
- CLI 冷启动 ~9-12s（词典/表加载）；v4.2.2 serve 压测未复测。
- 完整待办与决策见 [HANDOVER.md](HANDOVER.md) §1/§2。

## 许可

Apache License 2.0，见 [`LICENSE`](LICENSE)。版本历史见 [CHANGELOG.md](CHANGELOG.md)。

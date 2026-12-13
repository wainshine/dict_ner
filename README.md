# dict_ner v4.2.2

中文地名/机构名/POI/品牌识别系统。从非结构化中文文本中切分并标注段落类型，统一分类为 ORG/POI/ADDR/UNKNOWN 四类，输出校准置信度。

- 系统版本: **v4.2.2**（代码版本唯一源: [`VERSION`](VERSION) = `4.2.2`）| 词典: **v1.5.0**（四词典统一编号）| 测试: **207 条全绿**
- 完整版本历史: [CHANGELOG.md](CHANGELOG.md) | 交接手册: [HANDOVER.md](HANDOVER.md) | 新会话速通: [AGENTS.md](AGENTS.md) | 文档地图: [docs/README.md](docs/README.md) | 对外契约: [CONTRACTS.md](CONTRACTS.md)

## 文档体系（定位与维护原则）

文档放哪、谁维护、何时更新，唯一答案在 [docs/README.md](docs/README.md)（文档地图）。四份核心文档分工：

| 文档 | 定位 | 更新时机 |
|------|------|---------|
| `README.md`（本文件） | 门面：是什么/怎么用/效果多少 | 能力/启动/目录/限制变化 |
| `HANDOVER.md` | 交接：状态/待办/决策摘要/验证命令/下一步 | 每次会话结束前 |
| `CHANGELOG.md` | 版本历史唯一来源（只追加） | 每个可感知变化 |
| `AGENTS.md` | 新会话速通：状态/文件地图/红线/常用命令 | 状态/红线/命令变化 |
| `CONTRACTS.md` | 对外契约：入向/出向/不变量/失败模式/样例 | 接口、产物、字段、语义变化 |

原则：① 版本历史只写 CHANGELOG，README/HANDOVER 不重复变更明细；② 架构/管线/血缘/门禁写 `docs/architecture.md`，决策/踩坑写 `docs/decisions.md`；③ 代码版本只认根 `VERSION`（`4.2.2`），词典/模型版本走产物 manifest；④ 四文档版本号必须一致，发版时一并提交。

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

```
输入: 北京市朝阳区星巴克咖啡国贸店
  地名: [PROVINCE]「北京市」 | [DISTRICT]「朝阳区」 | [POI]「星巴克咖啡国贸店」
  机构: [DISTRICT]「北京市朝阳区」 | [ORG_SUFFIX]「星巴克」 | [INDUSTRY]「咖啡」 | [BRAND]「国贸」 | [ORG_SUFFIX]「店」
  POI:  [CITY]「北京市」 | [DISTRICT]「朝阳区」 | [POI]「星巴克」 | [POI]「咖啡」 | [POI]「国贸店」
```

## 系统架构

> 原理一句话：**切分靠词典 + Viterbi 动态规划（无学习），分类靠 GBDT 梯度提升树（500 树×4 类，78 维特征），置信度经 isotonic 校准**（ECE 0.0253 val / 0.0215 test，可直接当概率用）。无 GPU 依赖，单条 ~1.4ms（本机实测）。细节见 [docs/architecture.md](docs/architecture.md) §1.0。

```
输入文本
  │
  ├─ v3/engine/  统一 Viterbi DP 引擎 (Trie + 转移代价 + 钩子链, 三套配置)
  │     loc 引擎: 行政区划/道路/LOCATION/NUMERIC/POI_SUB
  │     org 引擎: d1地址段 + d3行业段 + d4后缀段
  │     poi 引擎: 同构, POI 专用词典 + 宽松约束
  │
  ├─ v3/pipeline.py  V3Pipeline 总线
  │     后处理: ORG_SUFFIX remap / 过度拆分合并 / 复合机构重识别 /
  │             TOWN-BRAND 裁决 / 括号归并
  │     查表: d4_category_map / suffix_category_gaode / SQL 三表亲和度
  │
  ├─ v3/features.py  78 维特征 (段级/查表/统计/规则信号)
  │
  └─ GBDT 分类器 (models/clf_v3.pkl, 500树×4类 + isotonic 校准)
        v3/fast_predict.py 编译化推理 (numpy 树遍历, 与 sklearn 零误差)
        输出: category + 校准 confidence + best 段切分
```

## 词典 (v1.5.0, 当前版)

| 词典 | 条目 | 大小 | 说明 |
|------|------|:--:|------|
| `dicts/loc_v1.5.0.pkl` | VILLAGE 449K / ROAD 424K / COMMUNITY 228K / CITY 90K / TOWN 67K | 29MB | NUMERIC/POI_SUB 从零建模 |
| `dicts/org_v1.5.0.pkl` | d1=57K d3=20K d4=8.7K | 1.5MB | v1.4.3 引擎重统词频 + 补丁固化 |
| `dicts/poi_v1.5.0.pkl` | d1=49K d3=4.7K d4=23.6K | 1.2MB | 位置证据剪枝 (203 词 d1→d4) |
| `dicts/brand_v1.5.0.pkl` | 91万 bigram | 9.7MB | 基于 v1.5.0 org d2 统计重训 |

**统一版本号政策**：任一词典变更，四词典版本号一起升。旧版保留：v1.2.x（v2 baseline）、v1.1.x（兜底，不可删）。

**产物哈希**：词典 42 个 pkl + 证据 JSON 的 sha256/来源/生成命令见 `dicts/MANIFEST.json` 与 `dicts/SHA256SUMS`；模型 5 个 pkl 见 `models/SHA256SUMS`。校验：`python3 scripts/gen_artifact_manifests.py --check`（说明见 [docs/artifacts.md](docs/artifacts.md)）。

**可读审计面**：`dicts/export/{org,poi}_{d1,d3,d4}_export.csv` 词频表，可直接人工抽查。

### 运行时数据表

| 文件 | 条目 | 用途 |
|------|-----:|------|
| `dicts/d4_category_map.pkl` | 8,299 | org d4 全量 Gaode 标注 (分类特征) |
| `dicts/suffix_category_gaode.csv` | 1,520 | 高置信后缀→类别 (分类特征/误杀回补依据) |
| `data/{addr,trade,suffix}_segments_sql.csv` | 200万/4万/2.4万 | SQL 时代三表 (质量过滤+亲和度特征) |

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

## 目录结构

```
dict_ner/
├── v3/                    v3 系统 (当前生产路径)
│   ├── engine/            统一 DP 引擎 (dp.py + configs.py) + gate.py 门禁
│   ├── features.py        78 维特征提取
│   ├── pipeline.py        V3Pipeline 总线 (v4.0.0 起自包含, 不再依赖 v2)
│   ├── brand_model.py     品牌 bigram 模型 (v3 自有副本)
│   ├── infer.py           V3Classifier 推理
│   ├── fast_predict.py    HistGBDT 编译化快速预测器
│   ├── calibration.py     cross-fit OOF isotonic 校准 (可选)
│   ├── train.py / labels.py / sample_pool.py / sample_unknown.py   训练链
│   ├── make_group_split.py / build_train7.py                        文本分组切分/clean 训练集构建
│   ├── precompute.py / precompute_worker.py                        16进程特征预计算
│   ├── synth_unknown.py / clean_eval.py / calibration_audit.py     数据与评估
│   ├── evaluate.py / pure_eval.py / seg_quality.py / honest_gate.py 评估/门禁
│   ├── seg_compare.py / eval_cut.py / badcase_eval.py              段级对比评估
│   ├── error_audit.py / fix_eval_labels.py / poi_recall_audit.py   v4 时代诊断与标签治理
│   ├── seq_anomaly.py / lowfreq_mine.py / struct_badcase.py        段级异常挖掘
│   ├── seq_dist_compare.py / loc_prune.py / poi_prune.py / bare_prune.py  词典挖掘
│   └── seg_compare_worker.py / eval_cut_worker.py / pure_eval_worker.py
├── v2/                  v2 冻结 baseline (v4.0.0 起平铺迁移至此)
│   ├── loc_recognizer.py / loc_builder.py / loc_importer.py
│   ├── org_recognizer.py / poi_recognizer.py / brand_model.py / eval.py
│   └── tools/             v2 时代训练/评估工具 (launch/worker/eval 系列)
├── core/                共享类型和常量 (SegType, Trie, config, csv_index, suffix_matcher, suffix_classify)
├── pipeline_v2.py       v2 统一总线 (冻结 baseline, run.py v2 使用)
├── run.py               CLI 入口
├── serve.py             FastAPI 服务 (POST /classify /classify_batch, GET /health)
├── models/              GBDT 模型 (clf_v3.pkl + manifest; clf_v3_baseline_v39/v42/v420.pkl 旧基线归档; clf_v3_compact.pkl = 150树备选小模型, 非现役基线)
├── dicts/               词典 (v1.5.0 当前 + 历史版本 + export/ 审计表 + iter_v1.5.0/ 统计中间产物)
├── data/                语料与切分 (split/ 四套语料, SQL 三表, eval splits; 原始地图语料已删有备份)
├── scripts/             数据扫描 (build_gaode_index / validate_d4_map) + 产物清单生成/门禁
├── tools/               v3 时代训练与词典工具 (stats_v3 / aggregate / patch_v14x / bake / pipeline_base)
├── docs/                文档地图 + 专题 (architecture 架构/管线/血缘/门禁, decisions 决策/踩坑, artifacts 产物哈希)
├── audit/               各代审计/方案报告 (L4 只追加; temp/ 为 v1 时代中文审计存档)
├── tests/               207 条用例 (tests/legacy/ 71 条 v2 锚定 + 根目录 136 条 v3/core/serve/metrics)
├── VERSION              代码版本唯一源 (X.Y.Z)
├── CONTRACTS.md         对外契约 (入向/出向/不变量/失败模式)
├── HANDOVER.md          交接文档 (状态/待办/决策摘要/验证/下一步)
├── AGENTS.md            新会话速通 (状态/文件地图/红线/常用命令)
└── CHANGELOG.md         完整版本历史
```

## 完整重建流程 (v1.5.0 链)

```bash
# 1. stats 重切 (v3 引擎 bootstrap, ~20min)
STATS_VERSION=v1.4.3 DICT_VERSION=v1.5.0 python3 tools/stats_launch_v3.py     # → dicts/iter_v1.5.0/ (DICT_VERSION 必填)

# 2. aggregate (~10min)
DICT_VERSION=v1.5.0 python3 tools/org_aggregate.py   # 词典版本基线 v1.5.0（与系统版本双轨）
DICT_VERSION=v1.5.0 python3 tools/poi_aggregate.py   # 词典版本基线 v1.5.0

# 3. 补丁固化 (括号/误杀回补/数字垃圾/村委会复合词/d3低频)
python3 v3/poi_prune.py --dict poi_v1.5.0.pkl --out dicts/poi_prune_v1.5.0.json --chunks 4
python3 tools/patch_v141.py --src-v v1.5.0 --dst-v v1.5.0
python3 tools/patch_v142.py --src-v v1.5.0 --dst-v v1.5.0
# bake 含 bare 注入互斥, 见 HANDOVER §2.2

# 4. loc 词典 (builder + 道路 + VILLAGE 清理 + prune/注入)
python3 tools/loc_build_v140.py       # 改版本号复用
python3 tools/merge_gaode_roads.py    # freq≥10
python3 tools/clean_loc_villages.py

# 5. brand 模型 (~2min)
python3 -c "
from v3.brand_model import BrandModel
m = BrandModel('dicts', version='v1.5.0')  # 词典版本基线（非系统版本）
m.train_from_d2_csv('dicts/iter_v1.5.0/org_d2_freqs_v1.5.0.csv', min_freq=3, min_bigram_count=10)
m.save()"

# 6. 分类器重训 (~5min; v4.2.2 clean 口径)
#    切分: 文本分组切分 (train/val/test 文本重叠 0) → data/eval_split_*
#    训练集: final_train7 = final_train6 去掉新 val/test/calib 文本 + 新 train 缺失行特征
# ⚠️ make_split.py 无条件覆盖 data/eval_split_*；现役数据先备份
python3 v3/make_split.py
python3 v3/make_group_split.py --install
python3 v3/build_train7.py --force
# ⚠️ 当前 data/v3_train_pool.csv (270万) 仍是旧蓄水池实现产物; 完整重建需按修复后脚本重新采样并重训
python3 v3/precompute.py all data/v3_train_pool.csv output/v3_feat/pool_feats.csv
python3 v3/labels.py --pool output/v3_feat/pool_feats.csv --drop-org 0.55 --drop-poi 0.55 --drop-addr 0.65 --flip 0.9 --out output/v3_feat/pool_feats_clean2.csv
python3 v3/train.py --train output/v3_feat/final_train7.csv --calib-set output/v3_feat/calib_feats.csv --random-state 42
# v4.2.2 固定 seed42; 禁止按 val 挑 seed (4-seed 均值/区间才可作比较, 见 HANDOVER #40)
# 可选 cross-fit: calib 并回训练 + 5-fold OOF isotonic (~23min; ECE 有代价, 见 HANDOVER §1.4)
# python3 v3/train.py --train output/v3_feat/final_train7.csv --calib-set output/v3_feat/calib_feats.csv --cross-fit 5
# ⚠️ final_train6 为历史产物（pool_clean2+synth+eval_train 合并脚本未入库）;
#    无备份时需从 data/v3_train_pool.csv 重跑 precompute+labels 重建
# ⚠️ clone/异地无 *.bak_v42 时，只能生成同方法等价新切分，行集合不保证一致

# 7. 门禁
python3 v3/engine/gate.py --n 20000        # 预期 FAIL: 20K diff loc 1976/org 4249/poi 2783 (词典代差, 见 HANDOVER §4.2)
python3 v3/seg_quality.py --engine org --n 200000 --v3
python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl  # 切分/训练集变更必跑 (基线=上一代生产模型)
python3 -m unittest discover -v -s tests/  # 207 全绿
```

## 评估体系

| 工具 | 用途 | 产物 |
|------|------|------|
| `v3/evaluate.py` | 混淆矩阵 + 错误仪表盘 | output/v3_error_report.md |
| `v3/clean_eval.py` | clean 子集双指标 (模型无关标签确认) | output/v3_clean_eval_report.md |
| `v3/pure_eval.py` | 纯净集召回 (org_company / split_poi) | output/v3_pure_eval_report.md |
| `v3/calibration_audit.py` | 置信度可靠性 (ECE/Brier) | output/v3_calibration_report.md |
| `v3/seg_quality.py` | 段健康度 (后缀/行业/地址验证率/低频序列) | output/v3_seg_*.json |
| `v3/honest_gate.py` | 切分/训练集变更的诚实子集门禁 (基线=上一代生产模型 v42；v420 仅作等价重训诊断；manifest 血缘 + own/shared/argmax + seed 噪声带) | output/honest_gate*.json |
| `v3/seg_compare.py` | 两版词典全量段对比 | output/v3_seg_compare_report.md (report 需显式 pattern，避免多轮产物混计) |
| `v3/eval_cut.py` | 全量重切产出 JSONL+stats | output/*_eval/*_vX/ |
| `v3/badcase_eval.py` | badcase 跨版修复率 (需先 eval_cut 再生 seq stats；否则空统计静默) | output/v*_badcase_*.md |
| `v3/engine/gate.py` | 引擎一致性门禁 (每体系段差异率 <0.5% 判 PASS，PASS/退出码同标准; **注意**: 当前 v1.5.0 词典 vs legacy v1.2.x 有代差，现状预期 FAIL；20K diff loc 1976/org 4249/poi 2783，见 HANDOVER §4.2) | 终端 |
| `v2/tools/eval_classify.py` | v2 规则链评测 (baseline 对比) | 终端/JSON |

## 迭代工作流

```
改词典 / 改引擎 / 改分类器
    │
    ├─ python3 -m unittest discover -s tests/     → 207 全绿
    ├─ v3/seg_quality.py (三体系)                  → 段健康度不降
    ├─ v3/seg_compare.py (新旧全量对比)            → diff 逐类审查
    ├─ v3/evaluate.py --feats val_feats.csv       → val macro-F1 不降
    ├─ v3/honest_gate.py (切分/训练集变更)          → 诚实子集不降, 且 seed 方差已复核
    └─ v3/badcase_eval.py                          → 修复率 (先 eval_cut 再生 stats)
    │
    v
词典版本号四同升 (统一版本政策) → 全链路重训 → 文档四件套更新 → 提交
```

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

## 依赖与测试

Python 3.10+（实测环境 3.14）。v2 模块 (`/v2/` + `pipeline_v2.py`) 纯标准库；`v3/` 需 scikit-learn≥1.5,<2.0（fast_predict 依赖 1.x 内部树结构）, numpy, pandas；`serve.py` 需 fastapi, uvicorn。

```bash
bash scripts/check.sh                        # 门禁：版本/文档 + 产物哈希 + 207 测试 + CLI 冒烟（末行 SUMMARY）
python3 -m unittest discover -v -s tests/    # 207 条 (tests/legacy/ 71 + 根目录 136)
```

许可证: Apache License 2.0 (见 `LICENSE`)。

## 版本记录

最近版本（完整历史见 [CHANGELOG.md](CHANGELOG.md)）：

| 版本 | 日期 | 一句话 |
|------|------|------|
| **v4.2.2** | 2026-11-02 | 自审计修正: seed43 是 winner's curse, 回退 seed42 (test 0.9035 / clean 0.9689 / ECE 0.0253/0.0215); 真实回退 ~0.35~0.4pt; cross-fit 可选 |
| **v4.2.1** | 2026-11-02 | ⚠️ 已被 v4.2.2 自审计推翻: seed43 单点选择偏差; 保留作过程记录 |
| **v4.2.0** | 2026-10-26 | Batch 0 安全修复 + Batch 1 文本分组切分 clean 重训 + 外部审计 P1/P2/P3 修复: headline 0.9035 (旧含泄漏口径 0.9092); 旧模型归档 |
| **v4.1.2** | 2026-09-03 | 7代会话自审计: 文档一致性修正 + 评估产物复跑确认 + HANDOVER §3.5 仓库边界 |
| **v4.1.1** | 2026-08-06 | CLI 路由修复 (recognize/json/info 切 v3) + 技术原理入文档 + 前身项目补记 |
| **v4.1.0** | 2026-08-05 | v1.6.0 词典自举实验: val 门禁未过回退, 收敛判断正式关闭 (留档) |
| **v4.0.5** | 2026-08-05 | 纯净集刷新 (POI 有效召回 85.5~87.3%) + 标签治理二轮审查收敛 |
| **v4.0.4** | 2026-08-05 | eval 标签治理 (倒挂修正) + 重训采纳, test 0.9092 同口径 +0.003 |
| **v4.0.3** | 2026-08-05 | 单条延迟 50ms→2.1ms (fast_predict 树间批量化) + macro-F1 逐类诊断 |
| **v4.0.2** | 2026-08-05 | POI 召回攻坚: D0 分层诊断 + 有效召回口径 (A 重训实验回退) |
| **v4.0.1** | 2026-08-05 | 迁移后审计 + v3 测试补齐 124→181 |
| **v4.0.0** | 2026-08-05 | v2 代码迁移 /v2/ + pipeline_v2.py + FastAPI serve.py 生产化 |
| **v3.9.2** | 2026-08-05 | AGENTS.md 速通 + v4.0.0 迁移计划 + 磁盘治理 5GB |
| **v3.9.1** | 2026-08-05 | 文档体系重构 (README/HANDOVER/CHANGELOG 三件套) |
| **v3.9.0** | 2026-08-04 | 置信度审计合格 + TOWN/BRAND 裁决 + v1.5.0 自举收敛, test 0.9059 |
| **v3.8.0** | 2026-08-04 | 统一版本号 + FastGBDT 30× + 纯净集评测 + bare 攻坚 |

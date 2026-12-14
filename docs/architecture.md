# 架构与管线（architecture）

> 文档ID：dict_ner-ARCH-001｜状态：生效 v1.1｜归属：主会话｜生效：2026-12-01（v1.1 修订 2026-12-14：目录地图/评估工具/迭代工作流自 README 迁入，落实 DOC-03 超 200 行外链 docs/）｜上游依据：[HANDOVER](../HANDOVER.md)、[README](../README.md)

> 定位：系统怎么工作——架构、训练/词典管线、数据血缘、评测与门禁、重建速查。原 `audit/HANDOVER.md` 的 §1–§4 与 §8 原文迁入（W1 M-P1-1 拆分），事实未改；位置/命名见 [docs 文档地图](./README.md)。
> 当前状态、待办、验证命令见 [HANDOVER](../HANDOVER.md)；决策记录与踩坑全录见 [decisions](./decisions.md)。红线以 [AGENTS](../AGENTS.md) 为准。

## 0. 目录地图

```text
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

## 1. 系统框架

### 1.0 技术原理速览（一段话版）

系统不是端到端大模型，是**"传统 NLP 切分 + 机器学习分类"混合架构**：
- **切分（无学习）**：词典 → Trie 树 + 词成本（IDF+长度惩罚）+ 转移代价表，**Viterbi 动态规划**找全局最优切分路径（与 jieba 同族）。知识全部在词典词频里，词频由语料自举统计产出（"自演化"）
- **分类（机器学习）**：**GBDT 梯度提升树**（sklearn HistGradientBoosting，XGBoost/LightGBM 同族），500 树×4 类串行学残差；输入是 78 维手工特征（段类型计数/地理覆盖/后缀查表/亲和度/brand bigram 分），不看原始文本
- **置信度**：isotonic 保序回归校准成真实概率（ECE 0.0253 val / 0.0215 test，可直接作概率路由）
- **推理加速**：2000 棵树编译为 numpy 数组批量遍历（v3.8.0 编译化 + v4.0.3 树间批量化），v4.2.2 本机实测单条 1.41ms

一句话：**切分靠词典+Viterbi，分类靠 GBDT，置信度靠 isotonic 校准**。选型理由（为什么不用 BERT/CRF）见 [decisions](./decisions.md) 决策记录。

### 1.1 四层架构

```
输入文本
  │
  ├─ L1 切分层: v3/engine/ 统一 Viterbi DP 引擎
  │     一个引擎类 (DPEngine) + 三套 EngineConfig (loc/org/poi)
  │     组件: Trie (碰撞=行政优先级) / 转移代价表 / 词成本(IDF+长度惩罚) /
  │           单字兜底路径 / 后处理钩子链
  │
  ├─ L2 总线层: v3/pipeline.py V3Pipeline
  │     后处理: POI→ORG_SUFFIX remap / _merge_over_split 过度拆分合并 /
  │             _detect_compound 复合机构检测重识别 / 查表 (d4_map/suffix_table/sql_suffixes)
  │
  ├─ L3 特征层: v3/features.py 78 维
  │     段级 (各 SegType 计数/覆盖率/末段类型) / 查表 (d4_map 类别 one-hot/
  │     suffix_table/sql 亲和度) / 统计 (长度/数字/英文/brand_score) /
  │     规则信号 (has_comp/has_gov/double_negative)
  │
  └─ L4 分类层: models/clf_v3.pkl
        HistGradientBoosting (500树×4类, random_state=42) + isotonic 校准
        (FrozenEstimator on held-out calib_feats; 可选 cross-fit OOF)
        + 类别乘数 (val 标定) + 拒绝阈值 → UNKNOWN
        v3/fast_predict.py: 编译化推理 (numpy 树遍历), 与 sklearn 零误差
```

### 1.2 统一 DP 引擎 (v3/engine/)

| 组件 | 说明 |
|------|------|
| Trie 构建 | `build_trie(entries)`: 碰撞时 LEVEL_ORDER 行政优先级高者胜, 同级取高频 |
| 转移代价表 | 每体系一张; org: d4 终点约束; loc: 行政层级链; poi: 允许相邻 d4 |
| 词成本 | IDF(-log((f+1)/(total+1))) + 长度惩罚 (1字+1.5, 2字+0.5, >8字+0.3/字), 下限 0.5 |
| 单字兜底 | org=UNKNOWN(2.0) / loc=CHAR(3.0, 跳标点) |
| 短 d4 惩罚 | org: 2-3 字 d4 freq<50K 且非近末尾 → 成本抬至 7.0 |
| 后处理钩子 | 见 1.3 |

### 1.3 后处理钩子链 (org 引擎为例)

```
assign_poi_types → merge_unknown (连续未识别合并) → trailing_single (末尾单字归并)
→ leading_bracket (「（」并入后续后缀段) → relabel_brand (UNKNOWN→BRAND)
→ adjudicate_town (bare TOWN 中部位+后接 INDUSTRY/POI → BRAND, 镇村合并/政府后缀保护)
```

loc 引擎钩子: merge_orientation / strip_road_conjunction ("与X路"拆分) / merge_location / merge_same_type / assign_poi_types_loc。

### 1.4 分类器

- 训练: GBDT (max_iter=500, lr=0.08, leaves=63, l2=1.0, **random_state=42 固定**) on **262.99 万样本** → CalibratedClassifierCV(FrozenEstimator, isotonic) **校准集=held-out calib_feats (23,609 行, 与 train 文本重叠 0)** → 类别乘数+拒绝阈值在 val 按 macro-F1 标定。**v4.2.2 固定 seed42，禁止按 val 挑 seed**（4-seed 均值/区间见 [HANDOVER](../HANDOVER.md) §1；winner's curse 见 [decisions](./decisions.md) #40）；`--cross-fit K` 可把 calib 并回训练并用 OOF 校准（可选，ECE 有代价，见 [decisions](./decisions.md) #41）
- FastGBDT 原理: sklearn 逐树 Python 调用慢 (0.7ms×2000), 编译化为 numpy 数组批量遍历; **注意 sklearn 节点值已含 learning_rate (lr=1.0)**; 叶掩码防止提前到叶的行弹回根节点; **v4.0.3 树间批量化**: 全部树 padding 统一节点数, (n_rows × n_trees) 同步遍历, 历史值 50ms→2.1ms; **v4.2.2 本机实测单条 1.41ms / 批量(100) 1.39ms/条**（median，Python 3.14 + `OMP_NUM_THREADS=10`，预热 20 次，单条 n=200 / 批量 n=100）
- 置信度: isotonic 校准, ECE=**0.0253** (val) / **0.0215** (test), 可直接作概率路由

## 2. 训练与词典管线

### 2.1 分类器训练全链

```
v3/sample_pool.py     Gaode 2M + Tencent 1M 弱标注采样 (按 type 分布, 剔 val/test 文本防泄漏)
                      → data/v3_train_pool.csv (270万)
                      ⚠️ 存量池仍由旧蓄水池实现生成, 偏差不可回溯; 脚本已改标准蓄水池, 重建需重采样
                      ⚠️ v4.1.0 起原始语料已删 (异地备份): sample_pool/sample_unknown/
                      build_eval_set/scripts/* 重跑需先恢复备份; 衍生产物均在库可直接用
v3/precompute.py all  16进程特征预计算 → output/v3_feat/pool_feats.csv
v3/labels.py          3-fold confident learning (v4.2.0 起 StratifiedGroupKFold group=text;
                      --drop-org 0.55 --drop-poi 0.55 --drop-addr 0.65 --flip 0.9) → pool_feats_clean2.csv
[历史] clean池 + synth UNKNOWN 5万 + eval_train → final_train6.csv (合并脚本未入库, 见 §3.5)
v3/make_group_split.py  文本 group split (StratifiedGroupKFold 5, group=text) → data/eval_split_group_*
v3/build_train7.py      final_train6 + group splits → final_train7 + calib_feats
                        (去掉新 val/test/calib 文本 + 补新 train 缺失行特征)
v3/train.py           GBDT (random_state=42 固定) + FrozenEstimator isotonic (校准集=calib_feats)
                      + val 标定 → models/clf_v3.pkl + manifest_v3.json + val_pred.csv
                      (仅 --model 为基线 clf_v3.pkl 时默认写; 实验模型需显式 --val-pred)
                      --cross-fit K: calib 并入训练 + K-fold OOF isotonic (可选)
```

### 2.2 词典构建链 (v1.5.0)

```
1. stats 重切: STATS_VERSION=v1.4.3 DICT_VERSION=v1.5.0 python3 tools/stats_launch_v3.py
   (org/poi_chunk_stats_v3.py, 用上一版引擎切分语料统计 d1/d2/d3/d4 词频)
2. aggregate: DICT_VERSION=v1.5.0 python3 tools/org_aggregate.py / poi_aggregate.py
   (剪枝 d1≥5/d3≥3/d4≥100 + loc>org 质量过滤 + split_polluted_d4 + gov seed + POI_EXCLUDE)
3. 补丁固化 (每轮 stats 后必须重跑):
   v3/poi_prune.py --dict poi_v1.5.0.pkl  (位置证据 d1→d4)
   tools/patch_v141.py --src-v v1.5.0 --dst-v v1.5.0  (括号归一化/误杀回补/数字垃圾/d1冲突)
   tools/patch_v142.py --src-v v1.5.0 --dst-v v1.5.0  (村委会复合词/d3<10)
   bake/实体化: patch_v141/v142 直接产出 baked pkl (v1.5.0, 运行时不再打补丁);
                 历史 v1.3.0 由 tools/bake_v130_dicts.py 固化
4. loc: tools/loc_build_v140.py (builder全流程) → merge_gaode_roads (freq≥10)
   → clean_loc_villages → loc_prune 重跑 + NUMERIC/POI_SUB 注入
5. brand: train_from_d2_csv(iter_v1.5.0/org_d2_freqs_v1.5.0.csv)
```

### 2.3 stats 自举机制与收敛判断

stats 用 v(N-1) 引擎切分语料统计词频 → 产出 vN 词典 → 切分又变 → 自举迭代。
收敛证据（v1.4.0→v1.5.0）：poi_prune 词数 203→8；村委会复合词新增 0；seg diff 主要来自 BRAND 碎片合并改善。**判断：已收敛；v1.6 已于 v4.1.0 验证回退并关闭，不再自举**（收益进入噪声带）。

### 2.4 统一版本号政策

任一词典变更，loc/org/poi/brand 四个 pkl 版本号一起升（未变的做内容拷贝）。当前 v1.5.0。保留：v1.2.x（v2 baseline + legacy 测试锚定）、v1.1.x（兜底，不可删）。

## 3. 数据血缘

### 3.1 原始数据

| 数据 | 规模 | 状态 |
|------|------|------|
| `data/高德amap/` | 67 文件 11GB GBK 6450万行 | **已删 (v4.1.0 磁盘治理, 有异地备份)**; 衍生产物 eval_set/pool/splits 全留存 |
| `data/腾讯地图/` | 345 文件 7.5GB GBK 7200万行 | **已删 (同上)** |
| `兴趣点A(6500w)/T(7200w) input.txt` | GBK 纯名称 | 已删 (更早期清理) |
| `地名A(7300w)/T(7200w) input.txt` | GBK 纯名称 | **已删 (v4.1.0)**; 副作用: `v2/eval.py` (冻结 LOC 采样评估器) 失效, v2 classify 运行时不受影响 |
| `公司名input.txt` | GBK 5200万公司名 | 已删 (更早期清理); split/org_company 留存 |
| `org_corpus.csv` | — | **不存在**（split/org chunks 是历史产物；上游 `org16kw.csv` 6GB 存于前身项目 yiname/poi——该目录 v4.1.0 已删，移动硬盘有备份） |
| `loc_corpus.csv` | — | **已删**（split/loc chunks 留存；上游 loc3.6kw.csv 同 yiname/poi 处置） |

### 3.2 split 语料（训练/统计的唯一来源）

| 目录 | 格式 | 规模 | 来源 | 用途 |
|------|------|-----:|------|------|
| `split/org/` | `dict,poi,idf,tag,ner,moe` | 1.65亿 | org_corpus（历史） | org 词典统计/挖掘/评估 |
| `split/poi/` | `name\tfreq` TSV | 4000万 | 兴趣点A/T → poi_dedup.py | poi 词典统计/纯净集 |
| `split/loc/` | `dict,idf` | 3635万 | loc 语料（loc36kw） | loc 词典/评估 |
| `split/org_company/` | 纯文本一行一名 | 5200万 | 公司名input.txt | **仅评测**（用户决策） |

### 3.3 SQL 三表角色变迁

`addr/trade/suffix_segments_sql.csv`（d1/d3/d4, 200万/4万/2.4万）：v1 时代是词典本体 → 现为**验证层**（aggregate 质量过滤、csv_index 亲和度特征、误杀回补依据、bare 互斥判定）。注意 `org_ratio` 衡量语料频率非实体类型，不能单独分 ORG/POI。

### 3.4 其他数据资产

- `data/areas/` 五级区划（省32/市343/区县2979/街道41353/村620574）：loc 词典 + bare 注入 + prune 证实
- `data/gov_suffix_seed.csv` 30 条 / `data/suffix_seed.csv` 2.4 万条：种子注入
- `dicts/d4_category_map.pkl` 8,299 条 / `dicts/suffix_category_gaode.csv` 1,520 条：Gaode 标注（特征+回补依据）
- `data/eval_set.csv` 18万 → `eval_split_{train,val,test}.csv`（v4.2.0 文本分组切分: 115,539/38,512/38,512; 文本重叠 0; 含室内设施 UNKNOWN）

### 3.5 仓库边界（git 追踪范围）与文件获取

**git 追踪**：全部代码 + 文档 + `dicts/*.pkl` + `models/`。**不追踪**（.gitignore）：`/data` 全部（split 语料/SQL 三表/eval splits/种子）、`dicts/poi_suffix_category.csv`、`dicts/suffix_category_gaode.csv`、`/dicts/export`、`/dicts/iter_v*`、`/output`、`dicts/*.bak|*.tmp`。

**缺失行为**：CSV 表缺失仍为静默降级——`v3/pipeline.py` suffix_table 置 `{}`、`core/csv_index.py` 亲和度 CSV 返回空 dict、`pipeline.py` sql_suffixes 置空集、`core/types.py` POI_SUFFIX_MAP 置空并 warning；git clone 后 `classify` 可运行但查表/亲和度特征全零。**词典 pkl 缺失已改为 fail-fast**（`v3/engine/configs.py:_load_org_dicts` 抛 `FileNotFoundError`；仅旧 `v1.1.1` 兜底保留 warning）；`BrandModel` 缺失仍 warning 且 `brand_score` 退 0.5；`V3Classifier` 启动时校验模型 78 维特征 schema，与 `FEATURE_NAMES` 不一致即拒绝加载。

**文件获取**：本机完整目录为准；原始地图语料在异地备份（§3.1）；衍生产物可再生——export 审计表由 stats→aggregate 链产出，`*_eval/` 由 `v3/eval_cut.py run <system>` 从 split/ 重切，v3_feat 特征文件由 `data/v3_train_pool.csv` + final_train6/group splits 重算（final_train6 合并脚本未入库，见下）。

**v4.2.0 切分/训练集复现边界**：`data/eval_split_*` 不入 git。本机保留 v4.2.0 前的 `*.bak_v42` 旧 split 时，`v3/make_group_split.py` 可从旧 split 字节级复现现役 group split（fold-major；2026-10-26 外部复核 md5 一致）；clone/异地无 `.bak_v42` 时，只能从 `v3/make_split.py` 生成**同方法等价新切分**，行集合不保证一致，指标可能小幅波动。`v3/build_train7.py` 依赖 `output/v3_feat/final_train6.csv` 作为基础；`final_train6` 的 `pool_clean2 + synth + eval_train` 合并脚本未入库（历史产物），无备份时需从 `data/v3_train_pool.csv` 重跑 `precompute + labels` 重建，训练分布可能变化。

## 4. 评测体系与门禁

### 4.1 三视角指标

| 视角 | 工具 | 当前值 |
|------|------|-------:|
| clean 口径 macro-F1 | `v3/evaluate.py` | test **0.9035** / accuracy **0.9076** (v4.2.2 文本分组切分; 旧含泄漏口径 0.9092/0.9098) |
| clean 子集 accuracy | `v3/clean_eval.py` | **0.9689**（test 集查表确认标签, 12,463 条/32.4%） |
| 纯净集召回 | `v3/pure_eval.py` | ORG **74.5%** / POI **59.3%**（v4.2.0 模型复跑；v4.2.2 未复跑, 方法不变） |
| 有效召回 (真边界剔除) | `v3/pure_eval.py report` 分层口径 | POI **86.8~88.5%** / ORG ≈100%（v4.2.0 复跑, 规则见 v3/poi_recall_audit.py） |
| 置信度 | `v3/calibration_audit.py` | ECE **0.0253** (val) / **0.0215** (test) |

### 4.2 段级门禁

| 门禁 | 工具 | 标准 |
|------|------|------|
| 引擎一致性 | `v3/engine/gate.py` | 每体系段差异率 <0.5% 判 PASS（打印与退出码同一标准）。**注意 (v4.2.0 核实)**: `build_*_engine()` 默认已取 `core.config.VERSION`（v1.5.0），gate 对比 legacy 识别器（锚定 v1.2.x 词典）必然 FAIL：20K diff **loc 1976 / org 4249 / poi 2783**，属词典代差非引擎问题；重构类变更的验收标准是 diff 计数与变更前逐项一致 |
| 段健康度 | `v3/seg_quality.py` | 后缀/行业/地址验证率不降 |
| 全量段对比 | `v3/seg_compare.py` | diff 率 + 类型迁移逐类审查；`report` 用显式 pattern，避免多轮产物混计 |
| 诚实子集 | `v3/honest_gate.py` | 切分/训练集/校准集变更必跑：排双方 train 文本 + manifest md5 校验，own/shared/argmax 三口径；默认 own tol=0.002，单 seed 噪声带 ±0.004 提示。基线取上一代生产模型 v42；v420 为同数据等价重训（Δ=0.0000），仅作诊断 |
| badcase 修复率 | `v3/badcase_eval.py` | 需先 `eval_cut` 再生 seq stats；否则空统计划为 0（静默），v4.2.0 未修 |
| eval 重切 | `v3/eval_cut.py` | 产出 output/*_eval/*_vX/ JSONL+stats |

### 4.3 磁盘治理

- `output/*_eval/` v4.1.0 起整目录清除（JSONL 13.4G + stats.json 656MB 全删，只留 3 个 `*_eval_report.md` 于 output/ 根；可再生：`v3/eval_cut.py run <system>` 从 split/ 重切）
- `output/v3_feat/chunks|feats` 临时分片可删；只留现役 `final_train7.csv` + `calib_feats.csv` + `train/val/test_feats.csv` + `val_pred.csv`（旧 final_train6 / train_feats 为 v4.2.0 前归档；可重算但 final_train6 合并脚本未入库，需按 §3.5 重建）
- `dicts/iter_vX/` 只留最新一代（现役 iter_v1.5.0；iter_v1.2.x v4.1.0 已清，iter_v1.6.0 实验结束后已清）
- v4.1.0 大清理 (~42GB)：原始语料（高德/腾讯/地名 input）删除有异地备份；v2 评测快照 json 删除；被否实验模型一律不留（数字记档即可）

### 4.4 评估工具与产物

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
| `v3/engine/gate.py` | 引擎一致性门禁 (每体系段差异率 <0.5% 判 PASS，PASS/退出码同标准; **注意**: 当前 v1.5.0 词典 vs legacy v1.2.x 有代差，现状预期 FAIL；20K diff loc 1976/org 4249/poi 2783) | 终端 |
| `v2/tools/eval_classify.py` | v2 规则链评测 (baseline 对比) | 终端/JSON |

### 4.5 迭代工作流

```text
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

## 5. 重建速查（从零到当前版）

```bash
# 环境
pip install -r requirements.txt

# 词典 (v1.5.0 链, 详见 §2.2)
STATS_VERSION=v1.4.3 DICT_VERSION=v1.5.0 python3 tools/stats_launch_v3.py
DICT_VERSION=v1.5.0 python3 tools/org_aggregate.py && DICT_VERSION=v1.5.0 python3 tools/poi_aggregate.py
python3 v3/poi_prune.py --dict poi_v1.5.0.pkl --out dicts/poi_prune_v1.5.0.json --chunks 4
python3 tools/patch_v141.py --src-v v1.5.0 --dst-v v1.5.0
python3 tools/patch_v142.py --src-v v1.5.0 --dst-v v1.5.0
# 可选严格村名规则: patch_v142 --validate-villages (默认关闭以保持 v1.5.0 重建行为)
# loc/brand 见 §2.2 第 4/5 步

# 分类器 (详见 §2.1)
# ⚠️ 首行 sample_pool/sample_unknown 需原始地图语料 (v4.1.0 已删, 从异地备份恢复后重跑);
#    跳过采样直接用库内 data/v3_train_pool.csv + eval splits 即可 (存量池为旧采样偏差, 不可回溯)
python3 v3/sample_pool.py && python3 v3/synth_unknown.py && python3 v3/sample_unknown.py
# ⚠️ make_split.py 覆盖 data/eval_split_*；现役数据先备份
python3 v3/make_split.py
python3 v3/make_group_split.py --install    # 备份旧 split 并覆盖 data/eval_split_* (文本重叠 0)
# ⚠️ build_train7 依赖 final_train6；无备份需先按 §3.5 重建
python3 v3/build_train7.py --force          # final_train7 + calib_feats (与 val/test/calib 文本隔离)
python3 v3/precompute.py all <输入> <输出>   # ×6 (pool/train/val/test/unknown_*)
python3 v3/labels.py --pool output/v3_feat/pool_feats.csv --drop-org 0.55 --drop-poi 0.55 --drop-addr 0.65 --flip 0.9 --out output/v3_feat/pool_feats_clean2.csv
python3 v3/train.py --train output/v3_feat/final_train7.csv --calib-set output/v3_feat/calib_feats.csv --random-state 42
# 可选 cross-fit: --cross-fit 5 (calib 并回训练 + OOF isotonic; ECE 有代价, 见 [decisions](./decisions.md) #41)

# 门禁 (详见 §4.2)
python3 v3/engine/gate.py --n 20000
python3 v3/seg_quality.py --engine org --n 200000 --v3
python3 v3/evaluate.py --feats output/v3_feat/test_feats.csv
python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl
python3 -m unittest discover -s tests/
```

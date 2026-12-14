# AGENTS.md — 新会话速通

> 给接手会话/agent 的 5 分钟上手文档。门面见 `README.md`，交接/待办见 `HANDOVER.md`，架构/管线/血缘/门禁见 `docs/architecture.md`，决策/踩坑全录见 `docs/decisions.md`，文档位置见 `docs/README.md`。版本历史见 `CHANGELOG.md`。
> yiAgent 规范入口：同机 `../yiAgent/docs/QUICKSTART.md`；仅 5 类情况停问（需求歧义/破坏性操作/对外发布/隐私合规/跨项目架构取舍），其余自主推进并在 CHANGELOG/HANDOVER 留痕。

## 项目一句话

中文地名/机构名/POI/品牌识别：统一 DP 引擎切分 + GBDT 分类器判 ORG/POI/ADDR/UNKNOWN，输出校准置信度。

## 当前状态

- 系统版本 **v4.2.2**（代码版本唯一源 `VERSION`；改完跑 `bash scripts/check.sh`）| 词典 **v1.5.0**（loc/org/poi/brand 四词典统一编号）| 模型 `models/clf_v3.pkl`（固定 seed42）
- 指标：test macro-F1 **0.9035** | clean accuracy **0.9689** | ECE **0.0253 (val) / 0.0215 (test)** | 单条 1.41ms / 批量 1.39ms/条 (100条, 本机 median)
- seed 分布（42-45）：test 0.9032~0.9053（均值 0.9041）、clean 0.9674~0.9703（均值 0.9689）、诚实子集 test 0.8972~0.9005（均值 0.8983）；**禁止按 val 挑 seed**（v4.2.1 的 seed43 winner's curse）
- **已知缺口**：seed42 vs 上一代生产模型 `clf_v3_baseline_v42.pkl` 的 `honest_gate` **FAIL**（-0.0047/-0.0043），真实回退 ~0.35~0.4pt 未修复；cross-fit 可收回但 ECE/校准尺度待解
- 环境：macOS，Python 3.14，纯标准库 + sklearn/numpy/pandas（仅 v3/ 需要）+ fastapi/uvicorn（仅 serve.py）
- v4.0.0：v2 代码已迁 `/v2/`（平铺）+ 根 `pipeline_v2.py`；v3 不再 import 任何 v2 模块；HTTP 服务 `serve.py`

## 上手验证（门禁 + 三连）

```bash
cd /Users/wainshine/newAI/dict_ner
git status                                        # 应干净
bash scripts/check.sh                             # 门禁：版本/产物哈希 + 207 测试 + CLI 冒烟（末行 SUMMARY）
python3 -m unittest discover -s tests/            # 207 条全绿
python3 run.py classify "深圳市南山区华为技术有限公司"   # → ORG (v3 默认入口)
python3 run.py v2 classify "广东省卫健委"           # → ORG (v2 冻结规则链)
```

## 文件地图

| 路径 | 说明 |
|------|------|
| `v3/` | **当前活代码**：engine/(统一DP引擎+gate门禁) features.py pipeline.py(自包含) brand_model.py infer.py fast_predict.py train.py labels.py make_group_split.py build_train7.py calibration.py(cross-fit 可选) honest_gate.py(诚实子集门禁) 及全套评估/挖掘工具 |
| `v2/` + 根 `pipeline_v2.py` | **v2 冻结 baseline**：识别器平铺（loc_recognizer/loc_builder/loc_importer/org_recognizer/poi_recognizer/brand_model/eval）+ v2/tools/（v2 时代 launch/worker/eval 工具） |
| `core/` | 共享：types(SegType) / config(VERSION 词典版 + SYSTEM_VERSION 系统版) / csv_index / suffix_matcher / suffix_classify |
| `serve.py` | FastAPI 服务：POST /classify /classify_batch、GET /health；压测见 output/v4_serve_bench.md（v4.0.3 旧模型；v4.2.2 未复测） |
| `models/` | clf_v3.pkl（GBDT+校准+乘数，固定 seed42）+ manifest_v3.json；clf_v3_baseline_v39/v42/v420.pkl 归档；clf_v3_compact.pkl（备选小模型，非现役）；哈希见 models/SHA256SUMS |
| `dicts/` | *v1.5.0.pkl 当前；v1.2.x=v2 baseline 保留；v1.1.x 兜底不可删；export/ 可读词频审计表；iter_v1.5.0/ stats 中间产物；哈希见 dicts/MANIFEST.json + dicts/SHA256SUMS |
| `data/` | 语料：split/{org,poi,loc,org_company}、SQL 三表、areas/、eval_split_*.csv（原始地图语料已删有异地备份，见 `docs/architecture.md` §3.1） |
| `output/` | 评估产物；`v3_feat/` 白名单制（现役 final_train7 + calib_feats + train/val/test_feats + val_pred + synth_feats + unknown_*_feats + pool_clean*_stats.json，其余可再生） |
| `tests/` | 207 条（tests/legacy/ 71 条 v2 锚定 + 根目录 136 条 v3/core/serve/metrics） |
| `VERSION` | 代码版本唯一源（`X.Y.Z`，不带 `v`）；`core/config.SYSTEM_VERSION` 在导入时由它派生（补 `v` 前缀） |
| `CONTRACTS.md` | 对外契约：四词典/模型/HTTP 的入向出向、不变量、失败模式、样例 |
| `scripts/` | 数据扫描 + 产物清单生成（`gen_artifact_manifests.py`）+ 本地门禁 `check.sh` |
| `HANDOVER.md` | 交接：状态/待办/决策摘要/验证命令/下一步（架构细节已拆到 `docs/`） |
| `docs/` | 文档地图 + 专题：`architecture.md`（架构/管线/血缘/门禁/重建）、`decisions.md`（决策/踩坑全录）、`artifacts.md`（产物哈希/校验） |
| `audit/` | 各代方案/审计报告（L4 只追加，含 `r01/`、`review-1213/`、`review-1214/` 回执） |

## 红线（违反即 reject）

1. `dicts/*v1.1.*.pkl` 兜底不可删；v1.2.x 是 v2 baseline 保留
2. v2 文件（`/v2/` + `pipeline_v2.py`）冻结只读
3. 词典任一变更 → 四词典版本号同升（统一版本政策）
4. 发版 = 代码 + README/HANDOVER/CHANGELOG/AGENTS 四文档 + git 提交，一次完成
5. 并行用 bash `&` 16 进程独立 .py（每进程单线程，总核≤24；macOS spawn 坑）；跑性能测量前先杀干净后台 worker（OpenMP 过订阅）
6. `open(p,'w').write(open(p).read())` 会先截断后读取 → 清空文件，禁止此写法
7. `v3/train.py` 默认只在 `--model` 为基线 `clf_v3.pkl` 时写 `output/v3_feat/val_pred.csv`；实验模型（`--model` 指向新文件）默认跳过，需显式 `--val-pred`（踩坑 #24/#27 的代码防护）
8. 重任务 CPU 上限：**≤10 计算线程、≤24 核**；训练用 `OMP_NUM_THREADS=10` + `nice`，特征预计算 16 进程 × 单线程；禁止满核
9. 切分/训练集/校准集变更 → 必须跑 `v3/honest_gate.py`（排除双方 train 文本的诚实子集 + manifest md5 校验）；模型对比用固定 seed 或 ≥3 seeds 均值/区间，**禁止挑 val 最高的 seed 再用 test 确认**（winner's curse，踩坑 #40）

> **Git 边界**（D-032/D-033）：本地 `add`/`commit` 允许（作者 `yiAgent` + `AI-Harness`/`AI-Model` trailer）；禁 `pull`/`push`/`tag`/合 main/改历史；`pull` 不是 commit 前置，不要求 GitHub CLI，GitHub Desktop 可用。

> **审计证据形态**（D-031）：证据内嵌回执/报告，禁止新建 `audit/r<NN>/evidence/` 逐项小文件（附件仅限单一 EVIDENCE.md）；历史目录保留不删。

## 常用命令

```bash
# 词典迭代（全链 ~1.5h）
STATS_VERSION=vOLD DICT_VERSION=vNEW python3 tools/stats_launch_v3.py  # vOLD=切分引擎, vNEW=目标词典(必填)
DICT_VERSION=vNEW python3 tools/org_aggregate.py           # aggregate
python3 tools/patch_v141.py --src-v vNEW --dst-v vNEW      # 补丁固化
# 分类器重训
python3 v3/precompute.py all <输入csv> <输出csv>            # 特征 (16进程)
python3 v3/labels.py --pool output/v3_feat/pool_feats.csv --flip 0.9
python3 v3/make_group_split.py --install                    # 文本分组切分 (零泄漏)
python3 v3/build_train7.py --force                          # final_train7 + calib_feats
python3 v3/train.py --train <final_train> --calib-set output/v3_feat/calib_feats.csv --random-state 42
python3 v3/train.py --train <final_train> --calib-set output/v3_feat/calib_feats.csv --cross-fit 5  # 可选, ECE 有代价
# 门禁/评估
python3 v3/engine/gate.py --n 20000                        # 现状 FAIL: 20K diff loc 1976/org 4249/poi 2783 (词典代差, 见 docs/architecture.md §4.2)
python3 v3/seg_quality.py --engine org --n 200000 --v3     # 段健康度
python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl  # 诚实子集门禁 (基线=上一代生产模型)
python3 v3/evaluate.py --feats output/v3_feat/test_feats.csv  # test 指标
python3 v3/seg_compare.py run <org|poi|loc> <mode>         # 全量段对比
python3 v3/poi_recall_audit.py                             # POI 召回分层诊断
python3 v3/pure_eval.py report                             # 纯净召回+有效召回(分层口径)
# 服务
uvicorn serve:app --port 8000 --workers 4                  # FastAPI 生产服务
```

## 下轮任务

v4.2.2 已落地（回退 seed42 + honest gate + cross-fit 可选；确认诚实子集真实回退 ~0.35~0.4pt）；W1 文档整改 r01 见 `audit/r01/AUDIT-RECEIPT.md`，review-1214 自审回执见 `audit/review-1214/AUDIT-RECEIPT.md`（review-1213 回执保留在 `audit/review-1213/`；自审，不替代 L2），**剩余阻塞见 `HANDOVER.md` §2**（pkl 外置需业主 GIT-06 批准、honest_gate 校准、CB-3/CB-4 代码批）。后续优先级：

1. **cross-fit 校准转正**：解决 OOF（80% 模型）与全量模型分数尺度不一致（候选：quantile alignment / K=10 / 全量模型 + 小 held-out 复核），目标 test macro-F1 ≥0.9069 且 ECE ≤0.02。
2. **Batch 2 词典链/评估工具**：`poi_prune` delete 分支、`patch_v142 --validate-villages` 默认策略（改行为需 seg_compare/gate）、`make_split` 覆盖备份、`seg_compare report` 显式 pattern、`badcase_eval` 先 `eval_cut` 再生 stats。
3. **服务/性能**：`fast_predict` N 自适应（N>~1200 走 sklearn）、新模型 serve 复测并更新 `output/v4_serve_bench.md`、CLI 冷启动缓存。
4. **数据重建**：补 `final_train6` 构建脚本/数据快照；修复后的蓄水池重采样需恢复原始语料并全门禁重训。

可选：pip 包化 `pyproject.toml`、多 worker 压测、Docker 化（用户暂缓）。已知限制：当前 270 万池为旧采样实现、clone 无 `.bak_v42` 只能生成等价新切分、CLI 冷启动 ~9-12s。

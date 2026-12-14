# CHANGELOG

> dict_ner 完整版本历史。文档分工/位置见 [docs/README.md](docs/README.md)（文档地图）。
> 系统版本 (vX.Y.Z) 指代码+算法版本; 词典版本 (v1.x.y) 指词典数据版本, v3.8.0 起四词典统一编号。

## [未发布] — review-1214 自审整改 + review-1213 自审整改 + W1 文档整改（r01）

> 自审，不替代 L2；review-1214 回执 `audit/review-1214/AUDIT-RECEIPT.md`，review-1213 回执 `audit/review-1213/AUDIT-RECEIPT.md`。模型/词典/数据零改动。

### review-1214 自审整改（2026-12-14）

**修复**

- README 收敛为门面：316→188 行（DOC-03 超 200 行外链 docs/）；重建流程/评估工具/迭代工作流归位 `docs/architecture.md` §4.4/§4.5/§5，新增 §0 目录地图；重复的版本记录表删除并指向 CHANGELOG（META-05 单一事实源）；过期 `HANDOVER §2.2/§1.4/§4.2` 指针随迁改
- `docs/artifacts.md` §6 残留项 5 过期声称修复：删除"check_drift 仍报 DAT-02/不擅自加忽略"，改为 DAT-02 已清零（`models/*.pkl` 已忽略、漂移 0；`git rm --cached`/历史清理仍待 GIT-06）（DFT-01；踩坑 #43）
- `scripts/check.sh` 诊断文案同步：`--full` 的 drift 失败提示去掉过期"CONTRACTS/模型 gitignore 存量"；治理仓路径改 `GOV_ROOT` / 兄弟目录解析（不再硬编码单机路径）
- `docs/README.md` 文档地图登记 review-1214（本轮/上轮回执分列）、AGENTS 补 D-031 证据形态与 5 类停问口径、HANDOVER/decisions 同步 review-1214 轮次

**验证**

- `bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`（207 条 unittest + 产物清单 + CLI 冒烟）
- `bash scripts/check.sh --full` → `ok=15 fail=2`（仅 gate 词典代差 / honest_gate P1 已知失败；drift 项 ✅）
- `project_selfcheck.py --project dict_ner --json --history` → PASS；`check_drift` 0；`check_links` 0；`check_handover` 不合格 0；`audit_projects` issues=0

### review-1213 自审整改（2026-12-13）

**修复**

- 系统版本真正单一来源：`core/config.py` 的 `SYSTEM_VERSION` 改为导入时读根 `VERSION`（补 `v` 前缀），删硬编码副本；`tests/test_batch0.py` 在既有用例内加"由 VERSION 派生"断言（测试数仍 207）（VER-01）
- 词典版本兜底收敛：`v3/pipeline.py`（loc/org/poi/brand 默认版本）、`v3/brand_model.py` 默认 `version`、`v3/lowfreq_mine.py` / `v3/seq_anomaly.py` / `v3/struct_badcase.py` 的引擎版本改取 `core.config.VERSION`，避免词典升版后推理/挖掘主路径静默停在旧词典
- 训练/推理统一编排：`v3/features.py` 的 `FeatureExtractor` 复用 `V3Pipeline.recognize_segments()`；`recognize()` 与 `extract_with_results()` 共用一条段识别+后处理路径，防 train/serve skew；`tests/test_v3_pipeline.py` 加契约断言（207 条不变）
- 引擎门禁判据与退出码同标准：`v3/engine/gate.py` 改为逐体系段差异率 `< --max-diff-rate`（默认 0.5%）判 PASS，`--max-diff-rate 0` 要求零差异；旧版"打印 PASS 但 total diff>0 退出 1"的口径不一致已修
- 词典构建工具 fail-fast：`tools/stats_launch_v3.py` 要求显式 `DICT_VERSION`，拒绝静默写现役 `dicts/iter_vX/` 目录；README/AGENTS/docs 的示例命令同步
- 产物清单校验收紧：`scripts/gen_artifact_manifests.py` 把 `MANIFEST.json`/`SHA256SUMS` 排除出 `local_untracked` 自引用；校验 dicts 清单 `version` 与 `core.config.VERSION` 一致、models 清单集合 = 已跟踪 pkl；重写 manifest 时保留已登记 `artifact_version`；`dicts/MANIFEST.json` 按新口径重生成（2026-12-11）
- `v3/honest_gate.py` 文档口径：回归基线固定为上一代生产模型 `clf_v3_baseline_v42.pkl`；`clf_v3_baseline_v420.pkl` 为同数据等价重训（own Δ=0.0000），只作诊断不作门禁
- DAT-02 漂移清零：`.gitignore` 补 `models/*.pkl`（不影响已跟踪 47 pkl；新模型 pkl 需显式 `git add -f` 并按 DAT-11 登记）；`docs/artifacts.md` §5 外置步骤同步（`git rm --cached`/历史清理仍待 GIT-06）

**验证**

- `bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`（含 207 条 unittest + 产物清单 + CLI 冒烟）
- `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` → 漂移 0；`project_selfcheck.py --project dict_ner` → PASS（提交后工作区干净）
- `v3/engine/gate.py` 现状仍 FAIL（v1.5.0 vs legacy v1.2.x 词典代差，已知非引擎回归）；`honest_gate` vs v42 仍 FAIL（已知 P1，见 HANDOVER §2）

### W1 文档整改（r01，2026-12-01）

> 无业务代码/模型/词典/数据变更；只动文档、文档位置、`.gitignore` 与只读产物清单脚本（回执 `audit/r01/AUDIT-RECEIPT.md`）。

### 新增

- 新增 `docs/` 文档地图 `docs/README.md`（唯一位置约定 + 活文档索引）（M-P2-1；影响：接手路径；验证：`audit_projects.py --projects dict_ner` 的 docs_dir/docs_map 通过）
- 新增 `dicts/MANIFEST.json`（51 文件 / 401.9MB）与 `dicts/SHA256SUMS`、`models/SHA256SUMS`（5 pkl / 56.5MB）（X-7；影响：词典/模型产物可校验、可追溯来源；验证：`python3 scripts/gen_artifact_manifests.py --check` 退出 0）
- 新增 `scripts/gen_artifact_manifests.py`（只读默认，`--write` 落盘，`--check` 校验）（X-7；验证：`--check` 输出 SUMMARY 且 sha256 全匹配）
- 5 个 `models/manifest_*.json` 原地补 DAT-11 字段（source/sha256/size_bytes/generator/schema_version/artifact_version/rows/retention_cut）（X-7；影响：模型血缘可校验；验证：同上 `--check`）
- 新增 `docs/artifacts.md` 产物清单/哈希/外置计划说明（X-7；影响：下游取数与 GIT-06 决策依据；验证：`shasum -a 256 -c dicts/SHA256SUMS`）
- 新增根 `VERSION`（`4.2.2`，不带 `v`）作代码版本唯一源；README/AGENTS/HANDOVER 改指针（M-P2-3；影响：版本号口径；验证：`bash scripts/check.sh` 的版本一致项通过）
- 新增 `CONTRACTS.md` 对外契约 v1.0：入向数据表、四词典/模型/HTTP/CLI 出向、9 条不变量、9 类失败模式、真实响应样例（M-P2-4；影响：下游 `name_novel` 与 serve 消费方；验证：`check_drift.py` contracts 项通过）
- 新增 `scripts/check.sh` 本地门禁：版本/文档 + 产物哈希 + 207 测试 + CLI 冒烟，`--quick`/`--full` 可选（M-P2-2；影响：交付前自检；验证：退出码 0 + 末行 `SUMMARY: ok=N fail=0`）

### 变更

- HANDOVER 由 `audit/HANDOVER.md` 迁到仓根 `HANDOVER.md`，架构/管线/血缘/门禁移入 `docs/architecture.md`，决策/踩坑移入 `docs/decisions.md`（M-P1-1；影响：接手入口与全部链接；验证：`check_handover.py --projects dict_ner`）
- `README.md`/`AGENTS.md` 的接手手册链接与目录树改为新位置（M-P1-1；影响：门面与速通；验证：`check_links.py --root .`）
- `.gitignore` 补凭据/环境层（`.env*`、`*.key`、`*.pem`、`credentials*.json` 等）（GIT-01；影响：防误入库；验证：`git check-ignore -v .env`）

## v4.2.2 (2026-11-02) — 自审计修正: seed43 是 winner's curse，回退 seed42

词典/代码逻辑未变；生产模型回退到 v4.2.0 的固定 seed42（不按 val 挑 seed）。自审计补跑 seed44/45 后推翻 v4.2.1 的「原审计回退不成立」结论：seed42 接近 4-seed 均值，seed43 是 4 个 seed 的最高值。headline 回退为 clean test **0.9035 / 0.9076**、clean 子集 **0.9689**、ECE **0.0253 (val) / 0.0215 (test)**；4-seed 均值（test macro / clean / ECE val / ECE test）**0.9041 / 0.9689 / 0.0198 / 0.0167** 作为上下文披露。测试 **207**。复核报告 `audit/audit_v422_self_audit.md`。

- **4-seed 分布（同一 final_train7 + held-out calib，只变 random_state）**: val macro-F1 0.9052~0.9082（均值 0.9060），test 0.9032~0.9053（均值 0.9041），clean 0.9674~0.9703（均值 0.9689），ECE val 0.0110~0.0300 / test 0.0078~0.0266（std ~0.009），诚实子集 val 0.9021~0.9068 / test 0.8972~0.9005。**seed42 接近均值，seed43 是最高值**
- **真实回退成立**: 诚实子集 4-seed 均值 vs 旧模型 **-0.0033 (val) / -0.0039 (test)**；seed42 -0.0047/-0.0043（接近均值），seed43 -0.0005/-0.0017（最高值）。原审计的 -0.0047/-0.0043 不是偏差抽样，方向与量级基本正确；v4.2.1 用 seed43 宣称「回退不成立」是 winner's curse
- **v4.2.1 结论作废**: 其「test 0.9035→0.9053 / clean 0.9689→0.9703 / ECE 减半」均为 seed43 单点；4-seed 均值 clean 仍 0.9689、test 0.9041、ECE 0.0198/0.0167。文档已回退并在 v4.2.1 节加警告
- **诚实门禁结果**: seed42 vs 旧模型 `honest_gate` **FAIL**（own -0.0047 val / -0.0043 test，tol 0.002）——真实回退未修复，v4.2.2 不掩盖；cross-fit (seed42) vs 旧 -0.0004/-0.0009（PASS）但 OOF 校准尺度问题未解决，不转正
- **cross-fit 仍是最有希望的修复**: seed42 cross-fit test **0.9069** / clean **0.9738** / 诚实 **0.9069/0.9013**（vs 旧 -0.0004/-0.0009，vs 4-seed 均值 +0.0028/+0.0030），但 OOF 校准 ECE 0.0325/0.0332（T=1.3 后 0.0258/0.0251），暂不转正；下一步修 OOF/全量分数尺度对齐
- **seed 协议修正**: 固定 seed（42）或 ≥3 seeds 均值/区间；**禁止从多个 seed 中挑 val 最高的一个再用 test 确认**；`honest_gate` 只用于固定 seed 候选，不用于 seed 选择（AGENTS 红线 #9 / HANDOVER #40）
- **测试/文档**: 测试维持 207；`audit_v421_honest_subset.md` 顶部加 superseded 警告；HANDOVER #40 改写为「单 seed 对比 + 挑 seed」双重教训

## v4.2.1 (2026-11-02) — 诚实子集复核修正 + seed 方差控制 + honest gate / cross-fit

> ⚠️ **本节 seed43 选择经 v4.2.2 自审计推翻（winner's curse）**：生产已回退 seed42；本节「原审计回退不成立 / 全指标优于 v4.2.0」的结论作废，保留作过程记录。修正见 v4.2.2 与 `audit/audit_v422_self_audit.md`。

词典未变；模型在 v4.2.0 clean 切分上以 `random_state=43` 重训（seed 42/43 在 val 对比后选定，test 仅确认）。headline：clean test **0.9035→0.9053** / accuracy **0.9076→0.9075**，clean 子集 **0.9689→0.9703**，ECE **0.0253/0.0215→0.0129/0.0110**，测试 **207**；本机实测单条 **1.41ms** / 批量(100) **1.39ms/条**（median；Python 3.14 + `OMP_NUM_THREADS=10`，预热 20 次，单条 n=200 / 批量 n=100）。v4.2.0 模型归档 `models/clf_v3_baseline_v420.pkl`。复核报告 `audit/audit_v421_honest_subset.md`。

- **三代审计结论复核（重要修正）**: 原报告「重训真实回退 ~0.45pt，约一半降幅不是口径切换」不成立（至少被显著高估）。同一 `final_train7` + held-out calib，只把 `random_state` 42→43：诚实子集 val 0.9017→**0.9061**（+0.0044）、test 0.8956→**0.8981**（+0.0025），与「回退」同量级；seed42 是一次偏差抽样。原报告的 -0.0047/-0.0043 应改为「~0.25~0.45pt 单 seed 噪声 + ~0.2~0.3pt calib 剥离 + ~0.1~0.2pt clean 必要成本」，没有证据支持系统性模型退化
- **calib 剥离量化**: v4.2.0 为 held-out 校准从训练剥离 23,609 行（含 1,398 条 UNKNOWN，占训练 UNKNOWN 2.5%）。并回训练（cross-fit K=5，OOF isotonic）→ test **0.9069** / clean **0.9738**，诚实子集 0.9069/0.9013（旧模型 0.9073/0.9022，差 -0.0004/-0.0009）；但 OOF（80% 数据模型）与最终全量模型分数尺度不一致，ECE 0.0325/0.0332，即使加 val temperature 也只回到 0.0258/0.0251。故 `--cross-fit K` 作为**可选能力**保留，不作生产模型
- **生产重训**: seed 43（val 0.9082 > seed42 0.9053；test 不参与选择）。test 0.9053 / clean 0.9703 / ECE 0.0129 (val) / 0.0110 (test)；`honest_gate` vs 旧模型 own Δ = **-0.0005 / -0.0017**（噪声带内 PASS），vs v4.2.0 **+0.0029 / +0.0018**（PASS）
- **新增 `v3/honest_gate.py`**: manifest 读取双方 train 文本 + md5 血缘校验 → 排除集并集 → 诚实子集 own/shared/argmax 三口径对比；默认 own（部署口径）tol=0.002，单 seed 噪声带 ±0.004 提示。切分/训练集变更必跑（AGENTS 红线 #9）
- **新增 `v3/train.py --cross-fit K` + `v3/calibration.py`**: calib 行并入训练，K-fold OOF decision_function 拟合逐类 isotonic，校准诚实且不丢训练行；推理仍是单 GBDT，延迟不变。另加 `--random-state`，`finalize_proba` 支持 confidence temperature（默认 1.0，cross-fit 自动在 val 拟合）
- **文档/测试**: README/HANDOVER/AGENTS/CHANGELOG 四件套同步；HANDOVER 新增踩坑 #40（单 seed 对比）/ #41（OOF 校准与全量模型分数尺度）；测试 196→**207**（cross-fit 校准、honest gate、temperature 回归）

## v4.2.0 (2026-10-26) — 运行时安全修复 + 文本分组切分 clean 重训 (Batch 0 + Batch 1)

词典未变；分类器在 clean 切分上重训（`final_train7`）。评测口径切换：旧 test **0.9092 / 0.9098**（含 9.49% train/test 文本重叠）→ clean test **0.9035 / 0.9076**；clean 子集 **0.9689**；ECE **0.0253 (val) / 0.0215 (test)**；测试 **196**；本机实测单条 ~1.6ms / 批量(100) ~1.2ms/条。旧模型归档 `models/clf_v3_baseline_v42.pkl`。

- **serve 并发竞态修复 (P1)**: `FeatureExtractor.extract()` 不再把三体系结果写入共享实例字段（分类器改用 `extract_with_results()` 局部结果；兼容接口 `last_results` 改 thread-local）。修复前 FastAPI 同步端点线程池并发时 `best/all` 串扰（4800 次实测 91.4% 错乱），修复后 0 错乱；新增并发回归测试
- **系统版本单一来源**: `core/config.SYSTEM_VERSION` 统一供 `run.py`/`serve.py` 使用；`/health` 与 `app.version` 从陈旧的 v4.1.1 修正为 v4.2.0
- **val_pred 防护 (P1)**: `v3/train.py` 新增 `--val-pred`；默认仅基线 `clf_v3.pkl` 写 `output/v3_feat/val_pred.csv`，实验模型默认跳过，避免踩坑 #24/#27 再次覆盖基线
- **precompute 残留清理**: `run()` 先确认 chunk 再清 `FEAT_DIR`；`merge()` 按本轮 `CHUNK_DIR` 校验特征集合，缺失即报错，不再混入旧 chunk
- **词典链 fail-fast + 原子写 (P1)**: `STATS_VERSION` 在 launcher/worker 均必填；aggregate 校验 16/16 stats 齐全；`atomic_pickle_dump`（tmp + `os.replace` + `.bak`）覆盖 aggregate/patch/bake/clean 写路径；`patch_v141` 日志名随 `--src-v/--dst-v` 动态化
- **运行时校验**: 词典 pkl 缺失改为 `FileNotFoundError`（仅旧 v1.1.1 兜底保留 warning）；`BrandModel` 缺失 warning 且 `brand_score` 退 0.5；`V3Classifier` 启动校验模型 78 维特征 schema；`clean_eval`/`calibration_audit` 与 `evaluate` 共用 `finalize_proba`，Brier 修正为最终预测类概率（标注 `pred-class`）
- **Batch 1 分组切分 (评测泄漏治理)**: 旧切分 test 9.49% / val 9.83% 行文本在 train 出现；改为 `StratifiedGroupKFold(5, group=text, seed=42)`，train/val/test = **115,539 / 38,512 / 38,512**，三集文本重叠 **0**；旧模型在新 group test 上 0.9181 仍属泄漏虚高
- **Batch 1 clean 重训**: `final_train7` = final_train6 去掉新 val/test/calib 文本（89,829 行）+ 新 train 缺失行特征（33,276 行），共 **2,629,943 行**；另划出 held-out `calib_feats` **23,609 行**（与 train 文本重叠 0）做 isotonic；训练按 ≤10 线程限流，val tuned macro-F1 **0.9053**，clean test **0.9035 / 0.9076**，clean 子集 **0.9689**，ECE **0.0253 (val) / 0.0215 (test)**；纯 eval 复跑 ORG **74.5%** / POI **59.3%**（有效 **86.8~88.5%**）
- **工作树外部审计修复 (2026-10-26, audit/audit_2026-10-26_code_audit.md)**: P1-1 `--manifest` 路径由 model 推导（实验模型默认 `manifest_<stem>.json`，不再覆盖基线）；P1-2 新增 `v3/make_group_split.py` 与 `v3/build_train7.py`（复现 group split 与 final_train7/calib，实测 2,629,943 行、calib 23,609、文本重叠 0）；P1-3 `sample_pool/sample_unknown/build_eval_set` 改标准蓄水池（**当前 270 万训练池仍由旧实现生成，偏差不可回溯**）；P1-4 `CsvIndex` 三表双检锁 + `serve` lifespan 预热；P2-1 `serve` text≤1024/batch≤2048 + 未就绪 503；P2-2 `scikit-learn<2.0` + FastCalibrated 回退日志；P2-3 `lookup_trade` 改子串索引（与旧语义对拍 4000 例 0 差异）；P2-4 `build_*_engine()` 默认取 `core.config.VERSION`，gate 现为 v1.5.0 口径（20K diff loc 1976/org 4249/poi 2783）；P2-5 `POI_SUFFIX_MAP` 缺失 warning；P3 清理死赋值/merge end/labels 0/seg_quality 短路/launch 超时/patch_v141 重复常量，另补 precompute 流式 split+header/行数校验、labels group CV+NaN 校验、metrics 未知标签报错、run.py batch 分块/参数检查、patch_v142 `--validate-villages` 可选严格规则、stats_launch 双 env 打印、CsvIndex `csv.reader` 解析；CLI 冷启动 ~9-12s（实测 9.2~11.5s，loc 词典/addr 表固有），留作已知限制
- **复核补丁 (2026-10-26, audit/audit_2026-10-26_code_audit_recheck.md)**: `make_group_split.py` train 输出改 fold-major，从 `*.bak_v42` 复跑与现役 `eval_split_*` **md5 字节级一致**；README/HANDOVER 标注 `final_train6` 合并脚本未入库、clone/无 `.bak_v42` 时只能生成同方法等价新切分（指标可能微动）。另修 `run.py v3 classify --batch` 路由（原被当作文本参数）；可选 `fast_predict.validate()` 启动自检未做（每次启动 +~2s；requirements 已限 `<2.0`，构造失败已有 warning 回退）。
- **文档复核 (2026-10-26)**: 当前延迟口径更新为单条 ~1.6ms / 批量(100) ~1.2ms；models 补 baseline_v39/v42 归档；README 目录补 make_group_split/build_train7；gate 计数、badcase_eval/seg_compare 使用限制、AGENTS 下轮任务（Batch 2/性能/数据重建）同步。
- **测试与文档**: 新增并发回归 + Batch 0 回归 + CsvIndex 锁回归（共 196）；README/AGENTS/HANDOVER/CHANGELOG 同步；HANDOVER §3.5 补词典 pkl fail-fast、#24/#27 更新、新增 #31（serve 并发串扰）/#32（eval split 泄漏）/#33（校准集 in-sample）/#34（训练满核）/#35（manifest 覆盖）/#36（分组脚本）/#37（采样偏差）/#38（懒加载/默认版本）/#39（CLI 冷启动）

## v4.1.2 (2026-09-03) — 7代会话自审计: 文档一致性修正 + 产物复跑确认

无算法/词典/模型变更（仅 `run.py VERSION`）。审计报告存档 `audit/audit_gen7_v412_audit.md`。

- **自审计**: 功能/测试全健康（188 全绿, CLI 冒烟与 README 示例逐字一致, 15 条文档命令与脚本 argparse 全吻合, 文件地图所列路径全部存在, 词典条目数属实）
- **HANDOVER 陈旧值修正**（v4.0.4/4.0.5 刷新时漏改, 新增踩坑 #30）: ECE 0.0129→0.0149 (§1.4/§4.1); POI 有效召回 84.0~85.8%→85.5~87.3% (§4.1/§6); 两处悬空 artifacts 引用 (clf_v3_poi.pkl / clf_v3_v160.pkl / iter_v1.6.0/ 已于 v4.1.0 删除) 改为指向 §4.3; gov seed 29→30 条; 维护原则"两个 VERSION 一致"不可达成的表述修正 (系统版 vs 词典版)
- **manifest 血缘修复**: `manifest_v3.json` train/val 路径字段指向不存在的临时名 (final_train6b/val_feats_v2) → 改回现役名; **md5 实证血缘未断** (final_train6.csv 与 val_feats.csv 的 md5 与 manifest 记录完全一致)
- **产物复跑确认**: `v3/evaluate.py --feats test_feats.csv --report output/v3_error_report.md` 完全复现 README 全部 test 指标 (0.9092/0.9098/四类 F1, 从此有落盘出处, 原报告系 v3.5.0 前陈旧产物); seg_quality 现役词典复测 → output/v3_seg_v412_{org,loc}.json: org 97.8/97.9/99.2/98.6/4.4 确认文档值正确 (审计初判"无产物支撑"系误对 v1.4.3 旧词典产物), 修正 README 行业 99.3→99.2 / LOC unknown 3.4→3.6; 删除陈旧孤儿 output/v3_test_report.md (旧口径 0.9059, 无引用)
- **v3.9.0 节内 addr 98.5%/98.6% 两写说明**: 98.5 出自 v1.4.3 词典产物 (v143adj), 98.6 系 v1.5.0 现役口径, 复测证实 98.6 正确, 历史条目保留不改
- **文档体系补强**: HANDOVER 新增 §3.5 仓库边界 (git 追踪范围/运行时 CSV 缺失静默降级行为/文件获取途径——clone 重建场景的最大文档缺口); AGENTS.md 纳入发版同步 ("三件套"→"四件套") + 红线补第 7 条 (val_pred.csv 覆盖坑 #24/#27); README gate 行加现状预期 FAIL 注记 + LICENSE 节 + clf_v3_compact/audit temp 说明 + v3_feat 白名单表述补全; v4_serve_bench.md 节标题 v4.0.2→v4.0.3 误标修正
- **审计遗留六项修复**: ① `v3/clean_eval.py` 新增 `--report` 落盘 → output/v3_clean_eval_report.md, **复跑发现 clean accuracy 文档值 0.9919 陈旧** (系 v3.1.0 时代旧模型, v4.0.4 标签治理换模型+改标签后从未复跑) → 现役值 **0.9719** (test, 12,477 条/32.4%), README/AGENTS/HANDOVER 三处同步修正; ② 运行时 CSV 缺失静默降级 → 加 logging.warning (core/csv_index.py 亲和度 + v3/pipeline.py d4_map/suffix_table/sql_suffixes 共 4 处, 纯日志零行为变化); ③ README 文件地图补 v4 时代 6 工具 (error_audit/fix_eval_labels/poi_recall_audit/seq_anomaly/lowfreq_mine/struct_badcase); ④ labels.py 文档命令补 `--out pool_feats_clean2.csv` (README/HANDOVER §8); ⑤ Python 版本口径 "3.10+"→"3.10+ (实测 3.14)"; ⑥ manifest_v3_compact.json 维持不动 (v3.4 归档模型历史快照不改写)
- **审计结论留档**: 不需要 project.md/HANDOFF.md (AGENTS.md+HANDOVER.md 已覆盖该角色); CONTRIBUTING 不必要; HTTP API 正式文档可选 (3 端点+FastAPI /docs)

## v4.1.1 (2026-08-06) — CLI 路由修复 + 文档体系加固

无算法/词典/模型变更。

- **CLI 路由修复**（用户发现）: `run.py` 的 `recognize`/`json`/`info`/`test` 四个命令 v4.0.0 迁移时遗留在 v2 总线上 (输出 v1.2.3 词典的段), 与"默认走 v3"的语义矛盾。`V3Pipeline` 补 `recognize`/`recognize_simple` 方法 (输出契约与 v2 一致), 四命令切 v3; 显式 `v2` 子命令不动
- **技术原理入文档**: HANDOVER 新增 §1.0 技术原理速览 (词典+Viterbi 切分 / GBDT 分类 / isotonic 校准 / numpy 编译化推理); README 架构节加通俗版一句话
- **yiname/poi 前身项目补记** (目录已删, 凭会话记录重建): HANDOVER §6 加 v1 时代四模型路线废弃决策 (BERT/CRF/边界/无监督) + §3.1 血缘修正 (org16kw.csv/公司名input.txt 上游去向: 移动硬盘备份)
- **HANDOVER §7 踩坑列表渲染修复**: 有序列表从 11./14./23. 起编导致 CommonMark 不渲染为列表, 改 `- **#N 标题**` 无序格式, 全局编号锚点保留 (CHANGELOG 有交叉引用)
- **自审二轮修复**: README 输出示例同步为 v3 真实输出 (D3 切路由后示例未更新); `V3Pipeline.recognize/recognize_simple` 补 4 条契约测试 (184→188)

## v4.1.0 (2026-08-05) — v1.6.0 词典自举实验 (门禁未过, 回退留档)

推翻 v3.9.0「v1.6 不做」决策做了一轮完整自举验证（用户拍板：现役引擎多了 adjudicate_town 钩子，值得验证）。**结论：原判断正确，已收敛**。生产保持词典 v1.5.0 + 模型 clf_v3.pkl (v4.0-labelfix)。

- **全链执行**: stats 重切 (STATS_VERSION=v1.5.0 现役引擎, 7min) → aggregate → poi_prune (move=0, 进一步收敛证据) → patch_v141/v142 → bake (bare 注入 11,052 条) → loc 内容拷贝 (v1.5.0==v1.4.3 已实证) → brand 重训 → 四词典 v1.6.0 产出
- **段级门禁**: seg_quality 三体系持平 (org 后缀 97.85%/addr 98.54%/末段 97.79%); seg_compare 抽样 20万: org diff 7.04% (BRAND +6.5K 碎化方向, 20/30 样例段变多) / poi 1.52%
- **分类器门禁未过**: v1.6.0 特征重算 + 重训 → val macro-F1 0.9056 < 0.9091 (v1.5.0 基线), test 0.9071 < 0.9092 → **回退**。v1.6.0 词典/模型/iter 全部留档 (dicts/*v1.6.0.pkl, models/clf_v3_v160.pkl, dicts/iter_v1.6.0/)
- **工具改进**: stats_launch_v3.py 输出目录 DICT_VERSION 参数化; seg_compare 新增 v150_vs_v160 模式; loc_build 链确认无 loc_corpus.csv 依赖 (走 split/loc chunks)
- **新增 `v3/seq_anomaly.py`** (结构异常挖掘: 行政逆序 R1/行政后置 R2 × 低频): 三体系 20万抽样扫描 → output/v4_seq_anomaly.md。全部异常同属**裸名碰撞家族** (bare 注入单义化的系统代价): org 6.8%/poi 4.2%/loc 12.3% 段级影响, 分类兜底不受影响; 修复候选 (尾部 bare 约束钩子) 留档未实施
- **全量低频挖掘 `v3/lowfreq_mine.py`** (2.4亿条全量 seq 频次 + 模式聚类 + 词级排行榜, ~20min): output/v4_lowfreq_{org,poi,loc}.md。低频 (≤3) 序列: org 16.5万种/0.14%、poi 13万种、loc 27万种; 排行榜证实主异常族=真区划词品牌碰撞 (惠民/石屏/古城 有真实 d1 词频, 非 bare 5000 注入)
- **demote_bare_admin 钩子实验 (回退)**: 行政后置降级钩子 (org R2 -71%/poi -30%, low_freq_seq 4.4%→3.5%, 段美观显著改善) 但分类器特征分布漂移: 不重训 -1.5pt, 重训后 val 0.9047 < 0.9091 仍未过门禁 → **段美观与分类指标不可兼得, 回退**。AddressSegment.freq 字段保留 (零差异基础设施); 实验 artifacts 已清理
- **结构 badcase 实验 (回退, badcase 留档)**: `v3/struct_badcase.py` 从训练池提取 seq 全池单例 + 段数≥13 的行 **32,633 条 (1.21%)** → output/v4_train_badcase.csv 永久保留; 剔除后重训 val 0.9086 < 0.9091 / test 0.9092 持平 → 结构噪声清洗对分类器无可见收益, 不采纳
- **死分支清理**: iter_v1.6.0/ (2.5GB) + clf_v3_v160/clf_v3_poi 被否模型 + augment 实验产物删除; v1.6.0 四词典 pkl 保留作证伪留档
- **磁盘大治理 (~42GB)**: 原始语料删除 (高德amap 11G/腾讯 7.5G/地名 input 1.7G, 有异地备份; 副作用 v2/eval.py 失效已记档 HANDOVER §3.1); v2 时代 output/*_eval JSONL 全清 (13.4G, 留 stats); dicts/iter_v1.2.x (5G) 删除; 历史特征文件 (final_train3/pool_feats) 删除可再生; v2 评测快照 json 删除。验收: 181 tests 绿 + 双 CLI + badcase_eval 引用完好
- **系统性自审修复**: 4 处文档 stale 引用修正 (AGENTS/README 文件地图、HANDOVER 重建链加"原始语料已删需备份恢复"注记); 补 tests/test_metrics.py 3 条 (181→184); 代码层全量核查 (import 解析/运行时文件存在性/AddressSegment.freq 兼容性/钩子等价回退) 无 bug
- **output/*_eval 整目录清除 (656MB)**: 引用核查确认无活依赖 (读取方全为 v2 生成期工具/死路径), 144 个 stats.json 删除, 3 个 eval_report.md 移至 output/ 根保留; eval_cut.py 可再生

## v4.0.5 (2026-08-05) — 纯净集刷新 + 标签治理二轮审查 (结论: 不动)

无代码/模型/词典变更。指标口径刷新与审计记档。

- **pure_eval 新 baseline 刷新**: ORG 纯净召回 73.9%→**74.4%** (有效 ≈100%); POI 57.5%→**58.3%**, 有效召回 84.0~85.8%→**85.5~87.3%**。标签治理无回退, 两纯净集均小幅提升
- **标签治理二轮审查 (不动)**: gaode商务住宅→ADDR (649 test, 小区/楼栋/门牌正确)、tencent建筑房产→ADDR (657, 全楼栋正确)、公司企业→ORG 个体户残留 (无 t2 类型可分, 属体系边界) — 三个候选映射均不改。至此 eval 标签治理收敛

## v4.0.4 (2026-08-05) — eval 标签治理 + 重训采纳 (test 0.9062→0.9092 同口径)

P2 诊断指出的唯一提升路径落地。词典未动；**eval 三 split 标签修正（基准变更，双口径留档）**。

- **标签治理** (`v3/fix_eval_labels.py`): 修正 build_eval_set 两条错误映射——(tencent,休闲娱乐)→ADDR 实为门店 POI (足疗/洗浴/茶庄)；(gaode,风景名胜)→ADDR 中寺/庙/公园/景区点位后缀实为 POI (自然地名保持 ADDR)。三 split 共修正 **1,846 条** (train 1128/val 381/test 369)，pool 侧同规则补丁 13,126 条；原 split 备份 `.bak_v1`，明细 output/v4_eval_label_fix.json
- **重训采纳**: final_train6 (标签修正版) 重训 → **val macro-F1 0.9054→0.9091 (+0.0037，同口径过门禁)**, **test 0.9062→0.9092 (+0.003)**; ECE 0.0149 (<0.05 合格); baseline 更换为 clf_v3.pkl (tag v4.0-labelfix-v1.5.0)，旧模型归档 clf_v3_baseline_v39.pkl
- 真错误点查: 12 条翻转 1 (奇彩网吧); 公园/寺/大厦类纯语料样本仍 ADDR——它们的训练信号不在 eval 链上，受倒挂监督消除的间接收益有限
- **口径说明**: 旧口径 test macro-F1 0.9059 (v3.9.0 以来) 与 新口径 0.9092 的差含标签修正本身 (+0.0003, baseline@新标签 0.9062); 真实模型增益 +0.003

## v4.0.3 (2026-08-05) — 单条延迟 25× + macro-F1 逐类诊断 (A 二期回退)

无算法/词典变更（A 二期特征实验回退, baseline clf_v3.pkl 不换）。

- **单条延迟 50ms → 2.1ms (25×)**: profile 定位 98% 耗时在 `fast_predict.decision_function` 逐树遍历 (2000 树 × 25 次 numpy 调用); 修复为树间批量化——全部树 padding 到统一节点数, (n_rows × n_trees) 同步遍历, numpy 调用 ~25×2000 → ~25×max_depth。与 sklearn 零误差对拍 (test_fast_predict 3 条)。serve 压测: 单 worker c=1 16→103 req/s, c=4 10→292 req/s (并发不再反噬)。批量 1.9ms/条持平
- **P2 macro-F1 逐类诊断**（`v3/error_audit.py` → output/v4_f1_error_audit.md）: 四大迁移类 (POI→ADDR 1066 / ORG→POI 873 / POI→ORG 618 / ADDR→POI 594, 占错误 87%) 以标签噪声+体系边界为主, 与 clean 0.9919 vs 含噪 0.9059 差距自洽; **含噪口径可修复空间 ~1-2pt 上限, 提升正路是评测集标签治理而非模型调参**
- **A 二期特征实验 (回退)**: `d4_strong_poi`/`poi_d4_strong_poi` 强 POI 后缀特征 (80 维) 重训 → val macro-F1 0.9035 < 0.9052 未过门禁, 12 条真错误点查 0 翻转; 回滚 features.py + 删除 f2 artifacts + val_pred.csv 恢复 baseline 重算 (HANDOVER §6/§7)

## v4.0.2 (2026-08-05) — POI 召回攻坚 (D0 诊断 + 口径分层, A 实验回退)

无算法/词典变更（D1-A 重训实验回退, baseline clf_v3.pkl 不换）。

- **漏迁移捕获**: `compute_metrics/print_metrics` 提取至 `tools/metrics.py`（v3/train|evaluate|clean_eval 依赖, 重训时才发现, 踩坑 #23）
- **POI 召回攻坚 D0 诊断**（`v3/poi_recall_audit.py` → output/v4_poi_recall_audit.md）: 纯净召回 57.5% 分解为 真边界 ~35-40pt (机关→ORG 19.4% + 交叉口/楼栋门牌/自然地名→ADDR) + 真错误 ~5-7pt (公园/寺山/广场/大厦/门店 高置信误判 ADDR); 机制=专名含地名抬 geo_cov + eval 标签寺/景区→ADDR 倒挂
- **口径分层 (B 路线, 已落地)**: `v3/pure_eval.py report` 新增分层口径——POI 有效召回 **84.0~85.8%** (真边界剔除), ORG ≈100%
- **模型修复实验 (A 路线, 回退)**: `v3/augment_poi.py` 24K 真错误模式 POI 增强重训, val 持平 0.9050 vs 0.9052, 12 条真错误点查 0 翻转 → 特征驱动非标签量不足, 决策回退 (HANDOVER §6); artifacts 留存 models/clf_v3_poi.pkl + data/v3_augment_poi.csv 备查

## v4.0.1 (2026-08-05) — 迁移后审计 + v3 测试补齐

无算法/词典变更。v4.0.0 迁移后的质量加固版本。

- **v3 测试补齐** 124 → **181 条**（+57）: `test_v3_engine.py`（DPEngine 合成小词典 21 条: Trie 碰撞优先级/词成本/短 d4 惩罚/8 个后处理钩子）、`test_v3_pipeline.py`（后处理四方法+三表懒加载 15 条）、`test_suffix_classify.py`（core 直测 6 条）、`test_v3_brand_model.py`（v3 副本 save/load 回环 6 条）、`test_fast_predict.py`（FastCalibrated vs sklearn 零误差 3 条）、`test_serve.py`（FastAPI TestClient 契约 6 条）
- **迁移后审计修复**: 三文档测试计数失真修正（实际 tests/legacy/ 71 + 根目录 110，旧文案笼统写 112+12）；README 指标表头 v3.9.0→v4.0.x；`serve.py` `@app.on_event` 废弃写法改 lifespan；迁移计划文档加"已执行"眉注

## v4.0.0 (2026-08-05) — v2 代码迁移 /v2/ + FastAPI 生产化

按 `audit/v4.0.0_migration_plan.md` 执行（用户两处拍板调整：pipeline.py 留根改名 `pipeline_v2.py`；`tests/v2/` 因与根 `v2/` 包同名冲突改为 `tests/legacy/`）。无算法/词典变更。

- **V1 切除 v3→v2 依赖**: `classify_suffix`/`_SAFE_SINGLE_SUFFIXES` 提取至 `core/suffix_classify.py`（`v2/loc_importer.py` re-export 兼容）；`v3/pipeline.py` 自包含化（COMPANY/GOV 后缀常量 + 后处理四方法 + d4_map/suffix_table/sql_suffixes 三表懒加载，逐方法复制不改逻辑）；`BrandModel` 复制为 `v3/brand_model.py`；`v3/features.py` 常量改自 `v3.pipeline`
- **V2 物理迁移**: v2 独有代码平铺迁入 `/v2/`（`loc_recognizer/loc_builder/loc_importer/org_recognizer/poi_recognizer/brand_model/eval` + `v2/tools/` 19 个 v2 时代工具）；根 `pipeline.py` → `pipeline_v2.py`（留根，文件名带版本与 `v3/pipeline.py` 区分）；112 条 legacy 测试迁 `tests/legacy/`；`loc/ org/ poi/ brand/` 四空包删除；`v3/engine/gate.py`、`v3/seg_compare_worker.py`、`v3/badcase_eval.py`、`tools/loc_build_v140.py` 的 legacy 基线 import 改 `v2.*`
- **V3 三保险**: 124 tests 全绿；gate 20K diff 计数与迁移前 HEAD 逐项一致（1943/1753/2604，该 FAIL 为既有现象——legacy 识别器锚定 v1.2.x 词典 vs v3 用 v1.5.0，非本次引入）；双 CLI 冒烟通过
- **V4 生产化**: 新增 `serve.py`（FastAPI：POST /classify、/classify_batch、GET /health，单例预加载 V3Classifier）；requirements +fastapi/uvicorn；压测（output/v4_serve_bench.md）：单条 p50 50ms/p99 52ms，批量 1.9ms/条，单 worker 并发受 GIL 限制需多 worker 水平扩展

## v3.9.2 (2026-08-05)

工程收尾版本。新增 `AGENTS.md`（新会话 5 分钟速通：验证三连/文件地图/红线/常用命令）。新增 `audit/v4.0.0_migration_plan.md`（下轮 v2→/v2/ 迁移+FastAPI 生产化的文件级计划）。磁盘治理 ~5GB（iter_v1.4.0、v3_feat 临时分片、被取代的训练合并文件、loc v1.4.0 构建中间态）。无算法变更。

## v3.9.1 (2026-08-05)

文档审计版本。README 全面更新至 v1.5.0 词典/v3 管线; HANDOVER 重构为"框架+管线+血缘+门禁+决策+踩坑"接手手册; 变更记录单拆为 CHANGELOG.md (本文件); 三文档定位与维护原则成文。无代码变更。

## v3.9.0 (2026-08-04) — 置信度审计 + 裁决钩子 + v1.5.0 二轮自举

- **置信度审计** (`v3/calibration_audit.py`): ECE=0.0129 (<0.05 合格线), Brier=0.078。0.9+ 高置信桶 2.7 万样本: 置信 0.967 vs 实际 0.962 — confidence 可作概率路由
- **中部位 TOWN/BRAND 裁决** (`_post_adjudicate_town` 钩子): bare TOWN 非开头+后接 INDUSTRY/POI → BRAND (幸福/鑫源/兴旺/腾达/利民), 镇村合并+政府后缀保护; addr 验证率 90.2%→98.5%; 影响面 5.22% 审查均为改善
- **v1.5.0 二轮自举**: stats 引擎参数化 (STATS_VERSION), v1.4.3 引擎重切; 补丁再固化 (F1 括号 131 条/F5 村委会复合词零新增自愈); seg_compare v1.4.3→v1.5.0: org 7.89% (BRAND -9.4M 碎片合并改善) / poi 4.52% / loc 0%; seg_quality addr 98.6%, low_freq_seq 4.4%
- **自举收敛判断: 词频迭代已收敛, 不建议 v1.6 再自举** (收益进入噪声带)
- test macro-F1 0.9059, 124 tests 全绿

## v3.8.0 (2026-08-04) — 统一版本号 + FastGBDT + 纯净集 + bare 攻坚

- **统一版本号政策** (用户决策): 任一词典变更, loc/org/poi/brand 四词典版本号一起升
- **N4 延迟**: `v3/fast_predict.py` HistGBDT 编译化 (numpy 向量化树遍历+isotonic 复算, 与 sklearn 零误差), 单条 classify 1.5s→50ms (30×), 批量 1.4ms/条
- **N1 纯净集评测** (output/v3_pure_eval_report.md): org_company 5200万/抽样100万 ORG 召回 73.9%, split/poi 4000万 POI 召回 57.5%——误判样例审查均为体系语义边界 (个体户门店↔机构网点), 无系统性错误
- **N2 bare 裸名攻坚**: `v3/bare_prune.py` 位置证据 (2000万语料首尾扫描) 降频 109 个商业后缀族 bare 词 (中心/商店/农场/金店/油坊/鸡场等)
- test macro-F1 0.9075

## v3.7.1 (2026-08-04) — v1.4.2 村委会复合词清除

- F5 d1 村/居委会复合词清除 1,144 条 (`tools/patch_v142.py`): 桥村村民委员会→桥村+村民委员会POI。村委会/居委会是行政机构不是村
- F6 d3 freq<10 清除 56 条
- LOC 词典同名复合词 (VILLAGE 25.4万/COMMUNITY 6.4万) **按语义差异保留**: 地址语境中"XX村委会"是地点, ORG 语境中是机构
- test macro-F1 0.9076

## v3.7.0 (2026-08-04) — v1.4.1 词典清理

- F1 括号归一化 121 条 (有限合伙）族→有限合伙 freq=69万), 新增 leading_bracket 钩子输出整段"（有限合伙）"
- F2 loc>org 误杀复合后缀回补 24 条 (广场/商场/市场/停车场/加油站等, 治"广/商"裸奔碎片) + F2b d1 冲突清理 (广场/市场/庄园 TOWN 词条) + F3 数字垃圾清理 (4S店/2元店白名单保留)
- F4 可读审计面 `dicts/export/{org,poi}_{d1,d3,d4}_*.csv`
- test macro-F1 0.9064

## v3.6.0 (2026-08-04) — v1.4.0 词频全量重统

- **stats bootstrap 换代**: 硬编码 OrgDPRecognizer(v1.1.1) → v3 引擎 v1.3.0 (`tools/org_chunk_stats_v3.py`/`poi_chunk_stats_v3.py`), org 1.65亿/poi 4000万重切统计
- aggregate 重跑 + 补丁固化 (bare互斥/d4互斥/poi_prune重推导) → org/poi_v1.4.0.pkl
- loc 重建 (builder+道路 freq≥10+VILLAGE清理+prune/NUMERIC注入) → loc_v1.4.0.pkl (ROAD 42.4万); brand_v1.4.0 重训
- 回归: seg_compare org 4.45%/poi 4.49%/loc 0.98%; badcase 修复 ORG 6.2%/POI 2.0%/LOC 0.8%; seg_quality 不降
- poi_prune 重推导 203→8 词 (v1.3.0 修复进入统计, 闭环自证)
- test macro-F1 0.9061

## v3.5.0 (2026-08-04) — UNKNOWN 真实样本 + v1.3.0 实体化 + 亿级回归

- UNKNOWN 真实样本扩充: 高德"室内设施" (会议室/桌号/摊位, 非独立实体=UNKNOWN) 23K→去重 11,754 条, 60/20/20 追加进 eval splits (support 10/9→2,360/2,361)
- 词典实体化 v1.3.0 (`tools/bake_v130_dicts.py`, 补丁烘焙, 零差异门禁 5K×3 通过)
- 亿级全量回归 (`v3/seg_compare.py`): org 2.67% / poi 7.21% / loc 10.24%, 均为设计内变化
- run.py 默认切 v3 (v2 用 `run.py v2`); classify_batch 向量化
- **v1.3.0 系统评估** (output/v1.3.0_eval_report.md): badcase 修复率 POI 18.2%/ORG 5.5%/LOC 0.9%, POI 低频序列种类 -14.5%, 无回归项
- test macro-F1 0.9000 (UNKNOWN F1 0.9064)

## v3.4.0 (2026-08-04) — POI 位置证据剪枝

- `v3/poi_prune.py`: poi 名称中 d1 词应在开头 (地址前缀), 千万语料统计首尾位置, 结尾≥85%且≥100次的 TOWN 族词 203 个从 d1 移入 d4 (酒店47.9万/商店29.4万/市场/公园/新村/南区…, SQL 在 poi 语料把后缀错标为 d1)
- 配套: bare-name 注入跳过 d4 词 (治 Trie 碰撞 TOWN 压 POI), 连带根治 ORG 侧同类残留
- POI 末段后缀率 64.7%→68.3%; test macro-F1 0.8016

## v3.3.0 (2026-08-04) — LOC 伪行政词剪枝 + 连词拆分

- 伪行政词剪枝 (`v3/loc_prune.py` → `dicts/loc_prune_v1.3.0.json`): 36 词 (超市/生鲜超市/综合门市等假CITY, 规则=未被areas证实+admin freq<1万+POI freq≥100×)
- "与X路"拆分钩子 (工业路与解放路→ROAD+与+ROAD)
- LOC addr验证率 88.5%→88.9%; test ORG/POI/ADDR F1 0.8684/0.9134/0.9247

## v3.2.0 (2026-08-04) — LOC NUMERIC/POI_SUB 从零建模

- 病灶: LOC 词典 NUMERIC/POI_SUB 两类完全为空 (转移表有规则但词典无词条), 门牌号/楼层/村组全落 UNKNOWN (占 LOC 残差 ~80%)
- 注入数字 0-9+全角 (NUMERIC, freq=5000) + 号/层/楼/栋/单元/室/组等 24 词 (POI_SUB) + 9 条转移规则
- "人民路88号"→ROAD+NUMERIC+POI_SUB, "瓦房村3组"→VILLAGE+NUMERIC+POI_SUB
- LOC diff 7.1% 审查为改善, unknown_char_rate 4.0%→3.4%; test macro-F1 0.8009

## v3.1.0 (2026-08-04) — 清洗二轮 + clean 评测子集 + ORG 商业裸名

- 标签清洗二轮: 类条件阈值 (ORG/POI 0.55, ADDR 0.65) + 高置信矛盾翻转标签 (P≥0.9, 3.5万条翻转+17.9万剔除)
- UNKNOWN 合成增广 5 万条
- clean 评测子集 (`v3/clean_eval.py`): 模型无关查表信号确认标签, val/test 各 ~31%; **clean accuracy 0.9919** — 模型在可信标签上近完美, 原始标签 macro-F1 的"错误"大部分是评测集标签噪声
- R1: bare-name 注入跳过 SQL 主导商业后缀 (38词, 修"商店/酒店→TOWN")
- test macro-F1 0.7913

## v3.0.0 (2026-08-04) — 系统性重构 (GBDT 分类器)

- 分类层学习化: GBDT (HistGradientBoosting) + isotonic 校准 + 类别乘数标定, 替代 ~20 个手调魔法数规则链
- 78 维特征 (段级/查表/统计/规则信号), 训练推理同一代码路径
- 270 万弱标注 (Gaode 2M+Tencent 1M 采样, 防 val/test 泄漏) + confident learning 3-fold 清洗 5.4%
- 统一 DP 引擎 (`v3/engine/`, 与旧识别器 20K 样本零差异)
- eval train/val/test 60/20/20 固定切分 (种子42)
- test macro-F1 0.7699 (v2.2.1: 0.3702); 测试 124 条; v2.2.1 冻结为 baseline

## v2.2.1 (2026-07-11)

段类型体系修复 (SegType.ORG_SUFFIX)。split_polluted_d4 拆分1301条 d4→d3+d4。POI_EXCLUDE_D4 精简(41→29)。_decide 查表调score。LOC VILLAGE 清理(石家庄/枣庄→CITY)。复合机构检测+重识别。过度拆分合并(SQL CSV校验)。badcase 体系。评测18万条, macro-F1=0.3702。词典 v1.2.3。测试112条。

## v2.2.0 (2026-07-11)

数据驱动 classify: d4_category_map (Gaode标注) + suffix_category_gaode (高置信后缀)。移除手工后缀列表。SQL CSV 规则 (d4∉SQL→POI)。Gaode道路名合并入LOC词典 (47万条)。gov seed 29条。

## v2.1.0 (2026-07-10)

`pipeline.classify()` 统一分类: ORG/POI/ADDR/UNKNOWN。csv_index 亲和度评分。gov suffix seed 注入。评测闭环 (18万条 eval_set + 混淆矩阵 + per-class F1)。手工后缀列表驱动。词典 v1.2.1。测试108条。

## v1.2.3 (2026-07-07)

四代审计 F1-F22 全部修复 + Finding 1-19 全部修复。F1/F3/F7 三次迭代回归修正。Trie 碰撞优先级、线程安全、LOC 裸名、gbk fallback、original 字段一致性。测试 90 条。

## v1.2.2 (2026-07-06)

架构重构: H1-H4 + 二代审计 N1-N24 全部修复。新增 `core/config.py`, `core/suffix_matcher.py`, `tools/pipeline_base.py`。删除 `geomodel/`。词典升级至 v1.1.2。测试 77 条。

## v1.2.1 (2026-07-06)

审计修复: 22/50 (Critical 2, High 4, Medium 10, Low 6)。

## v1.1.1

词典收敛版: 四词典统一 v1.1.1, brand 分离度 4.1, poi d4 覆盖 113%。

## v1.1.0

初版收敛词典。

# dict_ner 交接文档（HANDOVER）

> 文档ID：`dict_ner-HO-001`｜状态：生效｜归属：主会话｜生效：`2026-12-01`｜最近更新：`2026-12-14`
> 更新：`2026-12-14 21:15`｜更新者：DSH 主会话（review-1214 自审→自修→自验→步骤 6 收口核对）｜session_type：编码（自审/整改）
> goal：review-1214 自审 → 自修 → 自验；回执 `audit/review-1214/AUDIT-RECEIPT.md`（自审，不替代 L2）
> 下一步执行者：主会话（X-7 / CB-2 报批）｜编码会话（执行批准项）
> audit-round：`review-1214`｜回执：`audit/review-1214/AUDIT-RECEIPT.md`｜audit-baseline：`a27abe8`（review-1214 起始基线；review-1213 回执保留在 `audit/review-1213/AUDIT-RECEIPT.md`，W1 轮次 `r01` 保留在 `audit/r01/AUDIT-RECEIPT.md`）
> known_gaps / 已知缺口：见 §1 表（honest_gate P1、pkl 外置、CB-3/CB-4、tag 缺失；DAT-02 已清零）
> 关联：[README](./README.md)、[AGENTS](./AGENTS.md)、[CHANGELOG](./CHANGELOG.md)、[CONTRACTS](./CONTRACTS.md)、[docs 文档地图](./docs/README.md)

## 1. 状态快照

| 项 | 值 |
|---|---|
| 当前版本 | `v4.2.2`（代码版本唯一源：根 [`VERSION`](./VERSION) = `4.2.2`，`core/config.SYSTEM_VERSION` 由它派生；词典版本 `v1.5.0` 走产物 manifest，见 [docs/artifacts.md](./docs/artifacts.md)） |
| Git 分支 / HEAD | `main` / 回执同笔提交（`git rev-parse --short HEAD`；review-1214 起始基线 `a27abe8`，review-1213 代码整改提交 `01e96a3`） |
| 未提交改动 | 无（交付前实测 `git status --porcelain` 为空） |
| 版本域 | 产品版本（SemVer `4.2.2`）；词典/模型产物版本独立（`v1.5.0` / `v4.2.2`） |
| 最近一次验证 | `bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`；`python3 -m unittest discover -s tests/` → 207 条 OK；CLI → `ORG`；`bash scripts/check.sh --full` → `ok=15 fail=2`（gate 词典代差 / honest_gate P1；drift 已清零）；`project_selfcheck` → PASS（2026-12-14） |
| **known_gaps / 已知缺口** | ① `honest_gate` vs 上一代生产模型 `clf_v3_baseline_v42.pkl` **FAIL**（own -0.0047 val / -0.0043 test，tol 0.002），真实回退 ~0.35~0.4pt 未修复（原审计 N-01）② `dicts` 42 个 + `models` 5 个 pkl 已入库（458.4MB，哈希已登记，[docs/artifacts.md](./docs/artifacts.md)）；`.gitignore` 已补 `models/*.pkl`（DAT-02 于 2026-12-14 清零），已跟踪 47 pkl 的 `git rm --cached` + 历史清理仍需 GIT-06 业主批准（X-7 剩余）③ 代码批待业主确认：CB-3 `train.py` 写 DAT-11、CB-4 空输入补 `proba` ④ v4.2.1/v4.2.2 tag 缺失（N-03） |
| W1 回执 | `audit/r01/AUDIT-RECEIPT.md`（历史轮次，不覆盖） |
| review-1213 回执 | `audit/review-1213/AUDIT-RECEIPT.md`（自审→自修→自验；历史轮次，不覆盖） |
| review-1214 回执 | `audit/review-1214/AUDIT-RECEIPT.md`（自审→自修→自验；自审不替代 L2；历史 `rNN` 不覆盖） |
| 交付态复跑 | 回执同笔提交后实测（HEAD=`git rev-parse --short HEAD`，工作区干净）：`project_selfcheck --json --history` → **PASS**（audit_projects 问题 0、audit_evidence_dir 无 evidence/、check_handover 无不合格/无新鲜度警告、check_drift 漂移 0、check_secrets 0（含 `--history`）、check_test_gate ✅）；`bash scripts/check.sh` → `ok=14 fail=0`；`--full` → `ok=15 fail=2`（仅已知 gate/honest_gate）；`check_links` 断链 0（64 文件/104 链接）；`git status --porcelain` 为空 |
| 后台任务 | 无（`check.sh --full` 诊断已结束） |
| 环境状态 | Python 3.14；`requirements.txt` 依赖已装；`data/` 拆分语料与 SQL 三表就位（不入 git）；无凭据/环境变量需求 |

**未提交改动明细**：无。

**最近完成的事**（最多 5 条，倒序）：

1. review-1214 自审：`project_selfcheck --json --history` → PASS、`audit_projects` issues=0；按 D-031~D-033 核对证据形态（无 evidence/，`audit/temp/` 5 文件未扩）与 Git 边界（AGENTS 已写 D-032/D-033，无冲突表述）。
2. 自修：README 316→188 行（重建/评估/迭代迁入 `docs/architecture.md` §0/§4.4/§4.5，重复版本记录改 CHANGELOG 指针）；修 `docs/artifacts.md` §6.5 过期 DAT-02 声称；`scripts/check.sh` 诊断文案/治理仓路径解析同步；docs/README、AGENTS、CHANGELOG、decisions 更新到 review-1214。
3. 回执 `audit/review-1214/AUDIT-RECEIPT.md`：本轮 A-01~A-05 闭环；review-1213 未闭项 A-07~A-11 沿用挂账（P1=2 / P2=2 / P3=1）；收口按 `yiAgent/docs/14` §14.3.1 步骤 6 核对轮次，README 补 review-1214 门禁状态声明（回执 §7 附记）。
4. review-1213 未闭项二次处理（历史）：`.gitignore` 补 `models/*.pkl` → `check_drift` 1→0、`project_selfcheck` FAIL→**PASS**；Git 规则核对无冲突。
5. 已知失败不掩盖：`gate.py` 词典代差 FAIL、`honest_gate` vs v42 FAIL（P1，CB-2 报批）；`docs/artifacts.md` 外置步骤同步 `.gitignore` 已完成部分。

## 2. 待办

| 优先级 | 事项 | 下一步动作（可直接执行） | 验收标准 | 阻塞/依赖 |
|---|---|---|---|---|
| P0 | 无 | — | — | — |
| P1 | X-7 剩余（哈希已登记）：42 个 `dicts/*.pkl` + 5 个 `models/*.pkl`（401.9MB + 56.5MB）外置 | `.gitignore` 的 `models/*.pkl` 已于 2026-12-14 补（DAT-02 清零）；业主书面批准后：备份哈希清单 → `git rm --cached` 显式文件 → 评估历史清理（GIT-06）→ 外置包 + SHA256SUMS 交付下游 | `git ls-files '*.pkl'` 输出为空；`name_novel` 改读外置包后契约回归通过 | **业主批准（GIT-06 L0）**；未批准前只登记哈希、不移动不删除（[docs/artifacts.md](./docs/artifacts.md) §5） |
| P1 | `honest_gate` 真实回退未修复（审计 N-01；基线=上一代生产模型 v42） | 代码批 CB-2：cross-fit 校准尺度对齐（quantile alignment / K=10）或全量模型 + 小 held-out 复核；重训后跑 `v3/honest_gate.py` | own Δ ≥ -0.002 且 ECE ≤ 0.02 | 需重训与方案评审；会替换生产模型，须业主批准 |
| P2 | 代码批 CB-4：空输入响应补 `proba` 字段（CONTRACTS INV-6 特例） | `v3/infer.py` 空文本分支与批量分支补同构 `proba`（4 类均等/零值），加回归断言；同步 CONTRACTS | 空输入与正常输入响应键集合一致 | 待业主确认代码批（改对外契约 schema） |
| P2 | 代码批 CB-3：`v3/train.py` 重写 manifest 时固化 DAT-11 字段（sha256/source/generator/git_dirty） | 改 `train.py` 的 manifest 写入模板；重训后跑 `--check` | 重训产物 manifest 仍通过 `--check` | 待业主确认代码批；需重训验证 |
| P2 | 补 `v4.2.1`/`v4.2.2` tag（审计 N-03） | 业主人工打 tag（GIT-08）；候选提交 `v4.2.1`→`230b74d`、`v4.2.2`→`b08ed67`，体例（lightweight/annotated）由业主定；现有 9 个 tag 均为 lightweight，不移动/删除 | `git tag` 含两版本且与 `VERSION` 一致 | 业主执行（已列决策请求，见回执 §4.1） |
| P3 | `final_train6` 合并脚本入库 / CLI 冷启动 9-12s | 补 `tools/` 合并脚本与数据快照；trie 快照或常驻进程 | 从零可复现 `final_train7`；CLI < 2s | 无 |

## 3. 决策与坑

决策摘要见 §3.1，高频坑见 §3.2；完整决策记录与 43 条踩坑全录见 [docs/decisions.md](./docs/decisions.md)。

### 3.1 最近决策

| ID | 决策 | 原因 | 记录位置 |
|---|---|---|---|
| 2026-12-14-3 | review-1214 文档收敛：README 只留门面（重建/评估/迭代归位 `docs/architecture.md` §0/§4.4/§4.5，版本记录改 CHANGELOG 指针）；`docs/artifacts.md` §6 同步 DAT-02 清零 | DOC-03 "超 200 行外链 docs/" + META-05 单一事实源；修上轮"改了 §5 漏 §6"的残留声称 | 本节 + [docs/decisions.md](./docs/decisions.md) #43 + 回执 |
| 2026-12-14-1 | Git 边界按 D-032/D-033 落地：本地 `add`/`commit` 允许（作者 `yiAgent` + trailers）；只禁 `pull`/`push`/`reset`/`checkout`/改历史/tag/合 main；`pull` 不是 commit 前置，不要求 GitHub CLI/Desktop | 治理决策澄清；本仓 AGENTS 无冲突表述，补一行边界说明 | 本节 + [AGENTS](./AGENTS.md) Git 边界 |
| 2026-12-14-2 | `.gitignore` 补 `models/*.pkl`（不影响已跟踪 5 pkl；新模型 pkl 需显式 `git add -f` 并登记 DAT-11）；DAT-02 漂移清零 | 普通配置/漂移自行修复；外置/历史清理仍按 GIT-06 | 本节 + [docs/artifacts.md](./docs/artifacts.md) §5 |
| 2026-12-13-1 | `SYSTEM_VERSION` 导入时由根 `VERSION` 派生（补 `v` 前缀），删硬编码副本；缺文件/空文件 fail-fast | 落实 VER-01 唯一源；CB-1 自审闭环 | [docs/decisions.md](./docs/decisions.md) §1 |
| 2026-12-13-2 | 推理/挖掘默认词典版本统一取 `core.config.VERSION`；`FeatureExtractor` 与 `recognize()` 共用 `recognize_segments()` | 防词典升版后主路径静默停在旧词典 / train-serve skew | 《decisions》§1 + 坑 #42 |
| 2026-12-13-3 | `engine/gate.py` 逐体系差异率 <0.5% 判 PASS、退出码同标准；`stats_launch_v3.py` 要求显式 `DICT_VERSION` | 门禁可判读；防统计写回现役 `iter_v1.5.0/` | 《decisions》§1 |
| 2026-12-13-4 | 在途修复批按实测提交；模型/词典/数据零改动，未升版本、未 push | review-1213 只收自审可验证项；生产模型变更留 P1 报批 | `CHANGELOG.md` `[未发布]` |
| 2026-12-01-1 | HANDOVER 迁根并拆分：状态/待办/验证留本文件，架构/血缘/门禁进 `docs/architecture.md`，决策/踩坑进 `docs/decisions.md` | `audit/` 只留审计留痕；HANDOVER 344 行超模板 200 行上限（M-P1-1） | 本节 + [CHANGELOG](./CHANGELOG.md) `[未发布]` |
| 2026-12-01-2 | 产物先登记不改动：`dicts/MANIFEST.json` + `dicts/SHA256SUMS` + `models/SHA256SUMS`，per-model manifest 补 DAT-11 字段 | `git rm --cached`/历史清理属破坏性操作，需 GIT-06 业主批准；先做非破坏部分 | [docs/artifacts.md](./docs/artifacts.md) |
| 2026-12-01-3 | `VERSION`（`4.2.2`，不带 `v`）作代码版本唯一源；README 版本改指针 | VER-01 一格式一源；词典/模型走产物版本双轨（VER-18） | CONTRACTS.md §4 |
| 2026-12-01-4 | 不删除、不移动、不改写任何 pkl / 业务数据 / 缓存 | W1 范围红线；外置是业主决策，不是编码会话决策 | 本节 + 回执 §4 |
| 2026-12-01-5 | 契约定版 v1.0：词典 pkl + 模型 + HTTP/CLI 为 stable，`output/*` 为 experimental；下游 name_novel 为产品消费方 | 下游直接读 pkl，必须给出字段/结构/失败模式承诺（API-01/02） | [CONTRACTS](./CONTRACTS.md) §2/§5 |

### 3.2 坑（隐性知识，全录见 [docs/decisions.md](./docs/decisions.md)）

| 症状 | 触发条件 | 原因 | 规避/解决 | 状态 |
|---|---|---|---|---|
| 预测逐树调用慢到 50ms | 用 sklearn 原生 `predict` | 2000 树 × Python 调用 | `v3/fast_predict.py` 编译化；节点值已含 lr，勿重复乘（#14） | 已修 |
| 文件被清空 | `open(p,'w').write(open(p).read())` | 先截断后读取 | 禁止该写法；写临时文件再 `os.replace`（#17） | 已修 |
| 基线 `val_pred.csv` 被覆盖 | 实验重训 `--model` 指向新文件 | 旧版无条件写 | 仅基线模型默认写，实验模型需显式 `--val-pred`（#24/#27） | 已修 |
| serve 并发时 `best` 段结果错乱 | FastAPI 线程池并发 | `FeatureExtractor` 实例字段串扰 | 用 `extract_with_results()` 局部结果（#31） | 已修 |
| test 指标虚高 | 旧切分同文本跨集 | 行随机切分泄漏 | `StratifiedGroupKFold(group=text)`，三集重叠 0（#32） | 已修 |
| 训练吃满 CPU | sklearn HistGBDT 默认 OpenMP | 默认全核 | `OMP_NUM_THREADS=10` + `nice`（#34） | 约束 |
| 单 seed 判回归 / 挑 seed | 只跑 1-2 个 seed | 噪声 ±0.004 + winner's curse | 固定 seed42 或 ≥3 seeds 均值；禁止按 val 挑 seed（#40） | 规则 |
| cross-fit ECE 变差 | OOF 80% 模型 vs 全量模型分数尺度不一致 | 校准尺度偏移 | 暂不转正；候选 quantile alignment（#41） | 未修 |
| 升版后推理/挖掘仍用旧词典 | 默认参数写死 `v1.5.0`/`v1.1.1` | 默认版本未接 `core.config.VERSION` | 默认值取配置 + 三方一致断言（#42） | 已修（review-1213） |
| 文档修复只改一处声称 | 同一事实两处记载（§5 与 §6） | 上轮改 `docs/artifacts.md` §5 漏 §6，§6 仍写"仍报 DAT-02" | 修完全文 grep 旧声称；状态类句子以脚本实测为准（#43） | 已修（review-1214） |
| 门禁 `gate.py` 现状 FAIL | 与 legacy v1.2.x 词典对比 | 词典代差（v1.5.0），非引擎回归 | 只做 diff 计数逐项核对（20K diff loc 1976/org 4249/poi 2783） | 已知 |
| CLI 冷启动 9-12s | 每次 `run.py classify` | 词典/表加载 | 已知限制；trie 快照/常驻进程待做（#39） | 未修 |

## 4. 验证命令

```bash
# 全量测试（约 1-3 分钟）
python3 -m unittest discover -s tests/                 # 期望：Ran 207 tests ... OK

# 本地门禁（默认绿；--full 含已知失败诊断项）
bash scripts/check.sh                                  # 期望：SUMMARY: ok=14 fail=0
bash scripts/check.sh --full                           # 期望：ok=15 fail=2（gate/honest_gate 已知；drift 已清零）

# 冒烟（CLI 冷启动 9-12s）
python3 run.py classify "深圳市南山区华为技术有限公司"   # 期望：category=ORG, confidence≈0.978
python3 run.py v2 classify "广东省卫健委"               # 期望：category=ORG
python3 run.py info                                    # 期望：dict_ner v4.2.2（由 VERSION 派生）

# 文档门面（DOC-03 超 200 行外链）
wc -l README.md                                        # 期望：≤200（当前 188）

# 治理自检（只读；在 yiAgent 仓执行）
cd /Users/wainshine/newAI/yiAgent
python3 scripts/project_selfcheck.py --project dict_ner --json
python3 scripts/check_handover.py --projects dict_ner
python3 scripts/check_drift.py --projects dict_ner
python3 scripts/check_links.py --root /Users/wainshine/newAI/dict_ner
```

| 验证项 | 命令 | 期望结果 | 上次结果 |
|---|---|---|---|
| 全量测试 | `python3 -m unittest discover -s tests/` | 207 条 OK | 2026-12-14 通过（69.4s） |
| CLI 冒烟 | `python3 run.py classify "深圳市南山区华为技术有限公司"` | `ORG` / ≈0.978 | 2026-12-14 通过（check.sh 内） |
| 交接口径 | `python3 ../yiAgent/scripts/check_handover.py --projects dict_ner` | 不合格 0 | 2026-12-14 通过 |
| 聚合门禁 | `bash scripts/check.sh` | 退出码 0 + 末行 `SUMMARY: ok=14 fail=0` | 2026-12-14 通过 |
| 诊断门禁 | `bash scripts/check.sh --full` | `ok=15 fail=2`（已知失败，不掩盖） | 2026-12-14 实测：drift 0 / gate total diff 9008 / honest_gate FAIL |
| 产物清单 | `python3 scripts/gen_artifact_manifests.py --check` | 退出码 0 + SUMMARY 一致 | 2026-12-14 通过（51 + 5；check.sh 内） |
| 治理文档包 | `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none` | 问题 0 项 | 2026-12-14 通过（issues=0） |
| 项目自检 | `python3 ../yiAgent/scripts/project_selfcheck.py --project dict_ner --json`（可加 `--history`） | PASS（6 门禁全过） | 2026-12-14 通过 |
| 哈希 | `shasum -a 256 -c dicts/SHA256SUMS` / `models/SHA256SUMS` | 全 OK | 2026-12-14 通过（check.sh 内） |
| 文档漂移 | `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` | 漂移 0 | 2026-12-14 通过 |
| 断链 | `python3 ../yiAgent/scripts/check_links.py --root /Users/wainshine/newAI/dict_ner` | 断链 0 | 2026-12-14 通过（101 链接） |
| README 行数 | `wc -l README.md` | ≤200（DOC-03） | 2026-12-14 通过（188） |
| 已知失败 | `python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl` | 现状 FAIL（own -0.0047 val / -0.0043 test） | 已知 P1；v420 为同数据等价重训（Δ=0.0000），不作回归基线 |
| 已知失败 | `python3 v3/engine/gate.py --n 20000` | 现状 FAIL（词典代差），非引擎回归 | 已知（20K total diff 9008） |

## 5. 下一步第一个动作

**动作**：向业主提交剩余 P1 的书面批准申请——X-7 的 47 个 pkl 外置（GIT-06）与 CB-2 `honest_gate` 校准方案（含固定 seed / ≥3 seeds 均值协议）；批准后先做 X-7 的非破坏步骤（备份哈希 → `git rm --cached` 显式文件 → 补 `.gitignore`）。

**为什么是它**：review-1214 自审已把可自修的文档一致性/门面收敛项（README ≤200、artifacts §6 过期声称、check.sh 诊断文案）闭环；剩余 P1 触碰破坏性操作（外置/历史清理）或需替换生产模型（CB-2），按 GIT-06 / 发版纪律必须业主书面批准，编码会话不得自行推进。

**做完后的预期状态**：`git ls-files '*.pkl'` 条目按批准方案下降；`honest_gate` own Δ ≥ -0.002 且 ECE ≤ 0.02；回执 §4 的阻塞项逐条消项。

**如果做不下去**：先跑 `python3 ../yiAgent/scripts/project_selfcheck.py --project dict_ner --json` 与 `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` 收集失败项；外置/历史清理问题升级给主会话与业主，不得自行 `git rm --cached` 或改写历史。

---

## 交接自检（结束会话前逐项确认）

- [x] 第 1 节的时间、版本、分支、验证结果是刚才真实跑出来的。
- [x] 第 2 节 P0 为空；P1 已写清阻塞原因与责任人（业主 / GIT-06 / CB-2）。
- [x] 新坑已写入第 3.2 节；全录在 [docs/decisions.md](./docs/decisions.md)。
- [x] 第 4 节命令可直接运行，不含未定义变量；已知失败项单独标注。
- [x] 第 5 节只留一个动作，下一会话无需读历史即可执行。
- [x] audit-round / audit-baseline 已更新（review-1214 / a27abe8）。

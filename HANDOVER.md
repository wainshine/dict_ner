# dict_ner 交接文档（HANDOVER）

> 文档ID：`dict_ner-HO-001`｜状态：生效｜归属：主会话｜生效：`2026-12-01`
> 更新：`2026-12-01 00:48`｜更新者：DSH 编码会话（W1 整改）｜会话类型：编码
> session-id：`未暴露（DSH Web 会话）`｜goal：W1 非代码整改闭环（派发单 X-7 / M-P1-1 / M-P2-1～4）
> 下一步执行者：主会话（裁决外置与代码批）｜编码会话（执行批准项）
> audit-round：`r01`｜回执：`audit/r01/AUDIT-RECEIPT.md`｜audit-baseline：`b08ed67`（2026-11-05，W1 整改前 HEAD；对应 `yiAgent/reports/w1-dispatch/dict_ner.md`、`yiAgent/reports/audits/dict_ner-2026-11-29.md`）
> 关联：[README](./README.md)、[AGENTS](./AGENTS.md)、[CHANGELOG](./CHANGELOG.md)、[CONTRACTS](./CONTRACTS.md)、[docs 文档地图](./docs/README.md)

## 1. 状态快照

| 项 | 值 |
|---|---|
| 当前版本 | `v4.2.2`（代码版本唯一源：根 [`VERSION`](./VERSION) = `4.2.2`；词典版本 `v1.5.0` 走产物 manifest，见 [docs/artifacts.md](./docs/artifacts.md)） |
| Git 分支 / HEAD | `main` / 末笔提交 `git rev-parse --short HEAD`（W1 整改基线 `b08ed67`） |
| 未提交改动 | 无（W1 整改按逻辑批次提交，每批验证通过后再提交） |
| 版本域 | 产品版本（SemVer `4.2.2`）；词典/模型产物版本独立（`v1.5.0` / `v4.2.2`） |
| 最近一次验证 | `bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`；`python3 -m unittest discover -s tests/` → 207 条 OK；CLI → `ORG 0.978`（2026-12-01） |
| **known_gaps / 已知缺口** | ① `honest_gate` vs 旧模型 **FAIL**（own -0.0047 val / -0.0043 test，tol 0.002），真实回退未修复（审计报告 N-01）② `dicts` 42 个 + `models` 5 个 pkl 已入库，哈希已登记（[docs/artifacts.md](./docs/artifacts.md)），外置需业主批准（X-7 剩余）③ 代码批待业主确认：CB-1 `VERSION` 接线、CB-3 `train.py` 写 DAT-11、CB-4 空输入补 `proba` ④ v4.2.1/v4.2.2 tag 缺失（N-03） |
| W1 回执 | `audit/r01/AUDIT-RECEIPT.md`（问题ID → 状态 → commit → 验证，含阻塞项） |
| 交付态复跑 | HEAD `c06ef44`：`audit_projects` 问题 0（可达档 B）、`check_handover` 不合格 0、`check_links` 断链 0、`check.sh` ok=14 fail=0、`check_drift` 1 项（models/DAT-02，GIT-04 阻塞） |
| 后台任务 | 无 |
| 环境状态 | Python 3.14；`requirements.txt` 依赖已装；`data/` 拆分语料与 SQL 三表就位（不入 git）；无凭据/环境变量需求 |

**未提交改动明细**：无。

**最近完成的事**（最多 5 条，倒序）：

1. 新增 [CONTRACTS.md](./CONTRACTS.md) 对外契约 v1.0（入向数据表 / 四词典+模型+HTTP/CLI 出向 / 9 条不变量 / 9 类失败模式 / 真实响应样例）（M-P2-4）；验证：`check_drift.py` contracts 项清零、`check_links.py` 无断链。
2. 产物清单非破坏整改：`dicts/MANIFEST.json`（51 文件 / 401.9MB，含顶层 sha256/count/size）+ `dicts/SHA256SUMS` + `models/SHA256SUMS`（5 pkl / 56.5MB）+ 5 个模型 manifest 补 DAT-11 字段（X-7）；验证：`python3 scripts/gen_artifact_manifests.py --check` 通过、`shasum -a 256 -c` 全 OK。
3. 新增根 [`VERSION`](./VERSION)（`4.2.2`，不带 `v`）作代码版本唯一源 + `scripts/check.sh` 本地门禁（M-P2-2 / M-P2-3）；验证：`bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`。
4. HANDOVER 从 `audit/` 迁到仓根并拆分为 [HANDOVER](./HANDOVER.md) + [docs/architecture.md](./docs/architecture.md) + [docs/decisions.md](./docs/decisions.md)，补齐 [docs/README.md](./docs/README.md) 文档地图与凭据层 `.gitignore`（M-P1-1 / M-P2-1）；验证：`check_handover.py` 五段/字段通过。
5. W1 回执落盘 `audit/r01/AUDIT-RECEIPT.md` 并补交付态复跑：6 项派发问题逐条给 commit/命令/输出，P0=0、P2 全闭环、P1 剩外置部分按 GIT-06 写阻塞；`audit_projects` 由 5 项降至 **0 项**（可达档 B）。

## 2. 待办

| 优先级 | 事项 | 下一步动作（可直接执行） | 验收标准 | 阻塞/依赖 |
|---|---|---|---|---|
| P0 | 无 | — | — | — |
| P1 | X-7 剩余（哈希已登记）：42 个 `dicts/*.pkl` + 5 个 `models/*.pkl`（401.9MB + 56.5MB）外置 | 业主书面批准后：备份哈希清单 → `git rm --cached` 显式文件 → 补 `.gitignore` → 评估历史清理（GIT-06）→ 外置包 + SHA256SUMS 交付下游 | `git ls-files '*.pkl'` 输出为空；`name_novel` 改读外置包后契约回归通过 | **业主批准（GIT-06 L0）**；未批准前只登记哈希、不移动不删除（[docs/artifacts.md](./docs/artifacts.md) §5） |
| P1 | `honest_gate` 真实回退未修复（审计 N-01） | 代码批 CB-2：cross-fit 校准尺度对齐（quantile alignment / K=10）或全量模型 + 小 held-out 复核；重训后跑 `v3/honest_gate.py` | own Δ ≥ -0.002 且 ECE ≤ 0.02 | 需重训与方案评审，非 W1 范围 |
| P2 | 代码批 CB-4：空输入响应补 `proba` 字段（CONTRACTS INV-6 特例） | `v3/infer.py` 空文本分支与批量分支补同构 `proba`（4 类均等/零值），加回归断言 | 空输入与正常输入响应键集合一致 | 待业主确认代码批 |
| P2 | 代码批 CB-3：`v3/train.py` 重写 manifest 时固化 DAT-11 字段（sha256/source/generator/git_dirty） | 改 `train.py` 的 manifest 写入模板；重训后跑 `--check` | 重训产物 manifest 仍通过 `--check` | 待业主确认代码批 |
| P2 | 代码批 CB-1：`VERSION` 唯一源接线 | `core/config.py` 的 `SYSTEM_VERSION` 改为读根 `VERSION`（补 `v` 前缀规则），删硬编码副本；`tests/test_batch0.py` 增断言 | 改 `VERSION` 后 `python3 run.py info` 跟随；207 条全绿 | 待业主确认代码批 |
| P2 | 补 `v4.2.1`/`v4.2.2` tag（审计 N-03） | 业主人工打 tag（GIT-08：发版提交/tag 必须人工） | `git tag` 含两版本且与 `VERSION` 一致 | 业主执行 |
| P2 | README 305 行 > 200 行建议（DOC-03 建议值，未列派发单） | 把重建/评估细节彻底外链 `docs/`，README 只留门面 | README ≤ 200 行且九段齐全 | 无 |
| P3 | `final_train6` 合并脚本入库 / CLI 冷启动 9-12s | 补 `tools/` 合并脚本与数据快照；trie 快照或常驻进程 | 从零可复现 `final_train7`；CLI < 2s | 无 |

## 3. 决策与坑

决策摘要见 §3.1，高频坑见 §3.2；完整决策记录与 41 条踩坑全录见 [docs/decisions.md](./docs/decisions.md)。

### 3.1 最近决策

| ID | 决策 | 原因 | 记录位置 |
|---|---|---|---|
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
| 基线 `val_pred.csv` 被覆盖 | 实验重训 `--model` 指向新文件 | 旧版无条件写 | 仅基线模型默认写，实验模型需 `--val-pred`（#24/#27） | 已修 |
| serve 并发时 `best` 段结果错乱 | FastAPI 线程池并发 | `FeatureExtractor` 实例字段串扰 | 用 `extract_with_results()` 局部结果（#31） | 已修 |
| test 指标虚高 | 旧切分同文本跨集 | 行随机切分泄漏 | `StratifiedGroupKFold(group=text)`，三集重叠 0（#32） | 已修 |
| 训练吃满 CPU | sklearn HistGBDT 默认 OpenMP | 默认全核 | `OMP_NUM_THREADS=10` + `nice`（#34） | 约束 |
| 单 seed 判回归 / 挑 seed | 只跑 1-2 个 seed | 噪声 ±0.004 + winner's curse | 固定 seed42 或 ≥3 seeds 均值；禁止按 val 挑 seed（#40） | 规则 |
| cross-fit ECE 变差 | OOF 80% 模型 vs 全量模型分数尺度不一致 | 校准尺度偏移 | 暂不转正；候选 quantile alignment（#41） | 未修 |
| 门禁 `gate.py` 现状 FAIL | 与 legacy v1.2.x 词典对比 | 词典代差（v1.5.0），非引擎回归 | 只做 diff 计数逐项核对（20K diff loc 1976/org 4249/poi 2783） | 已知 |
| CLI 冷启动 9-12s | 每次 `run.py classify` | 词典/表加载 | 已知限制；trie 快照/常驻进程待做（#39） | 未修 |

## 4. 验证命令

```bash
# 全量测试（约 1-3 分钟）
python3 -m unittest discover -s tests/                 # 期望：Ran 207 tests ... OK

# 冒烟（CLI 冷启动 9-12s）
python3 run.py classify "深圳市南山区华为技术有限公司"   # 期望：category=ORG, confidence≈0.978
python3 run.py v2 classify "广东省卫健委"               # 期望：category=ORG

# 治理自检（只读；在 yiAgent 仓执行）
cd /Users/wainshine/newAI/yiAgent
python3 scripts/audit_projects.py --projects dict_ner --no-write --fail-on none
python3 scripts/check_handover.py --projects dict_ner
python3 scripts/check_drift.py --projects dict_ner
```

| 验证项 | 命令 | 期望结果 | 上次结果 |
|---|---|---|---|
| 全量测试 | `python3 -m unittest discover -s tests/` | 207 条 OK | 2026-12-01 通过（64.7s） |
| CLI 冒烟 | `python3 run.py classify "深圳市南山区华为技术有限公司"` | `ORG` / 0.978 | 2026-12-01 通过 |
| 交接口径 | `python3 ../yiAgent/scripts/check_handover.py --projects dict_ner` | 不合格 0 | 2026-12-01 通过 |
| 聚合门禁 | `bash scripts/check.sh` | 退出码 0 + 末行 `SUMMARY: ok=14 fail=0` | 2026-12-01 通过 |
| 产物清单 | `python3 scripts/gen_artifact_manifests.py --check` | 退出码 0 + SUMMARY 一致 | 2026-12-01 通过（51 + 5） |
| 治理文档包 | `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none` | 问题 0 项 | 2026-12-01 通过（基线 5 项） |
| 哈希 | `shasum -a 256 -c dicts/SHA256SUMS` / `models/SHA256SUMS` | 全 OK | 2026-12-01 通过 |
| 文档漂移 | `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` | 漂移 1（models gitignore，GIT-04 阻塞） | 2026-12-01 复核：7→1，manifest/contracts 项已清；剩 DAT-02 需外置批准 |
| 已知失败 | `python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v420.pkl` | 现状 FAIL（own -0.0043 test），非本轮回归 | 已知 P1 |
| 已知失败 | `python3 v3/engine/gate.py --n 20000` | 现状 FAIL（词典代差），非引擎回归 | 已知 |

## 5. 下一步第一个动作

**动作**：向业主提交代码批计划（CB-1 `VERSION` 接线 / CB-2 `honest_gate` 校准修复）与 X-7 外置申请（GIT-06），拿到书面批准后先做 CB-1：把 `core/config.py` 的 `SYSTEM_VERSION` 改为读根 `VERSION`，跑 `python3 -m unittest discover -s tests/` 与 `bash scripts/check.sh`。

**为什么是它**：W1 能做的非破坏项已闭环；剩余 P1（X-7 外置、honest_gate 回退）都触碰破坏性操作或模型/代码，必须业主书面同意（GIT-06 / 代码批纪律），编码会话不得自行推进。

**做完后的预期状态**：`VERSION` 成为真正的唯一源（改一处全局跟随）；`git ls-files '*.pkl'` 条目按批准方案下降；回执 §4 的阻塞项逐条消项。

**如果做不下去**：先跑 `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none` 与 `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` 收集失败项；外置/历史清理问题升级给主会话与业主，不得自行 `git rm --cached` 或改写历史。

---

## 交接自检（结束会话前逐项确认）

- [x] 第 1 节的时间、版本、分支、验证结果是刚才真实跑出来的。
- [x] 第 2 节 P0 为空；P1 已写清阻塞原因与责任人（业主/GIT-06）。
- [x] 新坑已写入第 3.2 节；全录在 [docs/decisions.md](./docs/decisions.md)。
- [x] 第 4 节命令可直接运行，不含未定义变量；已知失败项单独标注。
- [x] 第 5 节只留一个动作，下一会话无需读历史即可执行。
- [x] audit-round / audit-baseline 已更新（r01 / b08ed67）。

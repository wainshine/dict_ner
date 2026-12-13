# dict_ner 审计回执 — 2026-12-13

> 回执ID：`RCPT-DN-20261213-01`｜对应报告ID：`none`（业务仓自服务回执；本轮为 review-1213 自审，无治理仓报告，**不替代 L2**）
> 审计轮次：`review-1213`｜整改执行：DSH 主会话（同一会话自审→自修→自验，非独立审计）｜回执提交：`2026-12-13`｜复验状态：`待复验`（自审不替代 L2，治理侧按需只读抽检）
> 整改基线：`audit-baseline: 83406a5`（2026-12-13 review-1213 基线 HEAD；W1 轮次 `r01` 保留、不覆盖）｜整改提交：`01e96a3`｜当前 HEAD：回执同笔提交（`git rev-parse --short HEAD`，即本文件最后修改提交）
> 自检：`cd /Users/wainshine/newAI/yiAgent && python3 scripts/project_selfcheck.py --project dict_ner --json`（输出摘要见 §6）
> 范围与边界：只读自检 + 本仓自修；治理仓只读（未改/未提交/未 push/未改 registry）；未 push、未升版本、未改模型/词典/数据；未覆盖历史 `audit/rNN` 与已发布报告。

## 1. 整改总览

| 项 | 数量 | 说明 |
|---|---:|---|
| 报告问题总数 | 10 | 本回执 §2 即 review-1213 自审问题清单（无外部报告，问题ID 为本轮自编 A-01～A-10） |
| 已闭环 | 5 | A-01～A-05 |
| 部分完成 | 1 | A-06（W1 已完成清单/哈希/登记；外置按 GIT-06 阻塞） |
| 未整改 | 4 | A-07～A-10（生产模型 / 对外契约 / 重训验证 / tag，均需业主批准或跨轮） |
| 申请豁免 | 0 | 本轮未申请豁免；未闭环项按 §4 记录卡点与计划 |

一句话结论：自审发现的文档/版本源/工作区一致性 5 项已闭环并复跑门禁（`check.sh` → `ok=14 fail=0`，207 tests OK）；P1 `honest_gate`、X-7 外置、CB-3/CB-4、tag 缺失 1 项部分完成 + 4 项未整改，按红线不由编码会话自行处理；本回执为自审证据，不替代 L2。

## 2. 问题闭环明细

| 问题ID | 等级 | 整改动作（改了什么） | 修改文件 | commit | 复现/验证命令 | 实际结果 | 自检结论 |
|---|---|---|---|---|---|---|---|
| A-01 | P3 | 审阅在途修复批（17 文件）后按实测提交，消除 "19 个已跟踪文件未提交"；HANDOVER 与 git 状态对齐 | `v3/pipeline.py`; `v3/features.py`; `v3/brand_model.py`; `v3/engine/gate.py`; `v3/honest_gate.py`; `v3/lowfreq_mine.py`; `v3/seq_anomaly.py`; `v3/struct_badcase.py`; `tools/stats_launch_v3.py`; `tools/bake_v130_dicts.py`; `scripts/check.sh`; `scripts/gen_artifact_manifests.py`; `tests/test_v3_brand_model.py`; `tests/test_v3_pipeline.py`; `dicts/MANIFEST.json`; `HANDOVER.md` | `01e96a3` | `git status --porcelain | wc -l`; `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --skip-size --fail-on none` | 整改前 19；代码批提交后剩 7（本轮文档/回执）；交付态 0（§6）；audit_projects 唯一 dirty 项清零（issues=0） | 已闭环 |
| A-02 | P2 | `core/config.py` 的 `SYSTEM_VERSION` 改由根 `VERSION` 派生（补 `v` 前缀，缺/空文件 fail-fast），删硬编码副本；既有用例内加断言（测试数仍 207） | `core/config.py`; `tests/test_batch0.py` | `01e96a3` | `python3 -c "from core.config import SYSTEM_VERSION, VERSION; print(SYSTEM_VERSION, VERSION)"`; `python3 run.py info | head -1`; `python3 -m unittest tests.test_batch0.TestSystemVersion -v` | `v4.2.2 v1.5.0`；`dict_ner v4.2.2`；`Ran 1 test ... OK` | 已闭环 |
| A-03 | P3 | `CHANGELOG.md` `[未发布]` 增 review-1213 自审整改条目（代码/文档变更、验证、已知失败），W1 条目保留为子节 | `CHANGELOG.md` | 回执同笔提交 | `grep -n "review-1213 自审整改" CHANGELOG.md` | 第 6/10 行命中（`## [未发布] — review-1213 …` / `### review-1213 自审整改`） | 已闭环 |
| A-04 | P3 | `docs/README.md` 审计留痕路径改 `audit/review-1213/AUDIT-RECEIPT.md`、登记本轮回执与各文档更新日期；`docs/decisions.md` 补 4 条决策 + 坑 #42；`docs/requests/` 改为"按需创建" | `docs/README.md`; `docs/decisions.md` | 回执同笔提交 | `python3 ../yiAgent/scripts/check_links.py --root /Users/wainshine/newAI/dict_ner`; `grep -n "review-1213" docs/README.md` | 断链 0（63 文件/82 链接）；路径与索引命中 | 已闭环 |
| A-05 | P2 | `HANDOVER.md` 全面刷新：audit-round/baseline 改 review-1213 / 83406a5；§1 状态/已知缺口/交付态、§2 待办（CB-1 消项）、§3.1 决策、§3.2 坑 #42、§4 验证命令与结果、§5 下一步第一个动作 | `HANDOVER.md` | 回执同笔提交 | `python3 ../yiAgent/scripts/check_handover.py --projects dict_ner` | 不合格 0；回执同笔提交后 HEAD=本文件最后修改提交，无新鲜度警告（§6） | 已闭环 |
| A-06 | P2 | 未改动产物（只登记不移动）；DAT-02 需 47 个 pkl 外置 + `git rm --cached` + 历史评估，属 GIT-06 业主批准范围 | 未改动（W1 已登记 `dicts/MANIFEST.json`、`dicts/SHA256SUMS`、`models/SHA256SUMS`） | — | `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner`; `git ls-files '*.pkl' | wc -l` | 漂移 1 项：`数据目录 models/ 未被 .gitignore 覆盖（DAT-02）`；47 个已跟踪 pkl（dicts 42 / 401.9MB，models 5 / 56.5MB） | 部分完成（GIT-06 阻塞，§4） |
| A-07 | P1 | 未改动生产模型；本轮只同步回执/文档口径（基线=上一代生产模型 v42，v420 为同数据等价重训不作门禁） | 未改动模型 | — | `python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl` | `== GATE: FAIL (own macro-F1, tol=0.002) ==`；val own 0.9026 vs 0.9073（Δ -0.0047），test own 0.8979 vs 0.9022（Δ -0.0043），排除文本 2,654,231 | 未整改（CB-2 需报批，§4） |
| A-08 | P2 | 未改动响应 schema；`CONTRACTS.md` INV-6 已登记"空输入无 `proba`"例外（消费方须容忍） | 未改动（`CONTRACTS.md` 例外已存在） | — | `python3 -c "from v3.infer import V3Classifier; import json; print(json.dumps(V3Classifier().classify(''), ensure_ascii=False))"` | `{"text": "", "category": "UNKNOWN", "confidence": 1.0, "best": null, "all": null}`（无 `proba`，与正常响应键集合不一致） | 未整改（CB-4 待业主代码批，§4） |
| A-09 | P2 | 未改动 `v3/train.py`；当前 manifest 的 DAT-11 字段由 `scripts/gen_artifact_manifests.py` 补齐，重训会用旧模板覆盖 | 未改动 | — | `grep -c sha256 v3/train.py`; `grep -n 'manifest = {' -A4 v3/train.py` | `0`；`341: manifest = {` 仅含 tag/timestamp/train_path…，无 sha256/source/generator/git_dirty | 未整改（CB-3 待业主代码批 + 重训验证，§4） |
| A-10 | P3 | 未改动 tag（GIT-08：tag 必须业主人工执行） | 未改动 | — | `git tag | tail -3` | `v4.1.2` / `v4.2.0`；缺 `v4.2.1` / `v4.2.2` | 未整改（业主执行，§4） |

## 3. 逐条证据

### A-01（工作区 19 个已跟踪文件未提交 + HANDOVER 自相矛盾）

- **原问题与证据**：review-1213 基线上的 `audit_projects` 输出 `issues=1 P0=0 P1=0 P2=0 P3=1`，唯一项为 `dirty: 工作区有 19 个已跟踪文件未提交（GIT-04）`；`HANDOVER.md` 表格写"本次审计修复批…未提交"，下一行却写"未提交改动明细：无"，文档自相矛盾。
- **整改后证据**：

```text
命令：cd /Users/wainshine/newAI/dict_ner && git status --porcelain | wc -l
输出：整改前 19 个已跟踪修改、0 未跟踪；代码批提交后剩 7 个（本轮文档/回执，待回执同笔提交）
时间：2026-12-13 21:20

命令：python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --skip-size --fail-on none
输出：完成：1 个项目｜问题 1 项（P0=0 P1=0 P2=0 P3=1）→ 唯一项 dirty（提交前基线）
时间：2026-12-13 21:13

命令：git log --oneline -1
输出：01e96a3 fix: 收敛词典版本兜底与门禁判据（17 files changed, 162 insertions(+), 66 deletions(-)）
时间：2026-12-13 21:22
```

- **回归测试**：`bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`（含 207 tests + 清单校验 + CLI 冒烟）；提交钩子输出 `✅ 暂存区通过（17 个文件）`、`check_secrets: 0 项风险`、`✅ 提交信息合规`。
- **关联变更**：`CHANGELOG.md` `[未发布]` review-1213 条目；`HANDOVER.md` §1 未提交改动=无（提交后复跑见 §6）。

### A-02（`SYSTEM_VERSION` 与根 `VERSION` 双写，唯一源失守）

- **原问题与证据**：`core/config.py` 中 `VERSION = "v1.5.0"`（词典现役）与 `SYSTEM_VERSION = "v4.2.2"`（代码版本）并存，而 README/AGENTS/HANDOVER 均宣称"代码版本唯一源 = 根 `VERSION`"；改 `VERSION` 不会带动运行时版本。同类问题在 `check_drift` 的版本项未告警（值恰好一致），属文档宣称与实现缺口（VER-01）。
- **整改后证据**：

```text
命令：python3 -c "from core.config import SYSTEM_VERSION, VERSION; print(SYSTEM_VERSION, VERSION)"
输出：v4.2.2 v1.5.0
时间：2026-12-13 21:24

命令：python3 run.py info | head -1
输出：dict_ner v4.2.2
时间：2026-12-13 21:24

命令：python3 -m unittest tests.test_batch0.TestSystemVersion -v
输出：Ran 1 test in 0.175s / OK（断言 SYSTEM_VERSION == "v" + 根 VERSION，且 VERSION 不带 v）
时间：2026-12-13 21:24
```

- **回归测试**：207 条 unittest 全绿（`bash scripts/check.sh`）；`scripts/check.sh` 的 "VERSION 与 core.config.SYSTEM_VERSION 一致" 项仍通过。
- **关联变更**：`docs/decisions.md` §1 "系统版本唯一源"；`AGENTS.md` 文件地图措辞改为"导入时派生"。

### A-03（CHANGELOG 未记录在途代码修复批）

- **原问题与证据**：2026-12-11 在途批改了 `v3/pipeline.py`、`v3/features.py`、`v3/engine/gate.py`、`tools/stats_launch_v3.py`、`scripts/gen_artifact_manifests.py` 等行为，但 `CHANGELOG.md` `[未发布]` 只有 W1 文档条目（`grep -n "recognize_segments\|DICT_VERSION" CHANGELOG.md` 无命中），违反"每个可感知变化进 CHANGELOG"。
- **整改后证据**：

```text
命令：cd /Users/wainshine/newAI/dict_ner && grep -n "review-1213 自审整改" CHANGELOG.md
输出：6:## [未发布] — review-1213 自审整改 + W1 文档整改（r01）
      10:### review-1213 自审整改（2026-12-13）
时间：2026-12-13 21:28
```

- **回归测试**：文档类，`check_links.py` 断链 0。
- **关联变更**：CHANGELOG 同时记录"模型/词典/数据零改动"边界。

### A-04（docs 地图/审计路径过期 + 决策未归档）

- **原问题与证据**：`docs/README.md` §1 仍写"本轮回执 `audit/r01/AUDIT-RECEIPT.md`"、活文档索引最后更新停在 2026-12-01；`docs/decisions.md` 未记录在途批涉及的版本默认值与门禁口径决策；`docs/README.md` 目录树列出的 `docs/requests/` 实际不存在。
- **整改后证据**：

```text
命令：grep -n "review-1213" docs/README.md
输出：20:…本轮回执 audit/review-1213/AUDIT-RECEIPT.md…
      43:├── audit/  # 审计报告（只追加）+ rNN/、review-1213/ 轮次目录
      63/68:活文档索引（版本历史与本轮审计回执说明同步为 review-1213）
时间：2026-12-13 21:28

命令：python3 ../yiAgent/scripts/check_links.py --root /Users/wainshine/newAI/dict_ner
输出：扫描 63 个 Markdown 文件，检查 82 条相对链接/锚点｜✅ 未发现断链
时间：2026-12-13 21:29
```

- **回归测试**：`check_links.py` 断链 0（本回执落盘后复跑）。
- **关联变更**：`docs/decisions.md` 新增 2026-12-13 四条决策 + 坑 #42。

### A-05（HANDOVER 状态快照过期）

- **原问题与证据**：HANDOVER 停留在 2026-12-01 W1 交接：`audit-round: r01`、`audit-baseline: b08ed67`、最近验证 2026-12-01、下一步仍写"拿到业主批准后先做 CB-1"（CB-1 本轮已实做）、已知缺口把 CB-1 列为待确认。
- **整改后证据**：

```text
命令：python3 ../yiAgent/scripts/check_handover.py --projects dict_ner
输出：check_handover 1.0.0｜项目 1｜外围豁免 0｜不合格 0
      ✅ dict_ner（回执同笔提交后 HEAD=本文件最后修改提交，新鲜度项通过）
时间：2026-12-13 21:29（提交前含"未随最近提交刷新"警告，提交后复跑见 §6）
```

- **回归测试**：五段/字段/新鲜度检查通过；`goal`、`session_type`、`known_gaps` 字段齐全。
- **关联变更**：`audit-round: review-1213`、`audit-baseline: 83406a5`；§5 下一动作改为 X-7/CB-2 报批。

### A-06（DAT-02：`models/` 未 gitignore，47 个 pkl 已入库）

- **原问题与证据**：`check_drift` 报 `数据目录 models/ 未被 .gitignore 覆盖（DAT-02）`；`git ls-files '*.pkl'` = 47（dicts 42 + models 5），共 458.4MB 已入库（GIT-04 大文件政策）。
- **整改后证据**：

```text
命令：python3 ../yiAgent/scripts/check_drift.py --projects dict_ner
输出：漂移 1 项 → [gitignore] .gitignore — 数据目录 models/ 未被 .gitignore 覆盖（DAT-02）
时间：2026-12-13 21:13

命令：git ls-files '*.pkl' | wc -l
输出：47（dicts 42 / 401.9MB；models 5 / 56.5MB；哈希清单见 dicts/SHA256SUMS、models/SHA256SUMS）
时间：2026-12-13 21:28
```

- **未闭环原因**：外置需 `git rm --cached` + `.gitignore` + 历史清理评估，属 GIT-06 业主书面批准范围；本轮按 W1 决策"只登记不移动不删除"。
- **回归测试**：未执行（不触碰产物）；哈希校验 `--check` 通过（A-01 门禁内）。

### A-07（P1：`honest_gate` vs 上一代生产模型 FAIL）

- **原问题与证据**：现役 `clf_v3.pkl`（seed42）对比 `clf_v3_baseline_v42.pkl`，诚实子集 own macro-F1 val -0.0047 / test -0.0043（tol 0.002），真实回退 ~0.35~0.4pt（原审计 N-01）。
- **整改后证据**：

```text
命令：python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl
输出：== GATE: FAIL (own macro-F1, tol=0.002) ==
      val  own 0.9026 vs 0.9073（Δ -0.0047）
      test own 0.8979 vs 0.9022（Δ -0.0043）
      excluded_texts=2,654,231（排除双方 train 文本 + manifest md5 校验）
时间：2026-12-13 21:20（check.sh --full 内复跑，结果落 output/honest_gate.json）
```

- **未闭环原因**：修复路径 CB-2（cross-fit 校准尺度对齐 / 全量模型 + held-out 复核）需重训并替换生产模型，属业主批准的模型批次；本轮不动生产模型。
- **回归测试**：`check.sh --full` 如实保留 FAIL 诊断项，不混入默认绿门禁。

### A-08（CB-4：空输入响应缺 `proba`，与正常响应 schema 不一致）

- **原问题与证据**：`v3/infer.py` 空文本分支返回 `{text,category,confidence,best,all}`，正常分支多 `proba`；CONTRACTS INV-6 已登记该例外并要求消费方容忍。
- **整改后证据**：

```text
命令：python3 -c "from v3.infer import V3Classifier; import json; print(json.dumps(V3Classifier().classify(''), ensure_ascii=False))"
输出：{"text": "", "category": "UNKNOWN", "confidence": 1.0, "best": null, "all": null}
时间：2026-12-13 21:26
```

- **未闭环原因**：补 `proba` 属对外契约 schema 变更（4 类均等/零值），需业主确认代码批并同步 CONTRACTS + 下游容忍度；本轮不改契约。
- **回归测试**：CONTRACTS INV-6 与实测一致（文档未漂移）。

### A-09（CB-3：`train.py` 重写 manifest 会丢 DAT-11 字段）

- **原问题与证据**：`models/manifest_v3.json` 的 `schema_version/source/generator/sha256/size_bytes/...` 由 `scripts/gen_artifact_manifests.py` 补齐；`v3/train.py` 自己的 manifest 模板不含这些字段，未来重训会覆盖丢失。
- **整改后证据**：

```text
命令：grep -c sha256 v3/train.py
输出：0
命令：grep -n 'manifest = {' -A4 v3/train.py
输出：341:    manifest = { "tag": args.tag, "timestamp": …, "train_path": …
时间：2026-12-13 21:26
```

- **未闭环原因**：需改 `train.py` manifest 写入模板，并以一次真实重训验证 `--check` 仍通过；属业主代码批 + 重训范畴。
- **回归测试**：当前产物 `gen_artifact_manifests.py --check` 通过（51 + 5），缺陷只在"重训后"触发。

### A-10（v4.2.1/v4.2.2 tag 缺失）

- **原问题与证据**：`git tag` 最高为 `v4.2.0`，`v4.2.1`/`v4.2.2` 已发版（CHANGELOG/README 宣称）但无 tag（原审计 N-03）。
- **整改后证据**：

```text
命令：git tag | tail -3
输出：v4.1.2 / v4.2.0（无 v4.2.1、v4.2.2）
时间：2026-12-13 21:26
```

- **未闭环原因**：GIT-08 规定 tag 必须业主人工执行，编码会话不代打。
- **回归测试**：不适用（未改动仓库引用）。

## 4. 未闭环与豁免

| 问题ID | 状态 | 卡点 | 计划完成 | 申请豁免？ |
|---|---|---|---|---|
| A-06 | 部分完成 | 47 个 pkl（458.4MB）外置 + `git rm --cached` + 历史清理评估需 GIT-06 业主书面批准；未批准前只登记不移动 | 业主批准后（[docs/artifacts.md](../../docs/artifacts.md) §5 流程） | 否 |
| A-07 | 未整改 | CB-2 校准/重训方案与生产模型替换需业主批准；本轮不改模型 | 下一模型批次（需先评审 quantile alignment / K=10 / held-out 复核） | 否（按 P1 挂账，不以"下轮再说"结案） |
| A-08 | 未整改 | 补 `proba` 属对外契约 schema 变更，需业主确认代码批 + 下游容忍度 | 业主批准后的代码批 | 否 |
| A-09 | 未整改 | 需改 `v3/train.py` 并用真实重训验证 DAT-11 字段不丢 | 业主批准后的代码批（含一次重训） | 否 |
| A-10 | 未整改 | GIT-08：发版 tag 必须业主人工执行 | 业主执行 | 否 |

> 豁免：本轮未申请；L0 不可豁免。A-06/A-07 属 P1/P2 存量项，已给卡点与责任人，不冒充"已修复"。

## 5. 残留风险与说明

- **未提交改动**：无。回执与 HANDOVER/文档同笔提交；代码批 `01e96a3` 已先行提交。交付态复跑见 §6。
- **环境差异**：验证环境为本机 macOS / Python 3.14；本轮未跑训练/词典重建（重任务不在自审范围，避免满核与污染产物）；`output/honest_gate.json`、`output/*` 为 gitignored 本机证据，不入库。
- **范围外发现（不顺手修）**：治理仓 `reports/CURRENT.md` 仍把 dict_ner `models/` DAT-02 列为 2027-01-12 前闭环的项目侧事项；本轮未改治理仓、未改 registry（health 仍为 warn，原因即 A-06）。`README.md` 316 行 > 200 行建议（DOC-03），已列 HANDOVER §2 P2，不在本轮改。
- **隐私/凭据**：`check_secrets.py` 0 项风险；未接触凭据/P0/个人隐私；未新增数据文件。
- **Git 纪律**：未 push、未建/切分支、未 tag、未升版本、未改写历史；提交作者 `yiAgent`，body 含 `AI-Harness: DSH` / `AI-Model: deepseek-flash`（GIT-14）。
- **自审局限**：同一会话完成自审→自修→自验，独立性不足；结论不替代 L2，L2 复验以治理仓只读抽检为准。

## 6. 验收记录（以 `reports/CURRENT.md` 与审计台账为准；ACCEPTANCE 仅历史）

| 复验项 | 做法 | 结果 |
|---|---|---|
| 抽查 A-01 修改 | `git status --porcelain`（回执同笔提交后）；`git log --oneline -2` | 工作区为空；`01e96a3` 代码批 + 回执/文档提交 → 通过 |
| 抽查 A-02 | `python3 run.py info | head -1`；`python3 -m unittest tests.test_batch0.TestSystemVersion` | `dict_ner v4.2.2`；`OK` → 通过 |
| 复现证据有效性 | 按 §3 命令逐条独立重跑（不依赖临时环境变量；均在仓根执行） | 输出与回执一致；退出码 0（已知失败项如实非 0） → 通过 |
| 是否引入新问题 | `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --skip-size --fail-on none`；`python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` | audit_projects `issues=0`（P0/P1/P2/P3 全 0）；check_drift 仅剩既有 DAT-02 → 无新增 |
| 全量门禁 | `bash scripts/check.sh` | `SUMMARY: ok=14 fail=0`；`Ran 207 tests` OK；CLI `ORG` → 通过 |
| 诊断门禁（不掩盖） | `bash scripts/check.sh --full` | `ok=14 fail=3`：drift DAT-02（A-06）/ gate 词典代差（已知）/ honest_gate FAIL（A-07）→ 如实 |
| 治理自检 | `cd /Users/wainshine/newAI/yiAgent && python3 scripts/project_selfcheck.py --project dict_ner --json` | `result: FAIL`；唯一失败门禁为 `check_drift`（DAT-02 既有阻塞）；`audit_projects` issues=0、`check_handover` 不合格 0、`check_secrets` 0 项、`check_test_gate` ✅ → 与 §4 一致 |

- **交付态复跑**（自审交付 HEAD `44d5c1a`；其后仅本回执/HANDOVER 文档打磨，零代码改动）：
  - `git status --porcelain` → 空；`bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`（`Ran 207 tests ... OK`、CLI `ORG`）
  - `project_selfcheck.py --project dict_ner --json` → `result: FAIL`，唯一失败门禁 `check_drift`（DAT-02 既有阻塞）；`audit_projects` issues=0、`check_handover` 不合格 0、`check_secrets` 0 项风险、`check_test_gate` ✅
  - `check_links` 断链 0（63 文件/82 链接）；`check_drift` 1 项（A-06）；HEAD 即本回执最后修改提交（`git log -1 --format=%h -- audit/review-1213/AUDIT-RECEIPT.md`）
- 复验人：DSH 主会话（自审，非独立）｜复验日期：`2026-12-13`｜结论：自审侧 5 项已闭环、1 项部分完成、4 项未整改；不替代 L2。
- 签字：不需要人工 md 签字；验收结论以 `reports/CURRENT.md` 当前记录与审计台账（`reports/audits/INDEX.md`）为准（AUD-27）；治理仓 ACCEPTANCE 台账仅历史，不再作为现行依据。

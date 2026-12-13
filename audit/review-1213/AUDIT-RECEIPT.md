# dict_ner 审计回执 — 2026-12-13（2026-12-14 未闭项二次处理）

> 回执ID：`RCPT-DN-20261213-01`｜对应报告ID：`none`（业务仓自服务回执；review-1213 自审，无治理仓报告，**不替代 L2**）
> 审计轮次：`review-1213`｜整改执行：DSH 主会话（同一会话自审→自修→自验；2026-12-14 二次处理未闭项）｜回执提交：`2026-12-13`（初版）/ `2026-12-14`（二次处理）｜复验状态：`待复验`（自审不替代 L2）
> 整改基线：`audit-baseline: 138341d`（2026-12-14 二次处理基线；初版基线 `83406a5`，W1 轮次 `r01` 保留不覆盖）｜初版整改提交：`01e96a3`（代码）/ `44d5c1a`（文档+回执）｜当前 HEAD：回执同笔提交（`git rev-parse --short HEAD`，即本文件最后修改提交）
> 自检：`cd /Users/wainshine/newAI/yiAgent && python3 scripts/project_selfcheck.py --project dict_ner --json`（可加 `--history`；输出摘要见 §6）
> 范围与边界：只读自检 + 本仓自修；治理仓与 `registry` 只读（未改/未提交/未 push）；未 pull/push/tag/合 main/改历史/升版本；未改模型/词典/数据；历史 `audit/rNN` 与已发布报告不覆盖。二次处理按指令分类：凭据/隐私、历史 tag、普通文档/配置/漂移、evidence 目录、check_secrets 误报。

## 1. 整改总览

| 项 | 数量 | 说明 |
|---|---:|---|
| 报告问题总数 | 11 | A-01～A-05（首轮）、A-06（二次处理闭环）、A-07～A-11（未闭环）；问题ID 为本轮自编，无外部报告 |
| 已闭环 | 6 | A-01～A-06 |
| 部分完成 | 0 | — |
| 未整改 | 5 | A-07～A-11（模型批次 / 对外契约 / 重训验证 / tag / pkl 外置） |
| 申请豁免 | 0 | 本轮未申请豁免；未闭环项按 §4 记录卡点与责任人 |
| 未闭环分级 | — | **P0=0 / P1=2（A-07、A-11）/ P2=2（A-08、A-09）/ P3=1（A-10）** |

一句话结论：二次处理把"普通配置/漂移"类 A-06 自行修复——`.gitignore` 补 `models/*.pkl` 后 `check_drift` 1→0、`project_selfcheck` FAIL→**PASS**；`check_secrets` 工作区与 `--history` 均 0 项风险，未发现真实凭据/隐私 P0/P1；历史 tag 未移动/删除，只列决策请求；剩余 P1/P2/P3 共 5 项均需业主批准或跨轮，按 §4/§4.1 挂账，不冒充"已修复"。

## 2. 问题闭环明细

| 问题ID | 等级 | 整改动作（改了什么） | 修改文件 | commit | 复现/验证命令 | 实际结果 | 自检结论 |
|---|---|---|---|---|---|---|---|
| A-01 | P3 | 审阅在途修复批（17 文件）后按实测提交，消除 "19 个已跟踪文件未提交"；HANDOVER 与 git 状态对齐 | `v3/pipeline.py`; `v3/features.py`; `v3/brand_model.py`; `v3/engine/gate.py`; `v3/honest_gate.py`; `v3/lowfreq_mine.py`; `v3/seq_anomaly.py`; `v3/struct_badcase.py`; `tools/stats_launch_v3.py`; `tools/bake_v130_dicts.py`; `scripts/check.sh`; `scripts/gen_artifact_manifests.py`; `tests/test_v3_brand_model.py`; `tests/test_v3_pipeline.py`; `dicts/MANIFEST.json`; `HANDOVER.md` | `01e96a3` | `git status --porcelain | wc -l`; `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --skip-size --fail-on none` | 整改前 19；交付态 0；audit_projects `issues=0` | 已闭环 |
| A-02 | P2 | `core/config.py` 的 `SYSTEM_VERSION` 改由根 `VERSION` 派生（补 `v` 前缀，缺/空文件 fail-fast），删硬编码副本；既有用例内加断言（测试数仍 207） | `core/config.py`; `tests/test_batch0.py` | `01e96a3` | `python3 -c "from core.config import SYSTEM_VERSION, VERSION; print(SYSTEM_VERSION, VERSION)"`; `python3 run.py info | head -1` | `v4.2.2 v1.5.0`；`dict_ner v4.2.2` | 已闭环 |
| A-03 | P3 | `CHANGELOG.md` `[未发布]` 增 review-1213 自审整改条目（含二次处理 DAT-02 清零） | `CHANGELOG.md` | `44d5c1a`；二次处理同笔 | `grep -n "review-1213 自审整改\|DAT-02 漂移清零" CHANGELOG.md` | 条目命中（含 2026-12-14 新增） | 已闭环 |
| A-04 | P3 | `docs/README.md` 审计路径改 `audit/review-1213/AUDIT-RECEIPT.md`、登记回执/更新日期；`docs/decisions.md` 补 4 条决策 + 坑 #42；`docs/requests/` 改"按需创建" | `docs/README.md`; `docs/decisions.md` | `44d5c1a` | `python3 ../yiAgent/scripts/check_links.py --root /Users/wainshine/newAI/dict_ner` | 断链 0（63 文件/84 链接） | 已闭环 |
| A-05 | P2 | `HANDOVER.md` 全面刷新（audit-round/baseline、验证结果、待办、决策、坑 #42、§5 下一步）；2026-12-14 再更新未闭项二次处理结果 | `HANDOVER.md` | `44d5c1a`；二次处理同笔 | `python3 ../yiAgent/scripts/check_handover.py --projects dict_ner` | 不合格 0；无新鲜度警告（HEAD=本文件最后修改提交） | 已闭环 |
| A-06 | P2 | DAT-02 漂移自行修复：`.gitignore` 补 `models/*.pkl`（非破坏，不改已跟踪 5 pkl；新模型 pkl 需显式 `git add -f` 并登记 DAT-11）；`docs/artifacts.md` 外置步骤同步 | `.gitignore`; `docs/artifacts.md` | 本轮提交（`git log -1 --format=%h -- .gitignore`） | `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner`; `python3 ../yiAgent/scripts/project_selfcheck.py --project dict_ner --json` | 漂移 **0**（修复前 1 项 DAT-02）；selfcheck **PASS** | 已闭环 |
| A-07 | P1 | 未改动生产模型；仅同步回执/文档口径（基线=上一代生产模型 v42；v420 为同数据等价重训，不作门禁） | 未改动模型 | — | `python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl` | `== GATE: FAIL (own macro-F1, tol=0.002) ==`；val own 0.9026 vs 0.9073（Δ -0.0047），test own 0.8979 vs 0.9022（Δ -0.0043） | 未整改（需业主决策 CB-2，§4.1） |
| A-08 | P2 | 未改动响应 schema；`CONTRACTS.md` INV-6 已登记"空输入无 `proba`"例外 | 未改动（INV-6 例外已存在） | — | `python3 -c "from v3.infer import V3Classifier; import json; print(json.dumps(V3Classifier().classify(''), ensure_ascii=False))"` | `{"text": "", "category": "UNKNOWN", "confidence": 1.0, "best": null, "all": null}`（无 `proba`） | 未整改（需业主决策 CB-4，§4.1） |
| A-09 | P2 | 未改动 `v3/train.py`；当前 manifest 的 DAT-11 字段由 `scripts/gen_artifact_manifests.py` 补齐，重训会用旧模板覆盖 | 未改动 | — | `grep -c sha256 v3/train.py` | `0`（重训后 DAT-11 会丢，需代码批 + 重训验证） | 未整改（需业主决策 CB-3，§4.1） |
| A-10 | P3 | **不动 tag**（9 个历史 tag 均为 lightweight，未移动/删除）；列决策请求：`v4.2.1`→候选 `230b74d`、`v4.2.2`→候选 `b08ed67`，体例由业主定 | 未改动 | — | `git tag | tail -2`; `git for-each-ref --format='%(refname:short) %(objecttype)' refs/tags | sort -V`; `git log --oneline -- models/clf_v3.pkl | head -3` | tag 最高 `v4.2.0`（9 个，全 `commit` 轻量）；候选提交如上 | 未整改（GIT-08 业主人工，§4.1） |
| A-11 | P1 | 新增未闭项：X-7 存量 pkl 外置/历史清理未动（只登记；`.gitignore` 只覆盖未来新产物） | 未改动（哈希清单已登记） | — | `git ls-files '*.pkl' | wc -l`; `git ls-files -z '*.pkl' | xargs -0 stat -f%z | awk '{s+=$1} END {printf "%.1f MB\n", s/1048576}'` | 47 个已跟踪 pkl（dicts 42 + models 5）= **458.4 MB**；外置需 GIT-06 书面批准 | 未整改（§4.1 决策请求） |

## 3. 逐条证据

### A-01（工作区 19 个已跟踪文件未提交）

- **原问题与证据**：`audit_projects` 输出 `issues=1 P0=0 P1=0 P2=0 P3=1`，唯一项为 `dirty: 工作区有 19 个已跟踪文件未提交（GIT-04）`；HANDOVER 表格写"本次审计修复批…未提交"，下一行却写"未提交改动明细：无"。
- **整改后证据**：

```text
命令：git log --oneline -1（代码批）
输出：01e96a3 fix: 收敛词典版本兜底与门禁判据（17 files changed, 162 insertions(+), 66 deletions(-)）
时间：2026-12-13 21:22

命令：python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --skip-size --fail-on none
输出：完成：1 个项目｜问题 0 项（P0=0 P1=0 P2=0 P3=0）
时间：2026-12-14 03:15（提交后复跑）
```

- **回归测试**：`bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`；提交钩子 `✅ 暂存区通过` / `check_secrets: 0 项风险` / `✅ 提交信息合规`。

### A-02（`SYSTEM_VERSION` 与根 `VERSION` 双写）

- **整改后证据**：

```text
命令：python3 -c "from core.config import SYSTEM_VERSION, VERSION; print(SYSTEM_VERSION, VERSION)"
输出：v4.2.2 v1.5.0
命令：python3 run.py info | head -1
输出：dict_ner v4.2.2
命令：python3 -m unittest tests.test_batch0.TestSystemVersion -v
输出：Ran 1 test in 0.175s / OK（断言 SYSTEM_VERSION == "v" + 根 VERSION）
时间：2026-12-13 21:24
```

### A-03（CHANGELOG 未记录在途代码修复批）

```text
命令：grep -n "review-1213 自审整改\|DAT-02 漂移清零" CHANGELOG.md
输出：6:## [未发布] — review-1213 自审整改 + W1 文档整改（r01）
      10:### review-1213 自审整改（2026-12-13）
      …新增 DAT-02 漂移清零条目（2026-12-14 补）
时间：2026-12-14 03:16
```

### A-04（docs 地图/审计路径过期 + 决策未归档）

```text
命令：python3 ../yiAgent/scripts/check_links.py --root /Users/wainshine/newAI/dict_ner
输出：扫描 63 个 Markdown 文件，检查 82 条相对链接/锚点（模板未纳入）｜✅ 未发现断链
时间：2026-12-14 03:15
```

### A-05（HANDOVER 状态刷新）

```text
命令：python3 ../yiAgent/scripts/check_handover.py --projects dict_ner
输出：check_handover 1.0.0｜项目 1｜外围豁免 0｜不合格 0 / ✅ dict_ner
时间：2026-12-14 03:15（HEAD=本回执最后修改提交时复跑，无新鲜度警告）
```

### A-06（DAT-02：`models/` 未 gitignore）

- **原问题与证据**：`check_drift` 报 `数据目录 models/ 未被 .gitignore 覆盖（DAT-02）`；`git ls-files '*.pkl'` = 47（dicts 42 + models 5），共 458.4MB 已入库（GIT-04）。
- **二次处理（非破坏）**：`.gitignore` 增 `models/*.pkl`（位于实验模型规则之后），不影响已跟踪文件；`git check-ignore -v --no-index models/new_clf.pkl` 命中新规则；`docs/artifacts.md` §5 步 4 状态更新（忽略规则已完成、`git rm --cached` 待批准）。
- **整改后证据**：

```text
命令：python3 ../yiAgent/scripts/check_drift.py --projects dict_ner
输出：check_drift 1.1.0｜根目录 /Users/wainshine/newAI｜项目 1 个｜漂移 0 项
      ✅ 未发现文档漂移（exit 0）
时间：2026-12-14 03:16

命令：git check-ignore -v --no-index models/new_clf.pkl
输出：.gitignore:19:models/*.pkl	models/new_clf.pkl
时间：2026-12-14 03:16

命令：python3 ../yiAgent/scripts/project_selfcheck.py --project dict_ner --json
输出：result PASS（6 门禁全过；见 §6）
时间：2026-12-14 03:17
```

- **残留**：已跟踪 47 pkl 不会因忽略规则消失，外置/历史清理另立 A-11，待 GIT-06；哈希清单未变（`gen_artifact_manifests.py --check` 通过）。
- **回归测试**：`bash scripts/check.sh` → `ok=14 fail=0`；`check.sh --full` 的 drift 项转 ✅（gate 词典代差 / honest_gate FAIL 仍在，见 A-07）。

### A-07（P1：`honest_gate` vs 上一代生产模型 FAIL）

```text
命令：python3 v3/honest_gate.py --candidate models/clf_v3.pkl --baseline models/clf_v3_baseline_v42.pkl
输出：== GATE: FAIL (own macro-F1, tol=0.002) ==
      val  own 0.9026 vs 0.9073（Δ -0.0047）
      test own 0.8979 vs 0.9022（Δ -0.0043）
      excluded_texts=2,654,231（排除双方 train 文本 + manifest md5 校验）
时间：2026-12-13 21:20（check.sh --full 内复跑）
```

- **未闭环原因**：修复路径 CB-2（cross-fit 校准尺度对齐 / K=10 / 全量模型 + 小 held-out 复核）需重训并替换生产模型，属业主批准的模型批次；本轮不动生产模型。决策请求见 §4.1。

### A-08（CB-4：空输入响应缺 `proba`）

```text
命令：python3 -c "from v3.infer import V3Classifier; import json; print(json.dumps(V3Classifier().classify(''), ensure_ascii=False))"
输出：{"text": "", "category": "UNKNOWN", "confidence": 1.0, "best": null, "all": null}
时间：2026-12-13 21:26
```

- **未闭环原因**：补 `proba` 属对外契约 schema 变更（4 类均等/零值），需业主确认并同步 CONTRACTS + 下游容忍度；决策请求见 §4.1。

### A-09（CB-3：`train.py` 重写 manifest 丢 DAT-11）

```text
命令：grep -c sha256 v3/train.py
输出：0
命令：grep -n 'manifest = {' -A4 v3/train.py
输出：341:    manifest = { "tag": args.tag, "timestamp": …, "train_path": …
时间：2026-12-13 21:26
```

- **未闭环原因**：需改 `v3/train.py` manifest 写入模板，并以一次真实重训验证 `--check` 仍通过；属业主代码批 + 重训范畴；决策请求见 §4.1。

### A-10（v4.2.1/v4.2.2 tag 缺失；历史 tag 不移动/删除）

```text
命令：git tag | wc -l ; git for-each-ref --format='%(refname:short) %(objecttype)' refs/tags | sort -V
输出：9 个 tag，全部 objecttype=commit（lightweight）：v3.9.1 … v4.2.0；无 v4.2.1 / v4.2.2
时间：2026-12-14 03:16

命令：git log --format='%h %ad %s' --date=short -- models/clf_v3.pkl | head -3
输出：b08ed67 2026-11-05 更新（v4.2.2 生产模型落盘、CHANGELOG v4.2.2）
      230b74d 2026-11-02 v4.2.1: 诚实子集复核修正 + seed 方差控制 + honest gate / cross-fit
      bb3857e 2026-10-26 更新
时间：2026-12-14 03:17
```

- **未闭环原因**：GIT-08 规定 tag 必须业主人工执行；本轮未创建、未移动、未删除任何 tag。决策请求见 §4.1（候选提交与体例）。

### A-11（X-7：47 个已跟踪 pkl 外置 / 历史清理）

```text
命令：git ls-files '*.pkl' | wc -l
输出：47（dicts 42：401.9MB；models 5：56.5MB）
命令：git ls-files -z '*.pkl' | xargs -0 stat -f%z | awk '{s+=$1} END {printf "%.1f MB\n", s/1048576}'
输出：458.4 MB
时间：2026-12-14 03:16
```

- **未闭环原因**：外置需 `git rm --cached` + 历史清理评估（L0 破坏性），按 GIT-06 需业主书面批准；未批准前只登记不移动不删除。决策请求见 §4.1。

### 二次处理核对（非问题项，按指令分类）

| 类别 | 做法 | 结果 |
|---|---|---|
| 真实凭据/隐私/历史 P0/P1 | `check_secrets.py --path /Users/wainshine/newAI/dict_ner --fail-on high --quiet`；`project_selfcheck --history`（工作区 + git 历史）；`git ls-files` 检索 `.env/secret/credential/token/.key/.pem` | 工作区 0 项风险、历史 0 项风险；已跟踪敏感文件 0 个；**无需删除/轮换/清理历史**，无待业主项 |
| 历史 tag（lightweight） | 只读 `git tag` / `for-each-ref`；未移动/删除/新建 | 9 个 lightweight tag 原样保留；缺失 v4.2.1/v4.2.2 只列决策请求（§4.1） |
| 普通文档/配置/漂移 | `.gitignore` 补 `models/*.pkl`；`docs/artifacts.md` 外置步骤同步；HANDOVER/AGENTS/CHANGELOG 更新 | DAT-02 漂移 1→0；`project_selfcheck` FAIL→PASS |
| evidence/ 历史目录 | `find audit -type d -name evidence`；统计 `audit/*/` 文件数 | 无 `evidence/` 目录；`audit/temp/` 5 个历史分析文件（非 evidence、未超 5），按 D-031 保留不删、不新增 |
| check_secrets 误报 | 先看工作区/历史命中再决定是否 `--exclude` | 无命中，未使用 `--exclude`（不需要排除理由） |
| 本仓 Git 规则文本 | 检索 AGENTS/README/HANDOVER/CONTRACTS/docs 的"禁止 commit/必须 pull/禁止任何 git 写"表述 | 无冲突表述，无需改写；已在 `AGENTS.md` 补 D-032/D-033 Git 边界一行 |

## 4. 未闭环与豁免

| 问题ID | 等级 | 状态 | 卡点 | 责任人/计划 | 申请豁免？ |
|---|---|---|---|---|---|
| A-07 | P1 | 未整改 | CB-2 校准/重训方案与生产模型替换需业主批准；本轮不改模型 | 业主批准模型批次后重训并跑 `honest_gate` | 否（按 P1 挂账，不以"下轮再说"结案） |
| A-08 | P2 | 未整改 | 补 `proba` 属对外契约 schema 变更，需业主确认 + 下游容忍度 | 业主批准代码批后改 `v3/infer.py` + CONTRACTS + 断言 | 否 |
| A-09 | P2 | 未整改 | 需改 `v3/train.py` 并用真实重训验证 DAT-11 字段不丢 | 业主批准代码批后实施（含一次重训） | 否 |
| A-10 | P3 | 未整改 | GIT-08：tag 必须业主人工；候选提交与体例待定 | 业主执行（候选见 §4.1） | 否 |
| A-11 | P1 | 未整改 | 47 pkl（458.4MB）外置 + `git rm --cached` + 历史清理评估需 GIT-06 业主书面批准 | 业主批准后按 [docs/artifacts.md](../../docs/artifacts.md) §5 执行 | 否 |

> 豁免：本轮未申请；L0 不可豁免。A-07/A-11 属 P1 存量项，已给卡点与责任人，不冒充"已修复"。

### 4.1 决策请求（待业主书面批准，本会话不代执行）

| # | 决策项 | 背景/证据 | 选项 | 本仓建议 | 关联 |
|---|---|---|---|---|---|
| 1 | X-7 47 个 pkl 外置/历史清理 | 458.4MB 已入库（dicts 42 + models 5）；`.gitignore` 已覆盖未来新产物；`.git` 体积与下游 `name_novel` 取数方式为影响面 | A) 批准 GIT-04/GIT-06 全流程（备份哈希 → `git rm --cached` 显式文件 → 历史清理评估 → 外置包 + SHA256SUMS 交付下游并回归）；B) 维持现状、只忽略新产物 | A（体积与合规），但需先定外置包位置与下游切换窗口 | A-11 |
| 2 | v4.2.1/v4.2.2 tag 回填 | 9 个历史 tag 均 lightweight；两版本已发布但无 tag | A) 按既有体例补 lightweight（`v4.2.1`→`230b74d`、`v4.2.2`→`b08ed67`）；B) 补 annotated；C) 不回填、只留 CHANGELOG | A（与历史体例一致） | A-10 |
| 3 | CB-2 模型批次（honest_gate P1） | 诚实子集 own Δ -0.0047 val / -0.0043 test（tol 0.002），真实回退 ~0.35~0.4pt | A) 批准实验（cross-fit quantile alignment / K=10 / 全量模型+小 held-out；先实验、过门禁才替换生产）；B) 接受回退挂账 | A（P1 质量缺口） | A-07 |
| 4 | CB-4 空输入 `proba` | CONTRACTS INV-6 例外：空输入无 `proba`，与正常响应 schema 不一致 | A) 批准补 `proba`（4 类均等 0.25）并升 CONTRACTS；B) 维持例外 | A（schema 一致），需下游确认容忍度 | A-08 |
| 5 | CB-3 `train.py` 写 DAT-11 | 重训会覆盖 `manifest_v3.json` 的 DAT-11 字段（当前由 gen 脚本补） | A) 批准改 train.py manifest 模板 + 一次重训验证；B) 维持"重训后补跑 gen 脚本" | A（门禁自动化） | A-09 |

## 5. 残留风险与说明

- **未提交改动**：无。二次处理（`.gitignore`/文档/回执）与本回执同笔提交；初版代码批 `01e96a3`、文档/回执 `44d5c1a` 已提交。交付态复跑见 §6。
- **环境差异**：验证环境为本机 macOS / Python 3.14；本轮未跑训练/词典重建（重任务不在范围，避免满核与污染产物）；`output/*` 为 gitignored 本机证据，不入库。
- **范围外发现（不顺手修）**：治理仓 `reports/CURRENT.md` 仍把 dict_ner `models/` DAT-02 列为项目侧事项——本仓已清零，治理侧刷新由业主/治理会话决定（本轮不改治理仓/registry）；`README.md` 316 行 > 200 行建议（DOC-03）仍在 HANDOVER §2 P2。
- **隐私/凭据**：`check_secrets` 工作区 0 项、`--history` 0 项；无 `.env/key/token` 入库；未接触个人隐私/对象库；无删除、轮换、历史清理动作。
- **evidence/ 目录**：无 `evidence/` 目录（D-031 检查通过）；`audit/temp/` 5 个历史文件保留不删，是否清理由业主决定；本轮未新增逐项证据文件，证据内嵌本回执 §3。
- **Git 纪律（D-032/D-033）**：本仓 AGENTS/README 无"禁止任何 git 写操作/不 commit/必须 pull"表述，无需改写；已在 `AGENTS.md` 补一行 Git 边界。本轮仅本地 `add`/`commit`（作者 `yiAgent` + `AI-Harness: DSH` / `AI-Model: deepseek-flash`），未 pull/push/tag/合 main/改历史；不依赖 GitHub CLI/Desktop。
- **自审局限**：同一会话完成自审→自修→自验，独立性不足；结论不替代 L2，L2 复验以治理仓只读抽检为准。

## 6. 验收记录（以 `reports/CURRENT.md` 与审计台账为准；ACCEPTANCE 仅历史）

| 复验项 | 做法 | 结果 |
|---|---|---|
| 抽查 A-01 修改 | `git status --porcelain`；`git log --oneline -4` | 工作区为空；`01e96a3` 代码批 + `44d5c1a` 文档/回执 + 本轮提交 → 通过 |
| 抽查 A-02 | `python3 run.py info | head -1`；`python3 -m unittest tests.test_batch0.TestSystemVersion` | `dict_ner v4.2.2`；`OK` → 通过 |
| 抽查 A-06 修复 | `check_drift.py --projects dict_ner`；`project_selfcheck.py --project dict_ner --json` | 漂移 0；`result: PASS` → 通过 |
| 复现证据有效性 | 按 §3 命令逐条独立重跑（仓根执行，不依赖临时环境变量） | 输出与回执一致；已知失败项如实非 0 → 通过 |
| 是否引入新问题 | `audit_projects.py --projects dict_ner --no-write`；`check_secrets --history` | `issues=0`；历史 0 项风险 → 无新增 |
| 全量门禁 | `bash scripts/check.sh` | `SUMMARY: ok=14 fail=0`；`Ran 207 tests` OK；CLI `ORG` → 通过 |
| 诊断门禁（不掩盖） | `bash scripts/check.sh --full` | `ok=14 fail=3` 降为 `ok=15 fail=2`：drift 项转 ✅，剩 gate 词典代差（已知）/ honest_gate FAIL（A-07） |
| 项目自检（含证据目录/历史密钥） | `cd /Users/wainshine/newAI/yiAgent && python3 scripts/project_selfcheck.py --project dict_ner --json --history` | `result: PASS`；audit_projects issues=0、audit_evidence_dir 无 evidence/、check_handover 0、check_drift 0、check_secrets 0（含历史）、check_test_gate ✅ |

- **交付态复跑**（二次处理提交后）：
  - `git status --porcelain` → 空；`git rev-parse --short HEAD` = 本回执最后修改提交（`git log -1 --format=%h -- audit/review-1213/AUDIT-RECEIPT.md`）
  - `bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`（`Ran 207 tests ... OK`、CLI `ORG`）
  - `project_selfcheck.py --project dict_ner --json --history` → `result: PASS`（6 门禁全过）
  - `check_drift` → 漂移 0；`check_secrets --history` → 0 项风险；tag 未改动（9 个 lightweight）
- 复验人：DSH 主会话（自审，非独立）｜复验日期：`2026-12-14`｜结论：自审侧 6 项已闭环、0 部分、5 项未闭环（P0=0 / P1=2 / P2=2 / P3=1）；不替代 L2。
- 签字：不需要人工 md 签字；验收结论以 `reports/CURRENT.md` 当前记录与审计台账（`reports/audits/INDEX.md`）为准（AUD-27）；治理仓 ACCEPTANCE 台账仅历史，不再作为现行依据。

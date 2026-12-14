# dict_ner 审计回执 — 2026-12-14

> 回执ID：`RCPT-DN-20261214-01`｜对应报告ID：`none`（业务仓自服务回执；review-1214 自审，无治理仓报告，**不替代 L2**）
> 审计轮次：`review-1214`｜整改执行：DSH 主会话（同一会话自审→自修→自验）｜回执提交：`2026-12-14`｜复验状态：`待复验`（自审不替代 L2）
> 整改基线：`audit-baseline: audit/review-1213/AUDIT-RECEIPT.md`（起始 HEAD `a27abe8`，2026-12-14 干净工作区）｜本轮整改提交：`673a11a`｜当前 HEAD：回执同笔提交（`git log -1 --format=%h -- audit/review-1214/AUDIT-RECEIPT.md`）
> 自检：`cd /Users/wainshine/newAI/yiAgent && python3 scripts/project_selfcheck.py --project dict_ner --json --history`（输出摘要贴在 §6）
> 范围与边界：dict_ner 已在 `registry/projects.yaml` 登记（T2 / 文档档 B / 上下游 / 未标 `monitored: false` 即默认监控），因此按指令用 `project_selfcheck.py --project dict_ner` 自检，未用只读脚本冒充未接入。只读自检 + 本仓自修；治理仓与 `registry` 只读（未改/未提交/未 push）；未 pull/push/tag/reset/checkout/改历史；未改模型/词典/数据/业务代码；历史 `audit/rNN`、`review-1213` 不覆盖；按 D-031 证据内嵌本回执、不建 `evidence/` 目录。

## 1. 整改总览

| 项 | 数量 | 说明 |
|---|---:|---|
| 报告问题总数 | 5 | 本轮自审自编号 A-01～A-05（无外部报告） |
| 已闭环 | 5 | A-01～A-05 |
| 部分完成 | 0 | — |
| 未整改 | 0 | 本轮发现项全部闭环；跨轮沿用项另见 §4 |
| 申请豁免 | 0 | 本轮未申请 |
| 跨轮未闭环（沿用 review-1213 编号） | 5 | A-07 P1 / A-11 P1 / A-08 P2 / A-09 P2 / A-10 P3：均待业主批准，本轮未改动，见 §4 |

一句话结论：本轮自审未发现 P0/P1；基线门禁全过（`project_selfcheck` PASS、`audit_projects` issues=0、`check_drift` 0、`check_links` 0、`check_secrets --history` 0、`bash scripts/check.sh` ok=14 fail=0），仅 `--full` 保留两处已知失败（gate 词典代差 / honest_gate P1）；本轮 5 项文档与门禁文本一致性修复（A-01～A-05）已闭环；review-1213 遗留 A-07～A-11 按 §4 挂账待业主，不冒充已修复；自审不替代 L2。

## 2. 问题闭环明细

| 问题ID | 等级 | 整改动作（改了什么） | 修改文件 | commit | 复现/验证命令 | 实际结果 | 自检结论 |
|---|---|---|---|---|---|---|---|
| A-01 | P2 | README 316 行超 DOC-03"超 200 行外链 docs/"且重复 docs/CHANGELOG：收敛为门面 188 行，重建流程/评估工具/迭代工作流迁入 `docs/architecture.md` §4.4/§4.5/§5（新增 §0 目录地图），重复版本记录表删除改 CHANGELOG 指针；过期 `HANDOVER §2.2/§1.4/§4.2` 指针随迁改 | `README.md`; `docs/architecture.md` | `673a11a` | `wc -l README.md`; `grep -c '^## ' README.md`; `python3 ../yiAgent/scripts/check_links.py --root .` | 188 行；11 个二级章节；断链 0 | 已闭环 |
| A-02 | P2 | `docs/artifacts.md` §6 残留项 5 仍称"check_drift 报 DAT-02、不擅自加忽略"，与已清零事实及同文件 §5 矛盾（DFT-01）：改写为 DAT-02 已清零 + 忽略规则范围 + 外置/历史清理仍待 GIT-06；新增 decisions #43 教训 | `docs/artifacts.md`; `docs/decisions.md` | `673a11a` | `grep -n "DAT-02" docs/artifacts.md`; `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` | §6.5 已为清零口径；漂移 0 | 已闭环 |
| A-03 | P3 | `scripts/check.sh` 过期诊断：`--full` drift 失败提示"CONTRACTS/模型 gitignore 存量"、header 说明与硬编码治理仓路径；改文案并让 GOV 取 `GOV_ROOT`/兄弟目录解析 | `scripts/check.sh` | `673a11a` | `bash scripts/check.sh --full` | drift 项 ✅ 漂移 0；`ok=15 fail=2`（仅 gate 词典代差 / honest_gate P1 已知） | 已闭环 |
| A-04 | P3 | 文档地图/状态停在 review-1213：`docs/README.md` 回执路径与索引、`AGENTS.md`/`HANDOVER.md`/`CHANGELOG.md`/`docs/decisions.md` 补齐 review-1214 轮次登记（本轮/上轮回执分列） | `docs/README.md`; `AGENTS.md`; `HANDOVER.md`; `CHANGELOG.md`; `docs/decisions.md` | `673a11a` | `grep -n "review-1214" docs/README.md AGENTS.md HANDOVER.md CHANGELOG.md`; `python3 ../yiAgent/scripts/check_handover.py --projects dict_ner` | 各文件命中；交接不合格 0 | 已闭环 |
| A-05 | P3 | 按"引入 yiAgent 规范"补 AGENTS：登记 yiAgent 规范入口与 5 类停问口径、D-031 证据形态；核对 D-032/D-033 Git 边界已存在且无冲突表述（旧"禁止任何 git 写/必须 pull"表述 0 处） | `AGENTS.md` | `673a11a` | `grep -n "D-031\|D-032/D-033\|5 类" AGENTS.md`; `grep -rn "禁止.*git\|不 commit\|必须 pull" --include='*.md' . \| grep -v "^./audit/"` | D-031/D-032/D-033 与 5 类停问均命中；冲突表述 0 | 已闭环 |

## 3. 逐条证据

### A-01（README 316 行超 DOC-03 且与 docs/CHANGELOG 重复）

- **原问题与证据**：`wc -l README.md` → 316（基线 `a27abe8`）；README「完整重建流程」与 `docs/architecture.md` §2.1/§2.2/§5 重复，「评估体系」「迭代工作流」与 §4 重复，「版本记录」表与 CHANGELOG 重复（违反 DOC-03 "60～150 行为宜，超 200 行外链 docs/" 与 META-05 单一事实源）；README 还残留过期指针 `HANDOVER §2.2` / `§1.4` / `§4.2`。
- **整改后证据**：

```text
命令：wc -l README.md
输出：     188 README.md
时间：2026-12-14 20:59

命令：grep -c '^## ' README.md
输出：11
时间：2026-12-14 20:59

命令：python3 ../yiAgent/scripts/check_links.py --root .
输出：扫描 64 个 Markdown 文件，检查 104 条相对链接/锚点｜✅ 未发现断链
时间：2026-12-14 21:01（回执文件落盘后复跑；与 §6 一致）
```

- **回归测试**：`bash scripts/check.sh --quick` → `ok=13 fail=0`（文档存在 + 产物清单 + CLI 冒烟）；`bash scripts/check.sh` → `ok=14 fail=0`（207 tests OK）。
- **关联变更**：CHANGELOG `[未发布]` 增 review-1214 段；docs/README 活文档索引与 `docs/architecture.md` 文档头（v1.1）同步。

### A-02（docs/artifacts.md §6.5 过期 DAT-02 声称）

- **原问题与证据**：基线 `docs/artifacts.md` 第 85 行写"治理自检 check_drift 仍报 1 项：`.gitignore` 未覆盖 `models/`（DAT-02）。不擅自加 `models/` 忽略…"，与同文件 §5 第 73 行（`models/*.pkl` 忽略已补、DAT-02 清零）和实测 `check_drift` 漂移 0 矛盾；review-1213 收尾只改了 §5 漏了 §6。
- **整改后证据**：

```text
命令：grep -n "DAT-02" docs/artifacts.md
输出：3: …（v1.1 修订 2026-12-14：§6 残留项同步 DAT-02 清零，删去过期"仍报 1 项"声称）…
      73: | 4 `git rm --cached` + `.gitignore` | … models/*.pkl 忽略规则已补（2026-12-14，DAT-02 漂移清零）…
      85: 5. DAT-02 已于 2026-12-14 清零：… check_drift.py --projects dict_ner 漂移 0；已跟踪 47 pkl 的 git rm --cached/历史清理仍按 §5 待 GIT-06 批准。
时间：2026-12-14 20:59

命令：python3 ../yiAgent/scripts/check_drift.py --projects dict_ner
输出：check_drift 1.1.0｜项目 1 个｜漂移 0 项｜✅ 未发现文档漂移
时间：2026-12-14 20:57
```

- **回归测试**：`project_selfcheck --project dict_ner --json` 的 `check_drift` 门禁 exit 0（§6）。
- **关联变更**：`docs/decisions.md` 新增踩坑 #43（"文档修复只改一处声称"）；HANDOVER §3.2 增行。

### A-03（scripts/check.sh 过期诊断文案与硬编码路径）

- **原问题与证据**：`scripts/check.sh` header 与 `--full` 分支写"剩 CONTRACTS/模型 gitignore 存量"（DAT-02 已清零后过期）；`GOV="/Users/wainshine/newAI/yiAgent"` 硬编码单机路径。
- **整改后证据**：

```text
命令：bash scripts/check.sh --full
输出：== dict_ner check.sh（mode=full）@ 673a11a ==
      [1/4] 版本唯一源与文档包 … ✅ VERSION = 4.2.2；✅ VERSION 与 core.config.SYSTEM_VERSION 一致
      [2/4] 产物清单与哈希（DAT-11） ✅ gen_artifact_manifests --check
      [3/4] 全量测试（TST-01） ✅ unittest discover（207 条） Ran 207 tests in 64.224s / OK
      [4/4] CLI 冒烟（TST-05） ✅ run.py classify → ORG
      [full] 诊断项（gate/honest_gate 已知 FAIL，见 HANDOVER §4）
        ✅ check_drift 漂移 0
        ⚠️  gate.py FAIL（词典代差，预期） == GATE: FAIL (per-system diff rate < 0.50%; total diff 9008) ==
        ⚠️  honest_gate FAIL（vs v42 已知 P1，未修复） == GATE: FAIL (own macro-F1, tol=0.002) ==
      SUMMARY: ok=15 fail=2 (mode=full)
时间：2026-12-14 20:59
```

- **回归测试**：`bash scripts/check.sh`（默认）→ `SUMMARY: ok=14 fail=0 (mode=default)`，exit 0（§6）。

### A-04（review-1214 轮次登记与回执路径）

- **整改后证据**：

```text
命令：grep -n "review-1214" docs/README.md AGENTS.md HANDOVER.md CHANGELOG.md
输出：docs/README.md:20 本轮回执 audit/review-1214/AUDIT-RECEIPT.md；:68 本轮审计回执行（另列第 10 行 review-1213 历史回执）
      AGENTS.md:48 audit/ 含 review-1214/ 回执；:94 review-1214 自审回执路径
      HANDOVER.md:7 audit-round review-1214｜回执…｜audit-baseline a27abe8；:22 review-1214 回执行
      CHANGELOG.md:6 [未发布] 标题与 review-1214 整改段
时间：2026-12-14 20:59

命令：python3 ../yiAgent/scripts/check_handover.py --projects dict_ner
输出：check_handover 1.0.0｜项目 1｜外围豁免 0｜不合格 0 / ✅ dict_ner
时间：2026-12-14 20:57
```

### A-05（引入 yiAgent 规范：D-031 证据形态 / 5 类停问 / Git 边界核对）

- **整改后证据**：

```text
命令：grep -n "D-031\|5 类\|D-032/D-033" AGENTS.md
输出：4: > yiAgent 规范入口：同机 `../yiAgent/docs/QUICKSTART.md`；仅 5 类情况停问（需求歧义/破坏性操作/对外发布/隐私合规/跨项目架构取舍）…
      62: > Git 边界（D-032/D-033）：本地 add/commit 允许（作者 yiAgent + AI-Harness/AI-Model trailer）；禁 pull/push/tag/合 main/改历史…
      64: > 审计证据形态（D-031）：证据内嵌回执/报告，禁止新建 audit/r<NN>/evidence/ 逐项小文件…
时间：2026-12-14 20:59

命令：grep -rn "禁止任何 git\|不 commit\|不得 commit\|必须 pull\|pull --ff-only\|禁止提交\|不得提交\|no commit" --include='*.md' . | grep -v "^./audit/"
输出：（空；无与 D-032/D-033 冲突的旧规则表述；`docs/artifacts.md` 的"禁止 `git add .`/通配删"是暂存区通配删禁令，不冲突）
时间：2026-12-14 21:01
```

- **规范核对（非问题项）**：

| 类别 | 做法 | 结果 |
|---|---|---|
| 监控身份 | 读 `registry/projects.yaml` 的 dict_ner 条目（T2 / B / 上下游 / 无 `monitored: false`）；用 `project_selfcheck.py` | 已注册且监控，按监控仓自检；未用只读脚本冒充未接入 |
| D-031 证据形态 | `find audit -type d -name evidence`；统计 `audit/temp/` 文件数 | 无 `evidence/` 目录；`audit/temp/` 5 个历史文件（≤5，未扩、未删）；本轮证据内嵌本回执 §3 |
| D-032/D-033 Git 边界 | 检索 AGENTS/README/HANDOVER/CONTRACTS/docs 冲突表述；核对本轮提交 | 无冲突表述；本仓在本地 `main` commit；仅本地 `add`/`commit`（作者 `yiAgent` + `AI-Harness: DSH` / `AI-Model: deepseek-flash` trailer）；未 pull/push/tag/reset/checkout/改历史；不依赖 GitHub CLI/Desktop |
| D-034 | 仅 CDACO 业主授权，与本仓无涉 | 不适用 |
| 凭据/隐私 | `check_secrets --path . --history`；`project_selfcheck --history` | 工作区 0 项风险、历史 0 项风险（盲区：4 个 >1024KB 文本文件未扫，均为 `dicts/iter_v1.5.0/`、`dicts/export/`、`output/v3_feat` 数据文件，已由治理侧登记）；无凭据入库/无待处置项 |
| 治理仓只读 | `git -C ../yiAgent status --porcelain` | 输出为空（治理仓未改/未提交/未 push） |

## 4. 未闭环与豁免

本轮发现 A-01～A-05 已全部闭环；以下为**沿用 review-1213 回执编号**的跨轮未整改项，本轮未改动、卡点未变，不重复计为本轮新问题：

| 问题ID（review-1213） | 等级 | 状态 | 卡点 | 责任人/计划 | 申请豁免？ |
|---|---|---|---|---|---|
| A-07 | P1 | 未整改 | `honest_gate` vs 上一代生产模型 `clf_v3_baseline_v42.pkl` FAIL（own -0.0047 val / -0.0043 test，tol 0.002）；CB-2 校准/重训方案与生产模型替换需业主批准 | 业主批准模型批次后重训并跑 `honest_gate` | 否（按 P1 挂账） |
| A-11 | P1 | 未整改 | 47 个已跟踪 pkl（458.4MB）外置 + `git rm --cached` + 历史清理评估需 GIT-06 业主书面批准；`.gitignore` 忽略规则已就位 | 业主批准后按 `docs/artifacts.md` §5 执行 | 否 |
| A-08 | P2 | 未整改 | CB-4 空输入响应补 `proba` 属对外契约 schema 变更，需业主确认 + 下游容忍度 | 业主批准代码批后改 `v3/infer.py` + CONTRACTS + 断言 | 否 |
| A-09 | P2 | 未整改 | CB-3 `v3/train.py` manifest 写 DAT-11 需改代码并用真实重训验证 | 业主批准代码批后实施（含一次重训） | 否 |
| A-10 | P3 | 未整改 | GIT-08：v4.2.1/v4.2.2 tag 必须业主人工；候选提交与体例待定（现有 9 个 lightweight tag 未移动/删除） | 业主执行 | 否 |

> 豁免：本轮未申请；L0 不可豁免。跨轮 P1 已给卡点与责任人，不冒充"已修复"；review-1213 §4.1 的 5 项业主决策请求继续有效，治理侧索引以 `reports/audits/INDEX.md` 为准（本轮不向治理仓登记）。

## 5. 残留风险与说明

- **未提交改动**：无。本轮整改 `673a11a`（9 文件）与本回执同批本地提交（回执提交为本文件最后修改提交，交付态 `git status --porcelain` 为空）。
- **环境差异**：验证环境为本机 macOS / Python 3.14；本轮未跑训练/词典重建（避免满核与污染产物）；`output/*` 为 gitignored 本机证据，不入库。
- **范围外发现（不顺手修）**：治理仓 `reports/CURRENT.md` #8 仍把 dict_ner `models/` DAT-02 列为"项目侧"开放项（本仓已于 2026-12-14 清零，`check_drift` 0）；治理仓只读，刷新由治理会话/业主决定，本轮未改治理仓/registry。`reports/audits/INDEX.md` 的 review-1214 被动索引不由项目登记。
- **证据形态**：本回执证据全部内嵌（D-031）；未新建 `audit/rNN/evidence/` 或逐项小文件；`audit/temp/` 5 个历史文件保留未删。
- **自审局限**：同一会话完成自审→自修→自验，独立性不足；结论不替代 L2，L2 复验以治理仓只读抽检为准。
- **跨轮项**：A-07～A-11 仍按 review-1213 回执挂账，需业主书面批准（GIT-06 / 模型批次 / 代码批 / GIT-08）。

## 6. 验收记录（以 `reports/CURRENT.md` 与审计台账为准；ACCEPTANCE 仅历史）

| 复验项 | 做法 | 结果 |
|---|---|---|
| 抽查 A-01 | `wc -l README.md`；`grep -c '^## ' README.md`；`check_links.py --root .` | 188 行；11 章节；断链 0 → 通过 |
| 抽查 A-02 | `grep -n "DAT-02" docs/artifacts.md`；`check_drift.py --projects dict_ner` | §6.5 已更新；漂移 0 → 通过 |
| 抽查 A-03 | `bash scripts/check.sh --full` | drift ✅；ok=15 fail=2（仅 gate/honest_gate 已知）→ 通过 |
| 抽查 A-04/A-05 | `grep -n "review-1214" …`；`grep -n "D-031\\|D-032/D-033\\|5 类" AGENTS.md`；`check_handover` | 均命中；交接不合格 0 → 通过 |
| 复现证据有效性 | 按 §3 命令逐条独立重跑（仓根执行，不依赖临时环境变量） | 输出与回执一致；已知失败项如实非 0 → 通过 |
| 是否引入新问题 | `audit_projects.py --projects dict_ner --no-write --skip-size --fail-on none`；`check_secrets --history` | issues=0（P0=0 P1=0 P2=0 P3=0）；历史 0 项风险 → 无新增 |
| 项目自检 | `project_selfcheck.py --project dict_ner --json`（基线 `673a11a`，`dirty: false`） | `result: PASS`；6 门禁全过：audit_projects issues=0、audit_evidence_dir 无 evidence/、check_handover 不合格 0、check_drift 0、check_secrets 0、check_test_gate ✅ |
| 本地门禁 | `bash scripts/check.sh` | `SUMMARY: ok=14 fail=0`；`Ran 207 tests in 66.435s / OK`；CLI `ORG` → 通过 |
| 诊断门禁（不掩盖） | `bash scripts/check.sh --full` | `ok=15 fail=2`：drift ✅；gate 词典代差 total diff 9008 / honest_gate FAIL（已知 A-07） |
| 文档地图/交接 | `check_links.py --root .`；`check_handover.py --projects dict_ner`；`check_drift.py --projects dict_ner` | 断链 0（64 文件/105 链接）；不合格 0；漂移 0 → 通过 |

- **交付态复跑**（收口提交后：`git rev-parse --short HEAD` = `git log -1 --format=%h -- audit/review-1214/AUDIT-RECEIPT.md`，交付态 `git status --porcelain` 为空；整改内容提交 `673a11a`，收口提交为回执同笔提交）：
  - `project_selfcheck.py --project dict_ner --json --history` → `dirty=false`、`result=PASS`（6 门禁全过；`check_handover` 无新鲜度警告）
  - `bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`；`bash scripts/check.sh --full` → `ok=15 fail=2`（仅已知 gate/honest_gate）
  - `check_drift` → 0；`check_handover` → 不合格 0；`audit_projects` → issues=0；`check_secrets --history` → 0 项风险；`find audit -type d -name evidence` → 无；`check_links` → 断链 0（64 文件/105 链接）
- 复验人：DSH 主会话（自审，非独立）｜复验日期：`2026-12-14`｜结论：本轮 5/5 已闭环，跨轮遗留 5 项未整改（P1=2 / P2=2 / P3=1，均待业主）；不替代 L2。
- 签字：不需要人工 md 签字；验收结论以 `reports/CURRENT.md` 当前记录与审计台账（`reports/audits/INDEX.md`）为准（AUD-27）；治理仓 ACCEPTANCE 台账仅历史，不再作为现行依据。

## 7. 附记：本轮文档同步差异核对（2026-12-14）

> 触发：review-1214 收口差异核对（不重审）；依据 `yiAgent/docs/14-项目注册与接入.md` §14.3.1 步骤 6。本轮 A-01～A-05 计数不变，以下为收口补全的记要。

- **核对范围**：回执与本轮文档的轮次是否为 review-1214、是否误把 review-1213 当本轮。
- **核对结果**：回执 `audit/review-1214/AUDIT-RECEIPT.md`（轮次 `review-1214`／回执ID `RCPT-DN-20261214-01`／基线 `a27abe8`）正确；`docs/README.md`（本轮回执、活文档索引）、`HANDOVER.md`（`audit-round: review-1214`、`audit-baseline: a27abe8`、待办、下一步）、`AGENTS.md`（`audit/` 与本轮回执路径）、`CHANGELOG.md`（`[未发布]` review-1214 段）均已是 review-1214，未把 review-1213 当作本轮；历史 `audit/review-1213/`、`audit/r01/` 保留未覆盖。
- **差异与修复（步骤 6）**：步骤 6 要求本轮写进 README 的"测试/门禁声明"；原 README 仅在文档地图写了本轮回执路径，"测试与验证"段缺轮次戳。已补一行：`门禁状态（2026-12-14，review-1214 自审）：bash scripts/check.sh → ok=14 fail=0；--full → ok=15 fail=2（仅已知 gate 词典代差 / honest_gate P1）`。
- **提交**：本附记与 `README.md`、`HANDOVER.md` 同笔本地收口提交（`git log -1 --format=%h -- audit/review-1214/AUDIT-RECEIPT.md`，交付时 = `git rev-parse --short HEAD`）；作者 `yiAgent` + trailers；未 push/pull/tag；未改治理仓。
- **收口验证**：`project_selfcheck.py --project dict_ner --json` → PASS（`dirty=false`）；`check_handover` → 不合格 0、无新鲜度警告；`check_links` → 断链 0；`check_drift` → 0；`audit_projects` → issues=0；`bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`（207 tests OK，CLI `ORG`）；`--full` → `ok=15 fail=2`（仅已知 gate/honest_gate）。

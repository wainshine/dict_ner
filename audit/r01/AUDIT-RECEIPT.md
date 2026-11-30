# dict_ner 审计回执 — 2026-12-01（W1 r01）

> 回执ID：`RCPT-DN-20261201-01`｜对应报告：`yiAgent/reports/audits/dict_ner-2026-11-29.md`（审计ID `AUD`，结论 CONDITIONAL）＋ `yiAgent/reports/w1-dispatch/dict_ner.md`（W1 派发单 v3.1.0）
> 审计轮次：`r01`｜整改执行：DSH 编码会话（非审计会话）｜回执提交：`2026-12-01`｜复验状态：**待复验**
> 整改基线：`audit-baseline: b08ed67`（2026-11-05，W1 整改前 HEAD；工作区干净）｜当前 HEAD：`git rev-parse HEAD`（= 本文件最后修改提交）
> 交付 HEAD：`git log -1 --format=%H -- audit/r01/AUDIT-RECEIPT.md`（实测值与 `git rev-parse HEAD` 一致，见交付回报）
> 范围：W1 非代码整改（README/AGENTS/HANDOVER/CHANGELOG/docs 地图/.gitignore/版本源/契约/门禁文档）。**未改业务代码、未改测试默认值、未移动/删除业务数据与 pkl、未 push、未建/切分支、未改 yiAgent。**

## 1. 整改总览

| 项 | 数量 | 说明 |
|---|---|---|
| 派发问题总数 | 6 | P0=0 / P1=1（X-7）/ P2=5（M-P1-1、M-P2-1～4） |
| 已闭环 | 5 | M-P1-1、M-P2-1、M-P2-2、M-P2-3、M-P2-4 |
| 部分完成 | 1 | X-7：清单/哈希/DAT-11 字段已闭环；pkl 外置与历史清理需 GIT-06 业主书面批准，见 §4 |
| 未整改 | 0 | — |
| 申请豁免 | 0 | — |

一句话结论：派发单 P0 无；P1 X-7 的**非破坏部分**（dicts/models manifest + SHA256SUMS + DAT-11 字段）已闭环，**外置部分按 GIT-06 阻塞待业主批准**；P2 五项全部闭环。

**交付态复跑**（验证时 HEAD `c06ef44`；其后仅文档文字更新（本回执 + HANDOVER 交接行），代码/产物/数据零改动）：`audit_projects.py` **问题 0 项**、可达档 **B**（`tier_ok=true`）；`check_handover.py` 不合格 0；`check_links.py` 断链 0；`bash scripts/check.sh` → `SUMMARY: ok=14 fail=0`（207 tests OK）；`check_drift.py` 7→1，仅剩 `models/` 的 DAT-02 告警（属 X-7 外置阻塞）。

## 2. 问题闭环明细

| 问题ID | 等级 | 整改动作（改了什么） | 修改文件 | commit | 复现/验证命令 | 实际结果 | 自查结论 |
|---|---|---|---|---|---|---|---|
| X-7 | P1 | 生成 `dicts/MANIFEST.json`（51 文件/401.9MB，逐文件 sha256+来源+生成命令+版本，顶层 sha256/count/size）+ `dicts/SHA256SUMS`、`models/SHA256SUMS`（5 pkl/56.5MB）；5 个模型 manifest 原地补 DAT-11 字段；新增只读生成/校验脚本与说明；pkl 只登记不动 | `dicts/MANIFEST.json`; `dicts/SHA256SUMS`; `models/SHA256SUMS`; `models/manifest_v3*.json`; `scripts/gen_artifact_manifests.py`; `docs/artifacts.md` | `baa0e1a`; `80c1b3f` | `python3 scripts/gen_artifact_manifests.py --check`; `shasum -a 256 -c dicts/SHA256SUMS`; `shasum -a 256 -c models/SHA256SUMS` | `✅ SUMMARY: dicts 51 files + models 5 pkl 清单一致，sha256 全部匹配`；两份 `-c` 全 `OK`（exit 0） | **部分完成**（外置 GIT-06 阻塞，见 §4） |
| M-P1-1 | P2 | `audit/HANDOVER.md` → 仓根 `HANDOVER.md`（344→126 行，五段）；架构/管线/血缘/门禁/重建 → `docs/architecture.md`；决策/踩坑全录 → `docs/decisions.md`；`audit/` 只留审计留痕 | `HANDOVER.md`; `docs/architecture.md`; `docs/decisions.md`; `README.md`; `AGENTS.md`; `CHANGELOG.md`; `audit/HANDOVER.md`（删除） | `e28d7cb` | `test -f HANDOVER.md && wc -l < HANDOVER.md`; `python3 ../yiAgent/scripts/check_handover.py --projects dict_ner` | `126`；`check_handover 1.0.0｜项目 1｜不合格 0 ✅` | 已闭环 |
| M-P2-1 | P2 | 建 `docs/`：文档地图 `docs/README.md`（唯一位置约定+活文档索引）、架构/决策/产物三篇专题；README 文档体系改指针 | `docs/README.md`; `docs/architecture.md`; `docs/decisions.md`; `README.md`; `AGENTS.md` | `e28d7cb` | `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none`（JSON 读 `checks.docs_dir/docs_map`） | `docs_dir=pass`、`docs_map=pass`，可达档 **B**（`tier_ok=true`） | 已闭环 |
| M-P2-2 | P2 | 新增 `scripts/check.sh`：版本/文档 + 产物哈希 + 207 测试 + CLI 冒烟，末行 `SUMMARY`；`--quick`/`--full`（已知失败门禁放 full，不掩盖） | `scripts/check.sh`; `README.md`; `AGENTS.md`; `HANDOVER.md`; `CHANGELOG.md` | `312f3d5`（`c00b6dd` 加入 CONTRACTS 检查） | `bash scripts/check.sh` | `SUMMARY: ok=14 fail=0 (mode=default)`（exit 0）；`--quick` → `ok=13 fail=0` | 已闭环 |
| M-P2-3 | P2 | 建根 `VERSION`（`4.2.2`，不带 `v`）作代码版本唯一源；README/AGENTS/HANDOVER 改指针；`check.sh` 校验与 `core/config.SYSTEM_VERSION` 一致 | `VERSION`; `README.md`; `AGENTS.md`; `HANDOVER.md`; `docs/README.md`; `scripts/check.sh` | `312f3d5` | `cat VERSION`; `bash scripts/check.sh`（版本项）; `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner` | `4.2.2`；`✅ VERSION 与 core.config.SYSTEM_VERSION 一致`；drift 的 `version/version-copy` 项 0 | 已闭环（运行时副本接线列 CB-1，见 §4） |
| M-P2-4 | P2 | 新增 `CONTRACTS.md` v1.0：入向数据表、四词典/模型/HTTP/CLI 出向、9 条不变量、格式版本、兼容承诺、9 类失败模式+超时重试、真实响应样例、变更记录；README/AGENTS/docs 地图/check.sh 同步 | `CONTRACTS.md`; `README.md`; `AGENTS.md`; `HANDOVER.md`; `docs/README.md`; `scripts/check.sh`; `CHANGELOG.md` | `c00b6dd` | `python3 ../yiAgent/scripts/check_drift.py --projects dict_ner`; `python3 ../yiAgent/scripts/check_links.py --root .` | drift 的 `contracts` 项清零；`✅ 未发现断链`（61 文件/85 链接） | 已闭环 |

## 3. 逐条证据

### X-7（产物入库且无 artifact-manifest）

- **原问题与证据**（派发单 §1）：`dicts` 42 pkl + `models` 5 pkl 已入库、全仓无 SHA256SUMS；`check_drift.py` 报 5 个 `manifest` 缺 DAT-11 字段 + `contracts` 缺失。
- **整改后证据**：

```text
命令：cd /Users/wainshine/newAI/dict_ner && python3 scripts/gen_artifact_manifests.py --check
输出：✅ SUMMARY: dicts 51 files + models 5 pkl 清单一致，sha256 全部匹配
时间：2026-12-01 00:37

命令：shasum -a 256 -c dicts/SHA256SUMS | tail -1 && shasum -a 256 -c models/SHA256SUMS | tail -1
输出：dicts/v1.4.1_patch_log.json: OK
      models/clf_v3_compact.pkl: OK
时间：2026-12-01 00:23

命令：git ls-files '*.pkl' | wc -l ; git diff b08ed67..HEAD --stat -- dicts/*.pkl models/*.pkl
输出：47 ; （无输出：pkl 二进制零改动）
时间：2026-12-01 00:37
```

- **实测体量（与派发单口径差异，已更正）**：已跟踪 pkl 47 个 = dicts 42（**401.9 MB**）+ models 5（**56.5 MB**，非派发单记的 97MB——97MB 是 `models/` 目录 du，含未跟踪 `exp_*.pkl`）；`dicts/` 目录 stat **2.49 GiB** / du **2.5 GB**（含未跟踪 `iter_v1.5.0/` 2.14GB、`export/` 6.7MB）；未跟踪本机产物已登记 `local_untracked`，不参与哈希。
- **回归测试**：`bash scripts/check.sh` → `ok=14 fail=0`；`check_drift` manifest 项 5→0。
- **关联变更**：CHANGELOG `[未发布]` X-7 条目；`docs/artifacts.md` 新增；CONTRACTS §2/§7.2 登记产物。

### M-P1-1（HANDOVER 位置与体量）

```text
命令：cd /Users/wainshine/newAI/dict_ner && wc -l HANDOVER.md docs/architecture.md docs/decisions.md
输出：126 HANDOVER.md / 232 docs/architecture.md / 84 docs/decisions.md
时间：2026-12-01 00:30

命令：python3 ../yiAgent/scripts/check_handover.py --projects dict_ner
输出：check_handover 1.0.0｜项目 1｜不合格 0
        ✅ dict_ner
时间：2026-12-01 00:45
```

`audit/` 下不再有 HANDOVER；原文件 344 行内容全部保留（架构/血缘/门禁/重建 → `docs/architecture.md`，40+ 条决策与 41 条踩坑 → `docs/decisions.md`）。

### M-P2-1（docs/ 与文档地图）

```text
命令：ls docs/ && python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none
输出：README.md  architecture.md  artifacts.md  decisions.md
      checks: docs_dir=pass  docs_map=pass  achieved_tier=B  expected=B  tier_ok=True
时间：2026-12-01 00:45
```

### M-P2-2（本地门禁）

```text
命令：cd /Users/wainshine/newAI/dict_ner && bash scripts/check.sh
输出：[1/4] 版本唯一源与文档包 ✅ … [2/4] 产物清单与哈希 ✅ … [3/4] unittest discover（207 条）✅ Ran 207 tests in 65.011s OK … [4/4] run.py classify → ORG ✅
      SUMMARY: ok=14 fail=0 (mode=default)     （exit 0）
时间：2026-12-01 00:34
```

`--full` 为诊断模式：`gate.py`（词典代差，现状预期 FAIL）与 `honest_gate`（已知 P1，未修复）放这里，不混入默认门禁，避免"绿门禁掩盖已知红项"。

### M-P2-3（版本唯一源）

```text
命令：cat VERSION ; bash scripts/check.sh（摘要）
输出：4.2.2
      ✅ VERSION 与 core.config.SYSTEM_VERSION 一致
时间：2026-12-01 00:37
```

`core/config.py SYSTEM_VERSION` 当前为 `"v4.2.2"` 副本（值一致）；改由 `VERSION` 驱动属业务代码改动，列代码批 CB-1 待业主确认（§4），本轮不擅自改。

### M-P2-4（CONTRACTS）

```text
命令：python3 ../yiAgent/scripts/check_drift.py --projects dict_ner
输出：漂移 1 项（仅 [gitignore] models/ DAT-02；contracts/version/manifest 项清零）
时间：2026-12-01 00:45

命令：python3 ../yiAgent/scripts/check_links.py --root /Users/wainshine/newAI/dict_ner
输出：扫描 61 个 Markdown 文件，检查 85 条相对链接/锚点（模板未纳入）｜✅ 未发现断链
时间：2026-12-01 00:45
```

契约中 `INV-6` 如实记录"空输入响应缺 `proba`"的现状（实测 `V3Classifier().classify('')` 返回 `{"text":"","category":"UNKNOWN","confidence":1.0,"best":None,"all":None}`），修复列 CB-4，不在 W1 改代码。

### 交付态复跑（末笔提交后，工作树与交付树一致）

```text
$ python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none
完成：1 个项目｜问题 0 项（P0=0 P1=0 P2=0 P3=0）
checks: readme/agents/handover/changelog/docs_dir/docs_map/gitignore/tests/ci/version/contracts/decisions 全 pass
achieved_tier=B  expected=B  tier_ok=True
时间：2026-12-01 00:41

$ python3 ../yiAgent/scripts/check_handover.py --projects dict_ner
check_handover 1.0.0｜项目 1｜不合格 0
  ✅ dict_ner

$ python3 ../yiAgent/scripts/check_links.py --root .
扫描 61 个 Markdown 文件，检查 85 条相对链接/锚点｜✅ 未发现断链

$ python3 ../yiAgent/scripts/check_drift.py --projects dict_ner
漂移 1 项：[gitignore] .gitignore — 数据目录 models/ 未被 .gitignore 覆盖（DAT-02）
（version / version-copy / manifest×5 / contracts 项均已清零）

$ bash scripts/check.sh
[1/4] 版本唯一源与文档包 ✅  [2/4] 产物清单与哈希 ✅
[3/4] unittest discover（207 条）✅ Ran 207 tests in 59.690s OK
[4/4] run.py classify → ORG ✅
SUMMARY: ok=14 fail=0 (mode=default)      （exit 0）
时间：2026-12-01 00:41
```

## 4. 未闭环与豁免

| 问题ID | 状态 | 卡点 | 计划完成 | 申请豁免？ |
|---|---|---|---|---|
| X-7（外置部分） | 部分完成 | `git rm --cached` / 历史清理属 GIT-06 L0 破坏性操作，必须业主书面批准（沉默≠同意）；未批准前只登记不删除 | 业主批准后 ≤7 天 | 否 |
| N-01 `honest_gate` FAIL | 未纳入 W1（代码/训练批） | 需重训与校准方案（CB-2），非文档整改可闭环；README/HANDOVER 已如实置顶 | 方案评审后 | 否 |
| N-03 tag 落后 | 未纳入 W1（业主人工） | GIT-08：发版提交/tag 必须人工，编码会话不代打 | 业主决定 | 否 |
| CB-1 / CB-3 / CB-4 | 待确认代码批 | 分别需要改 `core/config.py`（VERSION 接线）、`v3/train.py`（写 DAT-11）、`v3/infer.py`（空输入补 `proba`）；按纪律先报计划等业主确认 | 批准后单独提交 | 否 |
| DAT-02 `models/` gitignore | 部分完成（工具告警） | 全目录忽略会连带忽略需入库的 `manifest_*.json`/`SHA256SUMS`；正确解是 GIT-04 外置后目录只留 manifest，随 X-7 一起处理 | 同 X-7 | 否 |

## 5. 残留风险与说明

- **未提交改动**：无（`git status --porcelain` 为空；本回执为最后一笔提交）。
- **未碰业务面**：`git diff b08ed67..HEAD --stat` 只含 md/sh/json/VERSION/清单文件；`v3/ v2/ core/ tools/ tests/` 代码零改动，pkl 零改动（见 X-7 证据）。
- **口径更正（派发单与实测差异）**：models「5 pkl 97MB」实为**目录 du 97MB / 已跟踪 56.5MB**；dicts「约 2.0GB stat」实测 **2.49 GiB stat / 2.5GB du**（2.14GB 来自未跟踪 `iter_v1.5.0/`）。以本回执与 `dicts/MANIFEST.json` 为准。
- **诚实声明**：历史产物生成时未记录 `git_dirty`/commit，manifest 写 `git_dirty: null` + `provenance_note`；`v3/train.py` 重训会按旧模板重写 `manifest_v3.json` 并丢 DAT-11 字段（CB-3）。
- **`.gitignore`**：补凭据/环境层（`.env*`/`*.key`/`*.pem`/`credentials*.json`），`audit_projects` 的 GIT-01 warn 由 warn→pass；未加 `models/` 全目录忽略（理由见 §4）。
- **其它留档**：README 305 行 > DOC-03 建议 200 行（非派发项，已列 HANDOVER P2）；`docs/requests/` 未建（B 档非必需，当前无待办工单，API-10 发起跨仓变更时再建）。
- **范围外发现（未修，另开代码批）**：空输入响应缺 `proba`（CONTRACTS INV-6 已披露，CB-4）；`core/config.py` 版本副本（CB-1）。

### 5.4 治理仓待办（不在本仓修改，交给主会话）

1. `registry/projects.yaml`：`dict_ner.downstream` 由 `[]` 改为 `name_novel`（W3-1，派发单 M-P2-4 附注）。
2. `registry/projects.yaml`：`version_source` 由「README 标题（待建 VERSION）」改为 `VERSION`（值 `4.2.2`）。
3. `reports/audits/INDEX.md` / 派发单索引：登记本轮 r01 回执与本仓交付 HEAD。
4. 复验报告（L2）：按 AUD-13 抽验 P0/P1 100%（X-7 命令与哈希）、P2 全量；本会话不给自己签字（AUD-04）。

## 6. 审计方复验

| 复验项 | 做法 | 结果 |
|---|---|---|
| 抽查 X-7 | 重跑 `python3 scripts/gen_artifact_manifests.py --check`；`shasum -a 256 -c dicts/SHA256SUMS`；任取一个 `models/manifest_*.json` 对 `sha256` | 待复验 |
| 抽查 M-P2-2/3 | `bash scripts/check.sh`；`cat VERSION`；改一行 VERSION 验证 `check.sh` 失败（可逆） | 待复验 |
| 证据有效性 | 回执命令是否可独立运行、输出是否一致（无临时环境变量） | 待复验 |
| 是否引入新问题 | `python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none`；`check_links.py`；`check_drift.py` | 交付态实测（HEAD `c06ef44`）：问题 0 项（可达档 B）、断链 0、drift 1 项=GIT-04 阻塞；其后仅文档文字更新 |

- 复验人：审计会话｜复验日期：待定｜结论：**待复验**
- 签字：待业主/审计负责人；**本回执由整改方填写，审计方不得由同一会话签字（AUD-04）**。

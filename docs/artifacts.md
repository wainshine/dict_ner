# 产物清单与校验（artifacts）

> 文档ID：`dict_ner-ART-001`｜状态：生效 v1.1｜归属：主会话｜生效：`2026-12-01`（v1.1 修订 2026-12-14：§6 残留项同步 DAT-02 清零，删去过期"仍报 1 项"声称）｜上游依据：[HANDOVER](../HANDOVER.md)、`yiAgent/docs/10-数据与同步.md`（DAT-11）、`yiAgent/docs/04-Git与隐私.md`（GIT-02/04/06）

> 定位：**可被下游消费的文件**（词典 pkl、模型 pkl、证据 JSON）的版本、哈希、来源与校验方式。W1 P1 X-7 的非破坏整改产物。
> 一句话：**只登记，不移动、不删除、不改写**；`git rm --cached` / 历史清理属 GIT-06 业主批准范围。

## 1. 体量与边界（2026-12-01 实测）

| 范围 | 文件数 | 大小 | 入库 | 说明 |
|---|---:|---:|---|---|
| `dicts/` 已跟踪产物 | 51（42 pkl + 9 json） | 401.9 MB | 是（存量，GIT-04） | 词典 + 剪枝/补丁证据；清单见 [`dicts/MANIFEST.json`](../dicts/MANIFEST.json) 与 [`dicts/SHA256SUMS`](../dicts/SHA256SUMS) |
| `models/` 已跟踪产物 | 5 pkl | 56.5 MB | 是（存量） | 现役 + 4 个归档/备选；清单见 [`models/SHA256SUMS`](../models/SHA256SUMS) |
| `models/` 目录 du | 10 + 3 exp | 97 MB | 否（`models/exp_*.pkl` gitignored） | 97MB 含未跟踪实验模型；**不是**已跟踪体积 |
| `dicts/` 目录 stat / du | 105 | 2.49 GiB / 2.5 GB | 否（`iter_v1.5.0/`、`export/` 等 gitignored） | 可再生本机中间产物，不参与哈希校验 |
| 全仓 pkl 已跟踪合计 | 47 | 458.4 MB | 是 | 42 + 5；外置计划见 §5 |

> 口径：`stat` 为文件表观大小合计，`du` 为磁盘占用；两者不同属正常（稀疏/块对齐）。派发单记「dicts 约 2.0GB stat / 2.5GB du」「models 5 个 pkl 97MB」，实测更正为 **2.49 GiB stat** 与 **已跟踪 56.5MB / 目录 97MB**（差异来自未跟踪 `iter_v1.5.0/` 与 `exp_*.pkl`）。

## 2. 清单文件与字段

| 文件 | 内容 | 维护方式 |
|---|---|---|
| `dicts/MANIFEST.json` | 顶层 dataset/version/source/generator/retention_cut/**sha256（SHA256SUMS 内容摘要）/count/size** + 逐文件 `path/kind/version/status/bytes/sha256/source/generator` + 未跟踪本机产物汇总 | `python3 scripts/gen_artifact_manifests.py --write` |
| `dicts/SHA256SUMS` | `sha256  dicts/<file>` × 51 | 同上 |
| `models/SHA256SUMS` | `sha256  models/<pkl>` × 5 | 同上 |
| `models/manifest_*.json` | 原训练血缘/指标字段 **不改**，补 DAT-11：`source/sha256/size_bytes/generator/schema_version/artifact_version/rows/retention_cut/parent` | 同上（原地补字段） |

字段口径（DAT-11）：来源 `source`、时间 `generated_at`、大小 `size_bytes/bytes`、`sha256`、行数 `rows`（模型为训练样本数）、`schema_version`、生成命令 `generator.command`、版本 `artifact_version`/`version`、保留期 `retention_cut`。

**诚实声明**：历史产物生成时没有记录 `git_dirty`/生成 commit，清单写 `git_dirty: null` 并附 `provenance_note`；不追认、不伪造生成时状态。`v3/train.py` 未来重训会用旧模板覆盖 `manifest_v3.json`，DAT-11 字段需在代码批 CB-3 中固化（见 [HANDOVER](../HANDOVER.md) §2）。

## 3. 校验（可独立复跑）

```bash
cd /Users/wainshine/newAI/dict_ner

# 1) 哈希清单（两行 OK 摘要）
shasum -a 256 -c dicts/SHA256SUMS | tail -1     # 期望：dicts/v1.4.1_patch_log.json: OK
shasum -a 256 -c models/SHA256SUMS | tail -1    # 期望：models/clf_v3_compact.pkl: OK

# 2) 清单完整性 + 集合一致性 + DAT-11 字段（退出码 0/1）
python3 scripts/gen_artifact_manifests.py --check
# 期望：✅ SUMMARY: dicts 51 files + models 5 pkl 清单一致，sha256 全部匹配
```

不变量：

- `dicts/SHA256SUMS` 的文件集合 = `git ls-files dicts` 减去清单自身（51 个，不多不少）。
- `models/SHA256SUMS` 的文件集合 = 5 个已跟踪 pkl；每个 pkl 的 sha256 = 对应 `manifest_*.json` 的 `sha256`。
- 任一 pkl 内容变化 → 必须重跑 `--write` 并提交清单，否则 `--check` 失败（门禁语义）。

## 4. 重新生成（何时跑）

```bash
# 词典/模型产物新增、替换或删除后
python3 scripts/gen_artifact_manifests.py --write
python3 scripts/gen_artifact_manifests.py --check   # 写后自检
```

触发时机：词典升版（四同升）、模型重训归档、产物外置/删除（GIT-06 批准后）、发版前。
`scripts/check.sh` 默认跑 `--check`（只读校验），不写文件。

## 5. 外置计划（P1 X-7 剩余，阻塞在业主批准）

GIT-04 要求已入库大文件处置：识别 → 评估 → 备份 → `git rm --cached` + 补 `.gitignore` → 历史清理（须 GIT-06 人工批准）→ 复核。当前只完成「识别 + 备份哈希清单 + 登记」，**未做任何 `git rm --cached`、未改写历史、未移动文件**。

| 步骤 | 内容 | 状态 |
|---|---|---|
| 1 识别 | 42 dicts pkl + 5 models pkl（458.4MB）；最大单文件 `loc_v1.2.2/1.2.3/1.3.0.pkl` 30.6MB（>10MB 告警线，未超 50MB 禁令） | ✅ 完成（本文件 + MANIFEST） |
| 2 评估 | 判定三问：可重建（是，词典/训练链可重跑）、可按 manifest 取回（是，sha256 清单）、测试必需（部分 legacy 测试锚定 v1.1.2/v1.2.x，需改用夹具或保留小样本） | ✅ 完成 |
| 3 备份 | 外置包 + `SHA256SUMS`（与本仓清单同哈希） | ⏳ 待批准后执行 |
| 4 `git rm --cached` + `.gitignore` | 显式文件列表，禁止 `git add .`/通配删；**`models/*.pkl` 忽略规则已补（2026-12-14，DAT-02 漂移清零；不影响已跟踪 5 pkl，新模型 pkl 需显式 `git add -f` 并登记 DAT-11）**；`dicts/*.pkl` 与已跟踪 47 pkl 的 `git rm --cached` 仍需批准 | ⏳ **外置/移除需 GIT-06 业主书面批准**（忽略规则部分已完成） |
| 5 历史清理 | `.git` 7.4G（audit 报告），改写历史 = L0 破坏性操作，需单独批准 | ⏳ 未申请 |
| 6 复核 | 干净 clone 可运行（缺词典时 fail-fast 已有）；下游 `name_novel` 改读外置包并通过契约回归 | ⏳ 待 4/5 |

未批准前：**只登记不删除**；本仓 HANDOVER §2 与回执 §4 记录同一阻塞项（GIT-06）。

## 6. 已知残留

1. `git_dirty` 历史缺失（见 §2 诚实声明）。
2. `v3/train.py` 重训会按旧模板重写 manifest，丢掉 DAT-11 字段 → 代码批 CB-3（`train.py` 生成时写 source/sha256/generator/git_dirty）。
3. 单文件 30.6MB > GIT-02 的 10MB 告警线（未超 50MB 禁令）；外置后消除。
4. `.git` 体积 7.4G（审计报告 2026-11-29）→ 历史清理独立议题，不在 W1。
5. DAT-02 已于 2026-12-14 清零：`.gitignore` 补 `models/*.pkl`（只忽略新模型 pkl，不影响已跟踪 5 pkl 与需入库的 `manifest_*.json`/`SHA256SUMS`），`check_drift.py --projects dict_ner` 漂移 0；已跟踪 47 pkl 的 `git rm --cached`/历史清理仍按 §5 待 GIT-06 批准。

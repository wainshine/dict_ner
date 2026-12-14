# dict_ner 文档地图

> 文档ID：`dict_ner-DOC-001`｜状态：生效 v1.1｜归属：主会话｜生效：`2026-12-01`（v1.1 修订 2026-12-14：本轮回执路径切到 review-1214，index 日期同步）｜上游依据：[README](../README.md)、[AGENTS](../AGENTS.md)、`yiAgent/docs/01-文档体系.md`
> 用途：回答"某类文档放哪、谁维护、何时更新"。新文档先在本表登记再创建；找不到类别的先登记到 §6 待分类。

## 1. 唯一位置约定

| 文档类型 | 唯一位置 | 维护者 | 更新时机 | 检查方式 |
|---|---|---|---|---|
| 门面：是什么/怎么跑/看哪里 | `README.md` | 主会话 | 能力、启动方式、文档地图、已知限制变化 | `audit_projects.py`（DOC-03） |
| 会话速通：状态/地图/红线/命令 | `AGENTS.md` | 主会话 | 状态/红线/常用命令变化 | `audit_projects.py`（DOC-01） |
| 交接：状态/待办/决策摘要/验证/下一步 | `HANDOVER.md` | 主会话 | 每次会话结束前 | `check_handover.py`（DOC-04） |
| 版本历史（只追加） | `CHANGELOG.md` | 主会话 | 每个可感知变化 | `check_drift.py`；审计 |
| 代码版本唯一源 | `VERSION`（`X.Y.Z`，不带 `v`） | 主会话 | 发版 | `check_drift.py`（VER-01） |
| 对外契约（入向/出向/不变量/失败模式） | `CONTRACTS.md` | 主会话 | 接口、产物、字段、语义变化 | `check_drift.py`（API-01/02） |
| 架构/管线/数据血缘/门禁（专题） | `docs/architecture.md` | 主会话 | 架构、训练/词典链、门禁变化 | 审计人工核对 |
| 决策记录 + 踩坑全录（专题） | `docs/decisions.md` | 主会话 | 新决策定案、坑重复出现 | 审计抽查 |
| 产物清单/哈希/重建命令（专题） | `docs/artifacts.md` | 主会话 | 产物增删、版本升级、外置 | 审计 + `SHA256SUMS` 校验 |
| 跨仓工单 | `docs/requests/`（按需创建；当前无待办） | 发起方主会话 | 跨仓变更发起/签收 | 审计核对（API-10） |
| 审计留痕（只追加） | `audit/`；本轮回执 `audit/review-1214/AUDIT-RECEIPT.md` | 审计/被审计会话 | 每轮审计/整改 | 只追加，不改旧报告 |
| 规范性规范条款（如需） | `docs/NN-<主题>.md` | 主会话 | 规则变化 | 审计核规则 ID |
| 一次性分析/临时产物 | `output/`（gitignored）或 `/tmp` | 编码会话 | 随时 | `.gitignore` |

规则：

- 一份事实只有一个权威位置，其余只写指针；README 不写进度，HANDOVER 不写完整架构（META-05 / DOC-09）。
- 历史审计报告（`audit/*.md`）只追加不修改；结论有误另开新报告并引用旧报告。
- `output/`、`data/` 不入 git；产物版本走 manifest（VER-18），代码版本走 `VERSION`（VER-01）。

## 2. 目录结构

```text
dict_ner/
├── README.md / AGENTS.md / HANDOVER.md / CHANGELOG.md
├── VERSION                  # 代码版本唯一源，X.Y.Z
├── CONTRACTS.md             # 对外契约
├── docs/
│   ├── README.md            # 本文件：文档地图
│   ├── architecture.md      # 架构/管线/血缘/门禁/重建
│   ├── decisions.md         # 决策记录 + 踩坑全录
│   └── artifacts.md         # 产物清单/哈希/校验
│   （跨仓工单按需建 requests/，当前无待办）
├── audit/                   # 审计报告（只追加）+ rNN/、review-1213/、review-1214/ 轮次目录
├── v3/ v2/ core/ tools/ scripts/check.sh tests/
├── dicts/ models/           # 产物（哈希见 SHA256SUMS / MANIFEST）
└── data/ output/            # 本机数据与评估产物（不入 git）
```

## 3. 命名规则

- 根级约定文件用固定大写名：`README` / `AGENTS` / `HANDOVER` / `CHANGELOG` / `CONTRACTS` / `VERSION`，不得改成项目特有名称。
- 专题文档：`英文-slug.md` 或 `中文主题.md`，不带日期；规范条款 `NN-中文标题.md`（NN 两位、编号不复用）。
- 回执：`audit/<轮次>/AUDIT-RECEIPT.md`（每轮一份；治理轮次 `rNN`，存量治理轮次 `review-1213` / `review-1214`，历史轮次不覆盖）；审计报告按 `audit/<来源>_<YYYY-MM-DD>_<主题>.md` 存档。
- 禁止 `最终版.md`、`新建文档.md`、`copy of ...` 之类命名。

## 4. 活文档索引

| # | 文档 | 路径 | 状态 | 最后更新 | 负责人 | 说明 |
|---|---|---|---|---|---|---|
| 1 | 门面 | [`README.md`](../README.md) | 生效 | 2026-12-14 | 主会话 | 是什么/怎么跑/看哪里；收敛为门面（≤200 行，明细外链 docs/） |
| 2 | 会话速通 | [`AGENTS.md`](../AGENTS.md) | 生效 | 2026-12-14 | 主会话 | 状态/文件地图/红线/常用命令 |
| 3 | 交接文档 | [`HANDOVER.md`](../HANDOVER.md) | 生效 | 2026-12-14 | 主会话 | 状态快照/待办/决策与坑/验证/下一步 |
| 4 | 版本历史 | [`CHANGELOG.md`](../CHANGELOG.md) | 生效 | 2026-12-14 | 主会话 | 只追加；`[未发布]` 为 review-1214 自审 + review-1213 + W1 整改条目 |
| 5 | 本文件 | [`docs/README.md`](./README.md) | 生效 | 2026-12-14 | 主会话 | 文档地图（位置约定 + 活文档索引） |
| 6 | 架构与管线 | [`docs/architecture.md`](./architecture.md) | 生效 | 2026-12-14 | 主会话 | 原 `audit/HANDOVER.md` §1–§4、§8 迁入 + §0 目录地图/§4.4 评估工具/§4.5 迭代工作流 |
| 7 | 决策与踩坑 | [`docs/decisions.md`](./decisions.md) | 生效 | 2026-12-14 | 主会话 | 原 `audit/HANDOVER.md` §6–§7 迁入 |
| 8 | 产物清单与校验 | [`docs/artifacts.md`](./artifacts.md) | 生效 | 2026-12-14 | 主会话 | 词典/模型 pkl 的版本、sha256、来源、外置计划 |
| 9 | 本轮审计回执 | [`audit/review-1214/AUDIT-RECEIPT.md`](../audit/review-1214/AUDIT-RECEIPT.md) | 生效 | 2026-12-14 | 主会话 | review-1214 自审→自修→自验证据；自审不替代 L2 |
| 10 | 上轮审计回执 | [`audit/review-1213/AUDIT-RECEIPT.md`](../audit/review-1213/AUDIT-RECEIPT.md) | 生效 | 2026-12-14 | 主会话 | review-1213 历史回执（保留不覆盖）；自审不替代 L2 |

状态口径：**生效**（可作为依据）｜**草稿**（不可作为审计依据）｜**废弃**（保留原文 + 替代指针）。

## 5. 新文档放哪（决策流程）

1. 先查 §1 表格：属于已定义类型 → 放唯一位置，不新建目录。
2. 不属于任何类型 → 在 §6 待分类登记，同时问主会话；不得自行发明目录。
3. 一次性分析/临时命令 → 只留会话或 `output/`；结论成熟后转成 HANDOVER/CHANGELOG 条目。
4. 被取代的旧文档 → 原位加废弃说明 + 替代指针（不删正文），在本表标"废弃"。
5. 新增/删除文档后：更新本表 + `CHANGELOG.md` 同批提交，并检查交叉引用。

## 6. 待分类

| 文档 | 提议位置 | 理由 | 登记日期 | 主会话结论 |
|---|---|---|---|---|
| （暂无） | — | — | — | — |

## 7. 文档健康度

- 断链：`python3 ../yiAgent/scripts/check_links.py --root .`
- 版本/路径/契约漂移：`python3 ../yiAgent/scripts/check_drift.py --projects dict_ner`
- 文档包与头部：`python3 ../yiAgent/scripts/audit_projects.py --projects dict_ner --no-write --fail-on none`
- 交接五段：`python3 ../yiAgent/scripts/check_handover.py --projects dict_ner`

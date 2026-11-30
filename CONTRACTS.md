# dict_ner 对外契约（CONTRACTS）

> 文档ID：`dict_ner-API-001`｜状态：生效 v1.0｜归属：主会话｜生效：`2026-12-01`｜上游依据：[README](./README.md)、[HANDOVER](./HANDOVER.md)、[docs/artifacts.md](./docs/artifacts.md)、`yiAgent/docs/11-上下游接口.md`（API-01/02）
> 一句话：本文件是**跨仓协作的合同**；代码与本文冲突时先停下对齐，不得单方面按代码执行。
> 跨仓只允许三种连接：**文件产物 / HTTP / CLI-Python API**；**禁止 import 或复制他仓代码**。契约变更 = 工单 + 双方 CHANGELOG（API-05/10）。
> 代码版本唯一源 [`VERSION`](./VERSION)（`4.2.2`）；词典/模型版本走产物 manifest（VER-18 双轨）。

## 1. 读谁（本仓的输入）

| 上游 | 提供方 | 入口（路径/接口） | 格式与版本 | 频率/时机 | 失败怎么办 |
|---|---|---|---|---|---|
| 切分语料 | registry 声明 `dict_build_py` / `dict_seg`；本机为历史语料衍生物 | `data/split/{org,poi,loc,org_company}/`（不入 git） | 纯文本/TSV，UTF-8；`org` 6 列 `dict,poi,idf,tag,ner,moe` | 词典迭代/评测时 | 缺列/缺文件 → 对应工具报错；运行时不受影响 |
| SQL 三表 | 内部数据（历史 SQL 时代产物） | `data/{addr,trade,suffix}_segments_sql.csv`（200 万 / 4 万 / 2.4 万行） | CSV **UTF-8 with BOM**（读取用 `utf-8-sig`） | 每次构建词典/推理启动 | 缺失 → `logging.warning` + 亲和度特征置零（**静默降级**，见 §6） |
| 区划与种子 | 内部数据 | `data/areas/`、`data/gov_suffix_seed.csv`、`data/suffix_seed.csv` | CSV/UTF-8 | 词典构建 | 缺失 → 构建失败；运行时 bare 注入缺失 |
| eval 切分 | 本仓 `v3/make_group_split.py --install` | `data/eval_split_{train,val,test}.csv`（不入 git） | CSV **UTF-8 无 BOM**，列 `text,label,source` | 训练/评测 | 缺失 → 对应评估命令报错 |
| 训练池与特征 | 本仓训练链 | `data/v3_train_pool.csv`、`output/v3_feat/*.csv`（不入 git） | CSV UTF-8 | 重训 | 缺失 → `v3/train.py` 报错 |
| brand 训练语料 | 本仓 stats 中间产物 | `dicts/iter_v1.5.0/org_d2_freqs_v1.5.0.csv`（不入 git，可再生） | CSV | 词典迭代 | 缺失 → brand 重训失败，运行时用现有 pkl |

**只读声明**：对上表路径只读；上游要改列/编码 → 先发 `docs/requests/` 工单，不在本仓改上游文件。

**输入校验**：词典 pkl 缺失 → `FileNotFoundError`（fail-fast，`v3/engine/configs.py`）；模型特征维度与 `FEATURE_NAMES` 不符 → 拒绝加载；CSV 缺失 → 告警降级（§6）。

## 2. 谁读我（本仓的输出）

| 消费方 | 消费内容 | 入口 | 格式与版本 | 兼容承诺 | 通知方式 |
|---|---|---|---|---|---|
| `name_novel`（下游，registry 待登记 W3-1） | 四词典 pickle | `dicts/{loc,org,poi,brand}_vX.Y.Z.pkl` | Python pickle；结构见 §3 | 见 §5（stable） | 发版前工单 + 双仓 CHANGELOG |
| 下游/平台 | 分类与段结果 | HTTP `POST /classify`、`POST /classify_batch` | JSON，schema v1 | stable | 同上 |
| 内部评测/审计 | 报告与指标 | `output/*.md`、`output/*.json` | Markdown/JSON，**experimental** | 不承诺 | CHANGELOG |
| 审计/复现 | 产物哈希 | `dicts/MANIFEST.json`、`dicts/SHA256SUMS`、`models/SHA256SUMS` | JSON/文本，schema `1.0` | stable（只追加） | 同批提交 |

**产物清单**：

| 产物 | 路径 | 生成命令 | 可重建 | 入 git |
|---|---|---|---|---|
| 四词典 | `dicts/{loc,org,poi,brand}_vX.Y.Z.pkl` | 见 [docs/architecture.md](./docs/architecture.md) §2.2 | 是（需语料） | 是（存量，外置待 GIT-06 批准） |
| 词典证据 | `dicts/*_prune_*.json`、`dicts/v1.4.1_patch_log.json` | 剪枝/补丁链 | 是 | 是 |
| 分类模型 | `models/clf_v3.pkl` + `models/manifest_v3.json` | `python3 v3/train.py ...`（manifest.generator.command） | 是（需 final_train7） | 是 |
| 模型归档 | `models/clf_v3_baseline_*.pkl`、`clf_v3_compact.pkl` | 历史训练 | 否（脚本在库，数据快照部分缺失） | 是 |
| 哈希清单 | §2 审计行 | `python3 scripts/gen_artifact_manifests.py --write` | 是 | 是 |

## 3. 不变量

| ID | 不变量 | 违反后果 | 验证方式 |
|---|---|---|---|
| INV-1 | 词典文件名 `{loc,org,poi,brand}_vMAJOR.MINOR.PATCH.pkl`；四词典版本号相同，且 = `core/config.py VERSION`（当前 `v1.5.0`） | 加载错版本/下游取错文件 | `bash scripts/check.sh`（版本项）+ `ls dicts/*_v1.5.0.pkl` |
| INV-2 | `org`/`poi` pkl 顶层键恰为 `d1_freqs,d3_freqs,d4_freqs`（`dict[str,int]`）；`brand` 为 `bigram_counts,unigram_counts,total_bigrams,smoothing` | 下游解包失败 | `python3 -c "import pickle;print(sorted(pickle.load(open('dicts/org_v1.5.0.pkl','rb'))))"` |
| INV-3 | `loc` pkl 顶层键为 `core.types.SegType` 枚举（12 类）→ `dict[str,int]`；**枚举实例由本仓 `core/types.py` 定义**，下游直接 unpickle 需等价枚举类 | 下游 `UnpicklingError` | 同上；跨仓读取建议按 `SegType.value` 处理或改 JSON 导出 |
| INV-4 | 模型 manifest `n_features` = `len(FEATURE_NAMES)` = 78；启动时 schema 校验不一致即拒绝加载 | 静默错预测 | `python3 -c "from v3.features import FEATURE_NAMES;print(len(FEATURE_NAMES))"` |
| INV-5 | `classify` 非空输入的返回必含 `text,category,confidence,proba,best,all`；`category ∈ {ORG,POI,ADDR,UNKNOWN}`；`confidence ∈ [0,1]`，4 位小数 | 消费方解析失败 | `python3 -m unittest tests.test_v3 -q` |
| INV-6 | 空/空白输入返回 `{text:"",category:"UNKNOWN",confidence:1.0,best:null,all:null}`，**不含 `proba` 字段**（已知 schema 不一致，见 §6；消费方须容忍缺字段） | 消费方 `KeyError` | `python3 -c "from v3.infer import V3Classifier;print(V3Classifier().classify(''))"` |
| INV-7 | 同一输入重复调用结果一致（推理无随机性；模型固定 seed42） | 无法复现 | 连续两次 CLI 输出 diff |
| INV-8 | 产物 sha256 与 `SHA256SUMS` 一致；清单集合 = `git ls-files dicts`（减清单自身）| 下游拿到损坏文件 | `python3 scripts/gen_artifact_manifests.py --check` |
| INV-9 | `GET /health` 必含 `version,dict_version,model_tag,uptime` | 探活失败 | `bash scripts/check.sh`（不启动服务时以单测覆盖） |

## 4. 格式版本

| 项 | 值 | 说明 |
|---|---|---|
| 文件编码 | UTF-8 | SQL 三表带 BOM（`utf-8-sig` 读）；eval split 无 BOM；写入统一无 BOM |
| 时区 | `Asia/Shanghai`（naive） | manifest `timestamp` 为本地时间 `YYYY-MM-DD HH:MM:SS`，不带时区 |
| 单位 | 无 | 输出为类别/置信度，无数值单位 |
| 坐标系 | 无 | 不做坐标转换；输入只有文本 |

| 对象 | 格式版本 | 版本字段位置 | 当前版本 | 升级规则 |
|---|---|---|---|---|
| HTTP 响应 | `v1` | 无 `schema_version` 字段（按本文 §7.1 字段表判定） | v1 | 新增字段=兼容；删改/改语义=不兼容 |
| 词典 pkl | `vMAJOR.MINOR.PATCH` | 文件名 | `v1.5.0` | 四词典同升；新版本=新文件，旧版保留 |
| 模型 manifest | `1.0` | `schema` 字段 | `1.0` | 新增字段=兼容 |
| 哈希清单 | `1.0` | `dicts/MANIFEST.json` 的 `schema` 字段 | `1.0` | 只追加字段 |

**版本规则**：格式版本与代码版本解耦；`v1` 内的兼容变更不得让消费方改代码；不兼容变更必须升主版本 + 保留旧版至少 1 个下游发布周期。

## 5. 兼容承诺

- **stable（下游可依赖）**：四词典文件名与 pkl 结构（INV-1/2/3）、`models/clf_v3.pkl` 推理 API、HTTP `/classify`/`/classify_batch`/`/health` 字段、`SHA256SUMS` 清单。
- **experimental（不承诺）**：`output/*` 评估产物、`dicts/*_prune_*.json` 证据、`best/all` 段视图的细化字段（新增/调整不视为破坏）。
- **internal（不跨仓）**：`v3/`、`core/`、`tools/` 内部函数与数据结构。
- **向后兼容**：新增字段/枚举、新增词典版本文件、放宽校验 → 允许，CHANGELOG 标"兼容"。
- **不兼容**：删除/改名/改语义（含 `confidence` 含义、`category` 映射、pkl 键名）、收紧校验 → 必须：升格式主版本 + 发 `docs/requests/` 工单 + 通知全部消费方 + 先加后删双写期（≥14 天或 1 个下游发布周期，二进制产物按 API-06 用"下游 gate 重跑 + 1 个发布周期"替代）。
- **弃用**：旧词典版本不删除（v1.1.x 兜底、v1.2.x v2 baseline 为红线）；模型旧版归档保留；删除前全仓 grep 确认无消费方。
- **版本指针**：代码版本唯一源 `VERSION`（VER-01，无 `v`）；产物版本见 §4；两者不一致时以 §4 产物版本为准。

## 6. 失败模式

| 失败场景 | 检测方式 | 对外表现 | 降级/补偿 | 负责方 |
|---|---|---|---|---|
| 词典 pkl 缺失 | 引擎构建时 `os.path.exists` | `FileNotFoundError`，进程退出非 0 | 恢复对应版本 pkl；不要静默换版本 | 本仓/部署 |
| SQL 三表缺失 | 启动/首访读文件 | `logging.warning` + 亲和度/d4/suffix 特征置零（**静默降级**，指标会偏移） | 恢复 `data/`；CI 用 `scripts/check.sh` 不覆盖此路径 | 本仓/运维 |
| brand 模型缺失/损坏 | 加载异常 | warning + `brand_score` 退 0.5；损坏抛 `ValueError` | 恢复 pkl | 本仓 |
| 模型特征 schema 不符 | 启动校验 `FEATURE_NAMES` | 拒绝加载（异常） | 用匹配的模型/特征版本 | 本仓 |
| 服务未就绪 | `_clf is None` | HTTP **503** `classifier not ready` | 客户端退避重试 | 消费方 |
| 超长文本/超批量 | pydantic 校验（1024 字/条、2048 条） | HTTP **422** | 客户端截断/分批 | 消费方 |
| 空文本 | 无 | 200 + INV-6 特例（无 `proba`） | 消费方容忍缺字段 | 双方 |
| 产物被篡改/损坏 | `--check`/`shasum -c` | 校验非 0 | 按 `SHA256SUMS` 重新取回 | 本仓/下游 |
| 并发共享状态 | 单测并发回归 | 无（已修 #31） | — | 本仓 |

**错误约定**：CLI 退出码 `0` 成功 / `2` 参数或文件错误；HTTP `200` 成功 / `422` 校验失败 / `503` 未就绪 / `404` 未知路径。日志走 stderr（CLI）或标准 logging（serve）。

### 6.1 超时、重试与幂等

| 项 | 值 | 说明 |
|---|---|---|
| 超时阈值 | 客户端建议 5s/请求；批量 ≤2048 条 | 服务端无外部网络调用，延迟由模型推理决定（v4.2.2 单条 1.41ms 本机 median） |
| 重试策略 | 允许重试（幂等只读）；建议 3 次、退避 1/2/4s | 503 时重试；422 不重试 |
| 幂等键 | 无（文本即输入） | 重复调用不产生副作用 |
| 断点续跑 | 不适用 | 无长任务 |
| 鉴权/限流 | **未内置**（部署在可信内网；如需公网必须前置网关） | 现状如实披露，不作兼容承诺 |

## 7. 样例

**输入样例**：`深圳市南山区华为技术有限公司`（公开企业名，无个人信息）。

**HTTP 调用**：

```bash
curl -s -X POST http://127.0.0.1:8000/classify \
  -H 'Content-Type: application/json' \
  -d '{"text":"深圳市南山区华为技术有限公司"}'
```

**输出样例**（200，字段按实际响应截断）：

```json
{
  "text": "深圳市南山区华为技术有限公司",
  "category": "ORG",
  "confidence": 0.978,
  "proba": {
    "ORG": 0.9776,
    "POI": 0.0206,
    "ADDR": 0.0018,
    "UNKNOWN": 0.0
  },
  "best": {
    "original": "深圳市南山区华为技术有限公司",
    "segments": [
      {
        "text": "深圳市南山区",
        "type": "DISTRICT",
        "poi_type": null,
        "confidence": 0.6667
      },
      {
        "text": "华为",
        "type": "BRAND",
        "poi_type": null,
        "confidence": 0.303
      },
      {
        "text": "技术",
        "type": "INDUSTRY",
        "poi_type": null,
        "confidence": 0.5556
      },
      {
        "text": "有限公司",
        "type": "ORG_SUFFIX",
        "poi_type": "商业",
        "confidence": 0.6667
      }
    ]
  },
  "all": {
    "loc": {
      "original": "深圳市南山区华为技术有限公司",
      "segments": [
        {
          "text": "深圳市",
          "type": "CITY",
          "poi_type": null,
          "confidence": 0.4
        },
        {
          "text": "南山区",
          "type": "DISTRICT",
          "poi_type": null,
          "confidence": 0.6667
        },
        {
          "text": "华为技术有限公司",
          "type": "POI",
          "poi_type": "商业",
          "confidence": 0.125
        }
      ]
    },
    "org": {
      "original": "深圳市南山区华为技术有限公司",
      "segments": [
        {
          "text": "深圳市南山区",
          "type": "DISTRICT",
          "poi_type": null,
          "confidence": 0.6667
        },
        {
          "text": "华为",
          "type": "BRAND",
          "poi_type": null,
          "confidence": 0.303
        },
        {
          "text": "技术",
          "type": "INDUSTRY",
          "poi_type": null,
          "confidence": 0.5556
        },
        {
          "text": "有限公司",
          "type": "ORG_SUFFIX",
          "poi_type": "商业",
          "confidence": 0.6667
        }
      ]
    },
    "poi": null
  }
}
```

**最小消费示例**：

```python
from v3.infer import V3Classifier          # 本仓进程内（Python API）
r = V3Classifier().classify("深圳市南山区华为技术有限公司")
assert r["category"] == "ORG"

# 下游直接读词典（文件契约，不 import 本仓代码）
import pickle
org = pickle.load(open("dicts/org_v1.5.0.pkl", "rb"))
assert sorted(org) == ["d1_freqs", "d3_freqs", "d4_freqs"]
```

**哈希校验**：`shasum -a 256 -c dicts/SHA256SUMS`、`models/SHA256SUMS`。

### 7.1 响应字段 schema（HTTP `/classify`、`/classify_batch` 元素、CLI `run.py classify`）

| 字段 | 类型 | 允许空 | 枚举/范围 | 示例 | 语义 |
|---|---|---|---|---|---|
| `text` | string | 否 | — | `深圳市南山区华为技术有限公司` | 去首尾空白后的输入 |
| `category` | string | 否 | `ORG` / `POI` / `ADDR` / `UNKNOWN` | `ORG` | 最终类别 |
| `confidence` | number | 否 | [0,1]，4 位小数 | `0.978` | 校准后置信度 |
| `proba` | object | **空输入时缺字段** | 4 类各 [0,1] | `{"ORG":0.978,…}` | 类别概率（未乘乘数） |
| `best` | object/null | 是 | — | 见样例 | 最终类别对应的段视图 |
| `best.original` | string | 否 | — | 输入原文 | — |
| `best.segments[]` | array | 否 | — | — | 段序列 |
| `segments[].text` | string | 否 | — | `华为` | 段文本 |
| `segments[].type` | string | 否 | 段类型枚举（见 README 段类型表） | `BRAND` | 段类型 |
| `segments[].poi_type` | string/null | 是 | — | `商业` | POI 子类 |
| `segments[].confidence` | number | 否 | [0,1] | `0.303` | 段置信度 |
| `all` | object/null | 是 | `loc`/`org`/`poi` | — | 三体系段视图；`poi` 可为 null |

### 7.2 二进制/模型产物

| 项 | 值 |
|---|---|
| 文件名规则 | 词典 `{loc,org,poi,brand}_vX.Y.Z.pkl`；模型 `clf_v3.pkl` + `manifest_v3.json`；归档 `clf_v3_baseline_*.pkl` |
| 内容标识 | `sha256`（见 `dicts/SHA256SUMS`、`models/SHA256SUMS`、`manifest.sha256`） |
| 行数/大小上限 | 词典最大 30.6MB/文件；模型 14.3MB；单文件 >50MB 禁止入库（GIT-02） |
| 校验命令 | `python3 scripts/gen_artifact_manifests.py --check` |

## 8. 变更记录

| 版本 | 日期 | 变更 | 类型 | 工单/REQ | 消费方签收 |
|---|---|---|---|---|---|
| v1.0 | 2026-12-01 | 首版：入向数据表、四词典/模型/HTTP/CLI 出向契约、9 条不变量、失败模式与样例（M-P2-4） | 新增 | W1 派发单 M-P2-4 | 待下游（name_novel）签收 |

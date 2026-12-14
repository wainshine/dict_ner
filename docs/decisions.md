# 决策与踩坑全录（decisions）

> 文档ID：dict_ner-DEC-001｜状态：生效 v1.0｜归属：主会话｜生效：2026-12-01｜上游依据：[HANDOVER](../HANDOVER.md)、[architecture](./architecture.md)

> 定位：不可逆或高代价取舍（ADR 式表）+ 踩坑全录。原 `audit/HANDOVER.md` 的「已知遗留与决策记录」「踩过的坑」两节原文迁入（W1 M-P1-1 拆分），事实未改。
> 新决策先写 [HANDOVER](../HANDOVER.md) §3.1，定案后归档到本节；新坑先写 HANDOVER §3.2，重复出现再升级为规则/脚本。

## 1. 已知遗留与决策记录

| 事项 | 决策 | 理由 |
|------|------|------|
| v1 前身项目四模型路线 (yiname/poi, 2026-07 迁移 dict_ner 前, 交接文档已随目录删除) | **全部废弃** | BERT token 分类两次失败 (需人工标注, 没有); CRF 学规则伪标签无法超越规则; 边界逻辑回归 +0.4 分不显著; 无监督字符 bigram 转移 -2.5 分不如规则 → 确立"DP+词典自演化+GBDT"主路线; 其遗留待办"d2 品牌 bigram 模型"已在 dict_ner 完成 (brand train_from_d2_csv) |
| 裸名歧义残留 (幸福/鑫源类中部位品牌词) | 暂缓, 分类器兜底 | 真镇名 vs 品牌词, 位置证据不可分; v4.1.0 seq_anomaly 量化: org 6.8%/poi 4.2%/loc 12.3% (段级), 分类指标不受影响; 修复候选 (尾部 bare 约束钩子) 留档 output/v4_seq_anomaly.md |
| demote_bare_admin 段美化钩子 | **回退 (v4.1.0)** | 行政后置降级钩子段级效果显著 (org R2 -71%, low_freq_seq 4.4%→3.5%) 但分类器特征漂移: 不重训 -1.5pt / 重训 val 0.9047<0.9091。**段美观与分类指标不可兼得——组织段的行政信息被分类器有效利用 (分公司城市名等)。三次修复实验 (A一期/二期/demote) 同结论: val 门禁是硬约束, 段级问题分类器兜底的架构是有效的** |
| 结构 badcase 清洗 (seq 单例/≥13段) | **不采纳 (v4.1.0)** | 训练池 1.21% (32,633 条) 结构可疑行剔除重训: val 0.9086<0.9091, test 持平 0.9092 → 结构噪声对分类器无可见收益 (GBDT 鲁棒 + CL 已洗标签)。badcase 清单留档 output/v4_train_badcase.csv 可用作切分质量审计样本源 |
| R2 转移代价学习 | 回退 | D0 调研确认全文本金标准不存在 (audit/v4.0_d0_findings.md) |
| LOC 村委会复合词 (VILLAGE 25.4万) | **保留** | 地址语境中"XX村委会"指地点; ORG 语境才是机构 (v1.4.2 已删 ORG 侧) |
| org_company 5200万 | 仅作评测集 | 用户决策, 不并入 org stats |
| 室内设施/公交线 | = UNKNOWN | 非独立实体定义 (用户决策) |
| gaode_roads.csv 101万行 | merge 时 freq≥10 过滤 | 对齐 47万传承; 该文件是 v2.2.x 以 freq≥3 重生成 |
| 评测集标签噪声 ~13% | 程序清洗 + clean 子集双指标, 不人工修 | 用户决策 |
| v1.6 自举 (v3.9.0 判断) | 不做 → v4.1.0 实际验证回退 | 已收敛；v4.1.0 全链验证 val 0.9056 未过门禁，正式关闭（见下行） |
| POI 召回攻坚 D1-A 增强重训 | **回退** | 24K 真错误模式 POI 样本增强 (v3/augment_poi.py → final_train4) 重训后 val macro-F1 持平 (0.9050 vs 0.9052), 但 12 条真错误点查 0 翻转——残存误判是特征驱动 (专名含地名→geo_cov 抬升 + eval 标签 寺/景区→ADDR 倒挂), 非标签量不足。baseline 不换 (v4.0.2)；artifacts clf_v3_poi.pkl 已于 v4.1.0 磁盘治理删除（见 [architecture](./architecture.md) §4.3） |
| A 二期强 POI 后缀特征 | **回退** | d4_strong_poi/poi_d4_strong_poi 特征 (80维) 重训: val 0.9035 < 0.9052 未过门禁 + 0/12 翻转。eval 标签在后缀上倒挂, 加显式特征反而撞 test 噪声。features.py 回滚 78 维 (v4.0.3) |
| macro-F1 提升路径 | 评测集标签治理, 非模型调参 | P2 逐类诊断: 四大迁移类 87% 是标签噪声+体系边界; 含噪口径可修复空间仅 ~1-2pt (v4_f1_error_audit.md) |
| eval 标签治理 | **采纳 (v4.0.4)** | 两条错误映射修正 (tencent休闲娱乐→POI; gaode风景名胜点位后缀→POI), 三 split 1,846 条 + pool 13,126 条, `.bak_v1` 备份; 重训 val +0.0037 过门禁, baseline 更换 (旧模型归档 clf_v3_baseline_v39.pkl) |
| eval split 文本泄漏 (v4.2.0 审计) | **采纳分组切分** | 旧切分 test 9.49%/val 9.83% 行文本在 train 出现; `StratifiedGroupKFold(5, group=text, seed=42)` 后 train/val/test 文本重叠 0; 重训 clean test macro-F1 0.9035 (旧含泄漏 0.9092); 旧模型归档 `clf_v3_baseline_v42.pkl` |
| 校准集 in-sample (v4.2.0) | **采纳 held-out calib** | 旧 `train_feats` 100% 在 final_train6 内; v4.2.0 划出 `calib_feats` 23,609 行 (与 train 文本重叠 0) 做 isotonic; ECE val 0.0253 / test 0.0215。v4.2.2 复核: held-out 仍是生产默认; cross-fit 可把 calib 并回训练, 但 OOF/全量分数尺度不一致使 ECE 变差 (0.0325/0.0332), 暂不转正 |
| 三代审计「重训真实回退」结论 (v4.2.2) | **成立: ~0.35~0.4pt** | 4 seeds 42-45 同一 final7/calib: 诚实子集均值 vs 旧 -0.0033 (val) / -0.0039 (test); seed42 -0.0047/-0.0043 (接近均值), seed43 -0.0005/-0.0017 (4 个 seed 最高值)。v4.2.1 挑 seed43 宣称「回退不成立」是 winner's curse, v4.2.2 已回退 seed42; cross-fit 可收回 ~0.3pt 但 ECE 0.0325, 暂不转正。详见 audit/audit_v422_self_audit.md |
| eval 集重建注意 | splits 无 type_orig 列 | type_orig 只在 eval_set.csv/feats CSV; 关联用 text join; UNKNOWN 扩充行 (室内设施) 不在 eval_set, join 会 miss ~7K 属正常 |
| 标签治理二轮 | **不动 (v4.0.5)** | gaode商务住宅/tencent建筑房产→ADDR 样本审查正确 (小区/楼栋); 公司企业→ORG 个体户残留无 t2 可分, 属体系边界。eval 标签治理收敛 |
| v1.6.0 词典自举 | **回退留档 (v4.1.0)** | 推翻 v3.9.0 不做决策执行全链验证: stats 重切→bake→四词典产出; seg_quality 持平但 seg_compare org BRAND 碎化 (+6.5K/20万); 重训 val 0.9056 < 0.9091 未过门禁 → 生产保持 v1.5.0。**结论: v3.9.0 收敛判断正确, 自举正式关闭**。artifacts: dicts/*v1.6.0.pkl 留存作证伪留档；clf_v3_v160.pkl 与 iter_v1.6.0/ 已于 v4.1.0 清理（见 [architecture](./architecture.md) §4.3） |
| POI 纯净召回口径 | 分层化 | **59.3%** = 与地图源标注一致率; 真边界 (机关/交叉口/楼栋门牌/自然地名) 剔除后有效召回 **86.8~88.5%** (v4.2.0 clean 模型复跑, v4_poi_recall_audit.md) |
| 推理/工具词典版本默认值 (2026-12-13) | **改取 `core.config.VERSION`** | 词典升版后 `V3Pipeline`/`BrandModel`/挖掘工具仍写死 v1.5.0，主路径会静默停在旧词典；默认值集中到配置，`tests/test_v3_pipeline.py` 在既有用例内断言 recognize/recognize_segments/extract 一致 |
| 引擎门禁判定 (2026-12-13) | **逐体系差异率 <0.5% 判 PASS，退出码同标准** | 旧版打印 PASS 但 `total diff>0` 退出 1，门禁不可判读；`--max-diff-rate 0` 保留零差异模式 |
| 系统版本唯一源 (2026-12-13) | **`SYSTEM_VERSION` 导入时由根 `VERSION` 派生** | 删硬编码副本，落实 VER-01；缺文件/空文件 fail-fast，不静默兜底 |
| 词典 stats 启动器 (2026-12-13) | **`DICT_VERSION` 必填** | 默认回退 `core.config.VERSION` 会把统计写进现役 `iter_v1.5.0/`，污染当前版本中间产物 |
| README 超 200 行收敛 (2026-12-14 review-1214) | **README 只留门面；重建/评估/迭代/版本明细归位 docs/ 与 CHANGELOG** | DOC-03 要求超 200 行外链 docs/；README 原有重建流程、评估体系、迭代工作流重复 architecture §4/§5，版本记录表重复 CHANGELOG（META-05 多址记载）；收敛后 316→188 行 |

## 2. 踩过的坑

**v1 时代**：
- **#1 macOS spawn 模式**: Pool 子进程必须独立 .py + `__name__` 包裹, 最稳方案是 bash `&` 16 进程后台
- **#2 d444 temp 字段**: 不是质量分, 是 SQL 处理阶段标记, 不要用来过滤
- **#3 体系循环**: loc/org/poi 三个系统的后缀词典各自演化, 互不混用
- **#4 d111 注入**: 只能 fallback 时用, POI 用 dict_name 独立加载后必须跳过
- **#5 POI dict_name vs version**: poi_chunk_stats.py 必须传 dict_name 而非 version, 否则加载 org 词典
- **#6 suffix_segments_sql.csv 无法区分 ORG/POI**: org_ratio 衡量语料出现频率而非实体类型
- **#7 道路名复合名**: "药王路与香山路"需拆分统计
- **#8 单字符后缀缺失**: "店""馆"不在 SQL CSV (d4 要求 len≥2), 需手动补入
- **#9 csv.field_size_limit**: 3 个 Gaode 文件超默认限制, 需设 100MB
- **#10 Gaode 单文件 type 分布偏移**: 不能按文件均分采样, 需先扫描全量 type 分布再按比例采样

**v2 时代**：
- **#11 d4∉SQL CSV → POI 规则**: "XX黄河路店"中"店"不在 SQL CSV → 地址信息嵌入名称 → 一定 POI
- **#12 addr_affinity 的 loc_ratio 不能作 addr_score 基础分**: 短地址前缀在 org 语料高频 ("深圳市" loc_ratio=0.00), 只能 boost
- **#13 gov seed 注入用 max 而非 not in**: 13 个已有但低频的 gov 后缀需提升到 50000

**v3 时代**：
- **#14 sklearn HistGBDT 单条预测极慢**: 2000 树逐树 Python 调用 (~0.7ms×2000), 批量也按树计; 解法是 fast_predict.py 编译化。**节点值已含 learning_rate, 勿重复乘**
- **#15 树遍历叶掩码**: 提前到叶子的行继续循环会被 left/right=0 弹回根节点
- **#16 eval split 追加 UNKNOWN 后**: split 文件已含新增行, 特征文件再追加会重复计数
- **#17 `open(p,'w').write(open(p).read())`**: 先截断后读取 → 文件清空 (config.py 中招, git 恢复)
- **#18 F2 误杀回补范围**: 初版未限"仅 loc>org 误杀"导致 2,051 条过度回补, 必须 loc>org 且 org≥5000 且 ratio<15
- **#19 F3 数字清理白名单**: 4S店/2元店/1号店是合法后缀, 不能一刀切
- **#20 多进程 + OpenMP 过订阅**: 16 进程 × numpy 多线程互相拖慢 (47min 假象), 测量延迟前先杀干净后台 worker
- **#21 bare 注入 vs d4 的 Trie 碰撞**: 5000-freq 裸名 TOWN 按行政优先级压掉 47 万 freq 的 d4 POI — bare 注入必须跳过 d4 词
- **#22 聚合器 d4 质量规则误杀复合后缀**: 广场/商场 loc>org 被杀 → "广/商"裸奔碎片, 需白名单回补

**v4 时代**：
- **#23 迁移后的 import 漏检**: grep 只查了 `from loc./org./pipeline` 形态, 漏了 `from tools.eval_classify import` (被迁文件中的共享函数) — v3/train.py 重训时才炸。教训: 迁移后验收必须包含"全仓 py 文件 import 可解析性"检查, 不能只跑 tests (tests 不覆盖 train.py)
- **#24 train.py 会覆盖 val_pred.csv**: 实验性重训 (--model 指向新文件) 也会覆盖 output/v3_feat/val_pred.csv, baseline 产物需事后用 baseline 模型重算恢复。**Batch 0 已参数化**: 仅基线模型默认写, 实验模型需显式 `--val-pred`
- **#25 POI 增强重训不翻转的原因**: 真错误是特征驱动 (geo_cov/d4 后缀倾向), 不是标签量不足; 0.9% 占比的增强样本推不动特征信号; 且 eval 标签本身倒挂 (寺 190 ADDR:52 POI)
- **#26 fast_predict 逐树遍历才是真瓶颈**: v3.8.0 编译化后单条仍 50ms——逐树循环本身 (2000 树 × 25 次 numpy 小数组调用) 占 98%; 树间批量化 ((n×T) 同步遍历, padding 统一节点数) 后 2.1ms。教训: numpy 小数组调用开销 ~3µs/次, 循环 5 万次比纯 Python 还慢
- **#27 实验重训必护 val_pred.csv**: train.py 无条件覆盖 output/v3_feat/val_pred.csv; A 一期/二期两次踩中, 均用 baseline 模型重算恢复 (v3/train.py 见踩坑 #24 同类; Batch 0 已代码防护)
- **#28 引擎改动必须同步重训验证**: demote 钩子只改段类型, 不重训直接 -1.5pt (特征分布漂移)——任何引擎/段行为变更, 评估必须走"重算特征+重训+val 门禁"全链, 不能拿旧模型测新特征下结论也不能拿新特征配旧模型上线
- **#29 bare 碰撞词不一定是 bare 注入**: 低频排行榜显示惠民/石屏/古城等碰撞词是真实区县名 (d1 真实词频), freq==5000 注入标记识别不到; 位置 (非头部/行政后置) 才是可靠判据——但位置判据又误伤分公司城市名 (见决策记录 demote 回退)
- **#30 多址记载的数字刷新时漏改**: ECE 0.0129→0.0149 (v4.0.4) 与 POI 有效召回 84.0~85.8%→85.5~87.3% (v4.0.5) 刷新时只改了 README/HANDOVER §0, 漏了架构文档 §1.4/§4.1/§6, 同文档自相矛盾直到 v4.1.2 审计发现。教训: 同一事实尽量单一出处 (一处记载+他处引用); 必须多址记载时在发版 checklist 列出全部位置
- **#31 有状态 FeatureExtractor 在 serve 线程池并发串扰 (Batch 0 修复)**: `extract()` 把三体系结果写入实例字段 `last_results`, FastAPI 同步端点在线程池并发执行时, `classify` 读到其他请求的段结果——实测 4800 次并发 91.4% 的 `best` 错乱 (category/proba 不受影响)。修复: `extract_with_results()` 返回局部结果, 分类器不再读共享字段; 新增并发回归测试。教训: 单例推理对象不得持有跨请求可变状态
- **#32 eval split 同文本跨集泄漏 (v4.2.0 修复)**: 旧 eval 切分按行随机, 同一文本可同时落 train/test; 实测 test 9.49%/val 9.83% 行文本在 train 出现, 旧 0.9092 因此虚高。修复: `StratifiedGroupKFold(5, group=text, seed=42)` 分组切分, 三集文本重叠 0; 重训后 clean test 0.9035。**旧/新口径不可直接比较**, 旧模型在新 group test 上 0.9181 仍属泄漏虚高
- **#33 校准集 in-sample (v4.2.0 修复)**: 旧 `train.py --calib-set train_feats` 的 115,537 行全部在 final_train6 内, isotonic 实际在训练样本上拟合。v4.2.0 划出 held-out `calib_feats` (23,609 行, 与 train 文本重叠 0), ECE val 0.0253 / test 0.0215。教训: 校准集必须与 fit 集按文本隔离
- **#34 训练/重任务满核 (v4.2.0 教训)**: sklearn HistGBDT 默认 OpenMP 吃满所有核 (实测 2800% CPU), 影响同机其他工作。约束: **≤10 计算线程、≤24 核**, 训练用 `OMP_NUM_THREADS=10` + `nice`; 特征预计算 16 进程 × 单线程 (≤16 核)。
- **#35 manifest 覆盖 (v4.2.0 外部审计修复)**: 旧 `--manifest` 默认恒为 `models/manifest_v3.json`, 实验模型 `--model models/exp.pkl` 会覆盖基线血缘/调参指标。现默认按 model 路径推导 (`manifest_<stem>.json`), 基线 model 才写 `manifest_v3.json`。
- **#36 分组切分/训练集构建不可复现 (v4.2.0 外部审计修复)**: 首版 group split 与 final_train7 由一次性脚本生成, 仓库无 `StratifiedGroupKFold` 引用; 已补 `v3/make_group_split.py` + `v3/build_train7.py`, 实测复现 2,629,943 行/calib 23,609/文本重叠 0。
- **#37 蓄水池采样错误 (v4.2.0 外部审计修复)**: `sample_pool` 满池后 `randint(0, len-1)` 恒替换, 严重偏向扫描尾部; `sample_unknown` 同理。已改标准蓄水池; **当前 data/v3_train_pool.csv (270万) 仍是旧实现产物, 原始语料已删, 偏差不可回溯**, 仅影响历史训练分布。
- **#38 懒加载并发/默认版本陈旧 (v4.2.0 外部审计修复)**: `CsvIndex` 三表无锁, 4 线程首访重复加载 addr 4 次 (~4.2s/次); 已双检锁 + serve lifespan 预热。`build_*_engine()` 默认 v1.3.0 导致 gate 口径与文档不符; 现默认取 `core.config.VERSION` (v1.5.0), 20K diff 更新为 loc 1976/org 4249/poi 2783。
- **#40 单 seed 对比 + 挑 seed 的双重陷阱 (v4.2.1/v4.2.2)**: 4 seeds 42-45 同一 final7/calib: val 0.9052~0.9082, test 0.9032~0.9053, 诚实子集 test 0.8972~0.9005。seed42 接近均值 (诚实 -0.0043 vs 均值 -0.0039), seed43 是最高值 (诚实 -0.0017)。v4.2.1 从 2 个 seed 里挑 seed43, 再用 test「确认」, 是 winner's curse; v4.2.2 回退固定 seed42。教训: 固定 seed 或 ≥3 seeds 均值/区间; **禁止挑 val 最高的 seed 再用 test 确认**; `honest_gate` 只用于固定 seed 候选; 单次训练差异在 seed 范围内只报「不确定」。
- **#41 OOF 校准与全量模型分数尺度不一致 (v4.2.1)**: cross-fit 用 K=5 折 (80% 数据) OOF 拟合 isotonic, 最终模型在全量数据上重训、分数更 sharp → 校准概率尺度偏移; val tuned 0.9100 但 argmax (无乘数) 仅 0.8720, ECE 0.0325/0.0332。temperature 只能部分缓解 (0.0258/0.0251)。教训: OOF 校准的 fold 模型与最终模型容量/数据量不一致时, 需 quantile alignment 或直接用 fold ensemble; 不能只看 tuned macro-F1。
- **#39 CLI 冷启动 ~9-12s (v4.2.0 已知限制)**: `run.py classify` 需加载 loc 词典 3.3s + org/poi 引擎 + addr 表 2.8-4.2s + 模型; 已做 bare/sql suffix lru 缓存、CsvIndex csv.reader 解析、serve lifespan 预热, CLI 实测 9.2~11.5s (缓存/环境相关)。彻底优化需引擎 pickle/trie 快照或常驻进程, 留待后续。
- **#42 词典版本默认值写死 (2026-12-13 review-1213)**: `V3Pipeline` 默认 `loc_v1.5.0`/`org_version="v1.5.0"`、`BrandModel` 默认 `v1.1.1`、`v3/lowfreq_mine.py`/`seq_anomaly.py`/`struct_badcase.py` 写死 v1.5.0; 词典一升版, 推理/挖掘主路径仍停在旧词典且原有测试不报。教训: 版本默认值只认 `core.config.VERSION`, 新增工具禁止写死目标词典版本; 改动后用 `tests/test_v3_pipeline.py` 的 recognize/recognize_segments/extract 三方一致断言兜底。
- **#43 文档修复只改一处声称 (2026-12-14 review-1214)**: review-1213 收尾已把 `docs/artifacts.md` §5 外置步骤 4 与 CHANGELOG 更新为"`models/*.pkl` 忽略规则已补、DAT-02 清零", 但同一文件的 §6 残留项 5 仍写"check_drift 仍报 1 项 DAT-02、不擅自加忽略", 自相矛盾一轮后才被 review-1214 抓到。教训: 同一事实多处记载时, 修完必须全文 grep 旧声称（如 `grep -rn "DAT-02\|仍报" docs/`）并列出受影响位置清单; 状态类句子以脚本实测输出为准。

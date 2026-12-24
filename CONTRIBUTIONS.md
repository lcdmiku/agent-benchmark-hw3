# 团队贡献记录

按 [逐题进度表](reviews/tracker.csv)、Git 提交和独立审核表登记。七人共提交 50 题，每人负责本人题目的基线及相关修订。表中“审核”按被审核题目去重，同一题多轮复核只计一次。方向编号对应原分工，050 另列为补题，在元数据中归入 D5。

|成员及仓库标识|出题与基线|独立审核|可核实的其他工作及证据|
|---|---|---|---|
|D1 · 崔恒铭（CHM20060410）|001–007，7 题|D2 008–014，7 题|修订 CSV 解析、缺失输入及 002 行序检查，保留两轮运行。[出题与修订](https://github.com/lcdmiku/agent-benchmark-hw3/pull/8) · [审核](https://github.com/lcdmiku/agent-benchmark-hw3/pull/12)|
|D2 · 张祎卓（zyz135）|008–014，7 题|D3 015–021，7 题|记录 011 两阶段账本相同的情况，复核 018、020。[出题](https://github.com/lcdmiku/agent-benchmark-hw3/pull/3) · [基线](https://github.com/lcdmiku/agent-benchmark-hw3/pull/6) · [首审](https://github.com/lcdmiku/agent-benchmark-hw3/pull/11) · [复核](https://github.com/lcdmiku/agent-benchmark-hw3/pull/20)|
|D3 · Adam-adic（adam）|015–021，7 题|D4 022–028 及 050，8 题|修订 018 持久化与 020 同价分配测试，复评原快照。[首题](https://github.com/lcdmiku/agent-benchmark-hw3/commit/3e26e0711e6b3c96597ead8685745e2fea2095ce) · [后续基线](https://github.com/lcdmiku/agent-benchmark-hw3/commit/112457a04a684cd14c31f8e003cc4a36693de1c0) · [修订](https://github.com/lcdmiku/agent-benchmark-hw3/pull/15) · [时间平移对照](https://github.com/lcdmiku/agent-benchmark-hw3/pull/22) · [D4 复核](https://github.com/lcdmiku/agent-benchmark-hw3/pull/23) · [050 审核](https://github.com/lcdmiku/agent-benchmark-hw3/pull/24)|
|D4 · lmy（lmy1205）|022–028，7 题|D5 029–035，7 题|澄清 022 输出约束、修订 024 映射验收，补齐快照清单与版本证据。[出题](https://github.com/lcdmiku/agent-benchmark-hw3/pull/2) · [基线](https://github.com/lcdmiku/agent-benchmark-hw3/pull/10) · [返修](https://github.com/lcdmiku/agent-benchmark-hw3/pull/18) · [审核](https://github.com/lcdmiku/agent-benchmark-hw3/pull/13)|
|D5 · lcdmiku（协调人）|029–035 及 050，8 题|D6 036–042，7 题|题库模板、统一校验工具与协议、审核流程、版本冻结、汇总验收和进度维护。[工具](bench.py) · [审核规范](docs/peer-review.md) · [冻结记录](reviews/D5-freeze.md) · [补题](reviews/050/README.md) · [复核](reviews/peer/task-041/r03.md)|
|D6 · vLouisv|036–042，7 题|D7 043–049，7 题|加固只读输入、JSON 类型及策略保留字段校验，复评原始运行。[出题与基线](https://github.com/lcdmiku/agent-benchmark-hw3/pull/4) · [输入校验](https://github.com/lcdmiku/agent-benchmark-hw3/pull/16) · [041 复评](https://github.com/lcdmiku/agent-benchmark-hw3/pull/17) · [审核](https://github.com/lcdmiku/agent-benchmark-hw3/pull/5)|
|D7 · issac-cai-1551|043–049，7 题|D1 001–007，7 题|比较三种上下文条件，制作 63 阶段对照材料。[出题与基线](https://github.com/lcdmiku/agent-benchmark-hw3/pull/1) · [分析](report/d7-current-only/README.md) · [首审](https://github.com/lcdmiku/agent-benchmark-hw3/pull/9) · [复核](https://github.com/lcdmiku/agent-benchmark-hw3/pull/19)|

协调人已确认由非作者 Adam-adic 审核 050。具体人工与 AI 辅助情况见各轮[原始审核表](reviews/peer/)，包括委托 Codex 执行、未人工签核的记录。协调人确认的是分工。以上按提交材料记录责任归属，不推断个人工作时长或独立手写比例。

最终报告的执笔和统稿分工尚未在仓库登记，定稿时按实际贡献补入。成员标识沿用现有记录，正式署名需要与小组名单核对。

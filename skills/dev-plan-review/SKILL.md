---
name: dev-plan-review
description: 审查、评审、检查、核对各类开发方案、建设方案、技术方案、实施方案、立项方案、可行性研究报告、产品需求文档（PRD），输出结构化审查报告、评分与问题清单。覆盖政务 ToG、政企企业 ToB、消费级 ToC 三类方案，内置多省市政务数字化应用/政务信息化项目开发指南与评审规范。支持两档：局部审查（只审正在修改的章节/附表/单条意见，并做改动影响面检查）与全文终审（七维全量审查 + 加权评分）。Use when 用户写完开发方案/建设方案后要求自查、提交前终审或最后核对；要求审核/评审/检查/核对方案；要求核对修改意见是否落实；要求对照某地区政务开发指南或甲方要求审查方案；或要求对方案给出评分与问题清单。
---

# 开发方案审查

## 工作流程

### 1. 确定对象与审查模式

先读取待审文档：.docx 用 docx 能力、.xlsx 用 xlsx 能力、.pdf 用 pdf 能力，禁止直接解压或手写解析。读完后判定审查模式：

- **局部审查**：用户指明范围（"先改第 X 条""就审 4.1.4""只核对这部分"），或上下文有明确意见条目/章节/附表 → 只审该范围。
- **全文终审**：用户说"终审/整体检查/提交前/最后核对/打包/意见复核/全面审查" → 七维全量审查 + 评分。
- **未明确**：先做"快速全文体检"（只跑一致性与格式两项机械检查），再把结果交给用户，问是否需要深度全文。

### 2. 识别类型与匹配规范

- **判类型**：政府出资、面向政务/监管、含"三张清单""1361""一体化平台""三级治理中心""业务事项编目"等特征 → ToG；企业/商业系统集成/投标技术方案 → ToB；互联网产品/APP/小程序立项、PRD → ToC。
- **ToG 匹配地区规范**：判断项目所在省/市 → 先查 [regional-guidelines.md](references/regional-guidelines.md) 种子表；未命中则按 [lookup-templates.md](references/lookup-templates.md) 检索词模板联网检索该地区官方规范。优先级：用户已有文件 > 种子表 > 联网检索 > 兜底标注。
- **ToG 依据分层**：主指南只定结构/格式/附表；云服务单价·单位·名称、密码、数据、组件、感知、费用、信创等专项内容，按 [baseline-map.md](references/baseline-map.md) 找对应专项基准文件，检查项目目录是否已有该文件（通常在「规范文件」子目录）。有则对照，无则在报告标注"缺核心依据"。
- **ToB / ToC**：读 [tob-review.md](references/tob-review.md) 或 [toc-review.md](references/toc-review.md)。

### 3. 执行审查

七维审查：一致性、完整性、合规性、信创与安全、格式、口径、技术与预算合理性。各维细则见 [tog-review.md](references/tog-review.md)，评分权重见 [scoring-rubric.md](references/scoring-rubric.md)。

关键动作：

- **交叉对账**：正文 ↔ 附表 ↔ 附件 ↔ 规范模板，抓数字/名称/编码/价格/数量/日期/口径逐项比对，标出不一致（历史最高频问题是正文与附表对不上、改一处其它引用不同步）。
- **专项基准核对**：审查云资源、密码、数据、组件、感知、费用、信创等专项时，若有专项基准文件，用其核对服务项名称/计价单位/单价·限价；无则保留结论但降级标注可信度。
- **局部审查额外做"改动影响面"**：列出本次改动牵连到的其它位置（正文引用、附表、目录 TOC、其它章节），防止改一处坏一处。
- **ToG 必查**：三张清单符合、集约复用避免重复建设、数据共享、多跨协同、信创国产化、格式模板符合。

### 4. 输出

- 局部 → 按 [local-check-template.md](assets/local-check-template.md) 输出核对单（不给总分）。
- 全文 → 按 [review-report-template.md](assets/review-report-template.md) 输出审查报告（总分 + 分维度得分 + 问题分级清单 + 修改建议）。

问题分级：致命（阻断申报/交付）、严重、一般、建议。

## 参考文件

- [regional-guidelines.md](references/regional-guidelines.md)：多省市政务开发指南/评审办法 URL 与要点，含国家级基线
- [lookup-templates.md](references/lookup-templates.md)：动态规范检索机制（规范类型 → 检索词模板 + 四步优先级）
- [baseline-map.md](references/baseline-map.md)：专项内容 → 专项基准文件映射（依据分层）
- [tog-review.md](references/tog-review.md)：政务 ToG 七维审查细则
- [chongqing-guide.md](references/chongqing-guide.md)：重庆指南附件 3-1 模板 + 21 条高频打回点（可复用的政务方案范式）
- [tob-review.md](references/tob-review.md)：政企/企业 ToB 审查维度
- [toc-review.md](references/toc-review.md)：消费级 ToC 审查维度
- [scoring-rubric.md](references/scoring-rubric.md)：三套评分权重 + 问题分级标准

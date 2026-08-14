# dev-plan-review（开发方案审查 Skill）

一个通用的「开发方案 / 建设方案 / 技术方案 / 立项方案 / 可研报告 / PRD 审查」AI 技能：写完方案后自查、或用户主动要求审核时，按七维做全面审查，输出结构化审查报告 + 评分 + 问题清单。覆盖政务 ToG、政企/企业 ToB、消费级 ToC 三类，内置多省市政务开发指南与评审规范，支持局部审查（只审正在改的部分 + 改动影响面）与全文终审（七维全量 + 加权评分）两档。

> ⚠️ 本仓库为**脱敏公共版**，不含任何真实项目名、人名、金额、账号等敏感信息。内置的地区规范均为公开政府文件（文件名 + 官方 URL）。本地已下载的规范文件路径在 `references/config.md` 中配置（不入库）。

## 功能

- 自动识别方案类型（ToG / ToB / ToC），匹配对应审查维度与评分权重
- 政务方案多地区覆盖：国家级基线 + 25+ 省市种子表 + 动态检索词模板，缺规范时按地区联网检索官方文件
- 七维审查：一致性、完整性、合规性、信创与安全、格式、口径、技术与预算
- 专项基准核对：云服务单价/单位/名称、密码、数据、组件、感知、费用、信创等专项，有专项基准文件则逐项对照，无则标注依据缺失
- 局部审查：只审用户正在改的章节/附表/单条意见，并列出改动影响面（防止改一处坏一处）
- 全文终审：加权评分 + 问题分级（致命/严重/一般/建议）+ 修改优先级

## 安装

1. 前置依赖：读取 .docx/.xlsx/.pdf 时需用到 docx / xlsx / pdf 能力（Agent 自带或对应 skill）。本 skill 本身无额外 CLI 依赖；联网检索地区规范需要网络。
2. 把本目录复制到本机 Agent 的 skills 目录：

   ```bash
   git clone https://github.com/david98little/project-dev-skills.git
   cp -r project-dev-skills/skills/dev-plan-review ~/.agents/skills/dev-plan-review
   # Codex 等其他 Agent 按各自 skills 目录对应调整
   ```

3. 初始化配置（可选，见下）。

## 配置说明（可选）

本地已下载的各地规范文件路径集中在 `references/config.md`（已被 `.gitignore` 排除，不会随仓库更新被覆盖）：

```bash
cp references/config.example.md references/config.md
# 编辑 references/config.md，填入你本地已有的规范文件路径，如：
#   - 重庆市政务数字化应用开发操作指南（2025年版）.pdf
#   - 重庆市政务云服务目录（2025年版）.docx
#   - 其他省市的开发指南/费用测算规范等
```

填了本地路径的规范文件，审查时优先直接使用，不用联网检索。没填的按 skill 内置的种子表 + 动态检索词模板联网找。

## 使用流程

1. 提供待审文档（.docx/.xlsx/.pdf 均可），说明审查范围：
   - "整体检查/提交前终审/意见复核" → 全文终审（评分 + 问题清单）
   - "先改第 X 条/就审这个章节/只核对这部分" → 局部审查（核对单，不给分）
2. skill 自动识别类型 + 地区，匹配/检索规范，跑七维审查 + 交叉对账
3. 输出审查报告（总分 + 分维度 + 依据完整性 + 问题分级清单 + 修改优先级）

## 迭代更新（使用者）

```bash
git pull
# 对照 references/config.example.md 检查新增配置项，合并进本地 config.md
```

## 目录结构

```text
dev-plan-review/
├── SKILL.md                      # 技能主流程
├── README.md                     # 本说明
├── .gitignore                    # 排除本地配置
├── references/
│   ├── config.example.md         # 本地规范文件路径模板（复制为 config.md）
│   ├── regional-guidelines.md    # 多省市政务指南/办法 URL 种子表
│   ├── lookup-templates.md       # 动态检索词模板（各地规范不一致的解法）
│   ├── baseline-map.md           # 专项内容 → 专项基准文件映射（依据分层）
│   ├── chongqing-guide.md        # 重庆指南 12 章 + 10 附表 + 高频打回点范式
│   ├── tog-review.md             # 政务七维审查细则
│   ├── tob-review.md             # 政企/企业维度
│   ├── toc-review.md             # 消费级维度
│   └── scoring-rubric.md         # 三套评分权重 + 问题分级
└── assets/
    ├── review-report-template.md # 全文审查报告模板
    └── local-check-template.md   # 局部审查核对单模板
```

## 许可证

MIT。

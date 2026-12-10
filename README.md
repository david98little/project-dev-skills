# Project Dev Skills（项目开发管理 Skills 集合）

面向政务/企业项目开发管理场景的 AI Skills 集合，统一管理、统一配置、持续迭代。每个 Skill 独立成目录，可直接复制安装到本机 Agent 的 skills 目录。

> ⚠️ 本仓库为**脱敏公共版**：禁止提交任何真实 token、密码、内网地址、项目名、人名等敏感信息。各 Skill 的项目配置一律走本地 `references/config.md`（不入库）。

## 包含的 Skills

| Skill | 说明 | 状态 |
|-------|------|------|
| [defect-verification](skills/defect-verification/) | 缺陷验证 / PRD 驱动测试：飞书缺陷表拉取逐条验证，或按 PRD 写用例自动执行，发现缺陷写回飞书表（含截图、处理人）并输出报告 | ✅ 已发布 |
| [ops-manual](skills/ops-manual/) | 操作手册/用户指南/培训手册写作：7 段式结构 + 自动截图（agent-browser）+ 识图校验 + 占位符降级 | ✅ 已发布 |
| [feishu-doc-sync](skills/feishu-doc-sync/) | 知识库 Markdown → 飞书云文档同步：wiki-link 解析、图片/白板处理、版本追踪、增量更新 | ✅ 已发布 |
| [feishu-todo-create](skills/feishu-todo-create/) | 飞书待办快捷创建 + 反馈文档（.doc/.docx）解析写入缺陷表（含截图上传、逐条校验） | ✅ 已发布 |
| [dev-plan-review](skills/dev-plan-review/) | 开发/建设/技术方案审查：七维审查 + 评分 + 问题清单，覆盖 ToG/ToB/ToC，多省市政务指南 + 动态检索，支持局部/全文两档 | ✅ 已发布 |
| [hundred-x](skills/hundred-x/) | 妄想目标重构：用"提升 100 倍"逼出架构级方案，锁边界 → 探索（不改代码）→ 独立 subagent 验证 → 收敛排序 → 授权后执行 | ✅ 已发布 |
| …（规划中） | 会议纪要、文档编写等 | ⏳ 迭代补充 |

## 目录结构

```text
project-dev-skills/
├── README.md
└── skills/
    └── <skill-name>/
        ├── SKILL.md                  # 技能主流程
        ├── README.md                 # 该技能的使用说明
        ├── references/
        │   ├── config.example.md     # 配置模板（复制为 config.md 后填写）
        │   └── ...
        ├── assets/
        └── scripts/
```

## 安装（使用者）

把需要的 Skill 复制到本机 Agent 的 skills 目录：

```bash
git clone https://github.com/<owner>/project-dev-skills.git
cp -r project-dev-skills/skills/defect-verification ~/.agents/skills/defect-verification
# Codex 等其他 Agent 按各自 skills 目录对应调整
```

## 配置（每个 Skill 独立）

每个 Skill 的 `references/config.example.md` 是配置模板，复制为同目录 `config.md` 后填写自己的项目配置（缺陷表、环境、账号、字段映射等）。`config.md` 及项目专属文档（如导航基准、权限矩阵）均被 `.gitignore` 排除，**不会随 `git pull` 覆盖**。

## 迭代更新

```bash
git pull
# 对照各 Skill 的 config.example.md 检查新增配置项，合并进本地 config.md
```

新增/更新 Skill：把脱敏后的 Skill 目录放到 `skills/<skill-name>/` 并提交即可。

## 通用约定（每个 Skill 必须遵守）

- **安装与依赖引导**：每个 Skill 必须包含"前置依赖检查 / 安装与配置引导"，用户安装完成后，首次使用自动检查依赖并向用户提示、引导安装与配置（缺失依赖给出安装命令，配置给出 `config.example.md → config.md` 初始化步骤）
- **截图取证**：涉及测试/验证/手册类 Skill，遇到关键界面必须截图，并上传/归档到对应位置（缺陷表图片字段、报告 images/ 等）
- **脱敏**：公共仓库禁止提交 token、密码、内网地址、账号、人名、项目名；本地配置一律 `config.md` 且 gitignore

## 安全规范

- 提交前必须脱敏：扫描 token、密码、内网域名、账号、人名、项目名
- `config.md` / 导航基准 / 权限矩阵等含真实信息的文件一律本地保留，不提交
- 截图、日志等运行产物不要入库

## 许可证

各 Skill 目录内自带 LICENSE（MIT）。

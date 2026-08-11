# defect-verification（缺陷验证测试 Skill）

一个通用的「缺陷验证 / PRD 驱动测试」AI 技能（Skill）：从飞书缺陷表拉取缺陷逐条验证，或基于 PRD 编写测试用例并自动执行，发现问题同步写回飞书缺陷表，最后输出测试报告。基于 agent-browser（浏览器自动化）与 lark-cli（飞书 CLI）实现，支持多项目。

> ⚠️ 本仓库为**脱敏公共版**，不含任何真实项目配置（飞书 token、表 ID、测试环境地址、账号密码、项目名等）。使用时请按 [配置说明](#配置说明) 填写自己的项目配置。

## 功能

- 模式 A：缺陷驱动验证——按项目+状态筛选缺陷，逐条复现/核对，输出报告，用户确认后回写状态
- 模式 B：PRD 驱动测试——从 PRD/需求文档拆解测试用例，自动执行，新发现缺陷写入缺陷表并上传截图
- 缺陷必落人头：写入缺陷时处理人必填，用户未指定则主动询问
- 截图取证：遇到缺陷自动截图，并上传到缺陷记录「图片」字段
- 配置驱动：项目配置集中在 `references/config.md`，换项目只改配置

## 安装

1. 前置依赖：
   - `lark-cli`：`npm i -g lark-cli`，并完成授权（`lark-cli auth status`）
   - `agent-browser`：`npm i -g agent-browser && agent-browser install`
   - 识图（当前模型不支持多模态时）：`claude-vision` skill 的 `vision.js`
   - Windows 下 CLI 一律用 `.cmd` 包装（`lark-cli.cmd` / `agent-browser.cmd`）
2. 把本仓库复制到本机 Skills 目录，例如：

   ```bash
   git clone https://github.com/<你的用户名>/defect-verification-skill.git \
     ~/.agents/skills/defect-verification
   # 或复制到 Codex / Claude 等 Agent 的 skills 目录
   ```

3. 初始化配置（见下）。

## 配置说明

所有项目配置集中在 `references/config.md`（已被 `.gitignore` 排除，不会随仓库更新被覆盖）：

```bash
cp references/config.example.md references/config.md
# 然后编辑 references/config.md，填入：
# - 缺陷表 base_token / table_id / 表入口
# - 所属项目选项、状态选项、字段映射（如字段 ID 不同需同步修改）
# - 测试环境地址、管理员账号、新建/重置用户初始密码
# - 常用命令模板中的项目级参数
```

可选：若项目有「应用导航基准」「用户角色权限矩阵」文档，按原文件名放到 `references/nav-baseline.md`、`references/role-permission-matrix.md`（同样被 gitignore），技能会读取用于定位入口与校验权限；没有则跳过文档比对。

> 安全提醒：`config.md` 含真实 token/账号，**不要提交到 Git**（已在 .gitignore 中排除）；也不要截图或复制到公开渠道。

## 使用流程

1. 明确任务：提供缺陷链接/缺陷表筛选条件，或提供 PRD/需求文档（本地 .md/.docx、飞书 docx/wiki、飞书多维表格记录链接均可）
2. 技能会：解析需求入口 → 确认模式（A/B）与测试范围（冒烟/全量）→ 准备账号 → 编写/执行测试 → 写入缺陷（含截图、处理人）→ 输出报告
3. 报告确认后，按需回写缺陷状态（已关闭等）

## 迭代更新（使用者）

仓库更新后拉取新版本，本地配置不受影响：

```bash
git pull
# 对照 references/config.example.md 检查是否有新增配置项
# 有则把差异合并进自己的 references/config.md
```

`references/config.md`、`references/nav-baseline.md`、`references/role-permission-matrix.md` 为本地文件，不会被 `git pull` 覆盖冲突。

## 目录结构

```text
defect-verification-skill/
├── SKILL.md                      # 技能主流程
├── README.md                     # 本说明
├── .gitignore                    # 排除本地配置文件
├── references/
│   ├── config.example.md         # 配置模板（复制为 config.md 后填写）
│   ├── gotchas.md                # 环境与操作坑位（通用）
│   └── test-case-guide.md        # 测试用例编写规范
├── assets/
│   └── report_template.md        # 测试报告模板
└── scripts/
    └── login.py                  # 测试环境 API 登录辅助（MD5 密码+验证码）
```

## 许可证

MIT（可按需修改后补充）。

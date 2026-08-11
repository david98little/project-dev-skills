# ops-manual（操作手册写作 Skill）

标准化系统操作手册/用户指南/培训手册的编写规范：7 段式结构、Mermaid 流程图、角色-操作矩阵、FAQ，以及**自动截图能力**（agent-browser 实操截取 + vision.js 校验 + 红框标注），无法访问系统时降级为占位符协作。

## 安装与依赖

1. 复制本目录到本机 skills 目录（如 `~/.agents/skills/ops-manual`）
2. 安装依赖（首次使用时技能会引导）：
   - `agent-browser`：`npm i -g agent-browser && agent-browser install`
   - `claude-vision` skill（当前模型不支持多模态时，用于截图校验）
   - 交付 .docx/.pdf 时按 docx/pdf skill 安装对应依赖
3. 配置：无固定配置；截图需要实际系统访问时，由使用者提供系统地址与账号

## 使用

提供模块/功能范围（如"XX模块操作手册"），技能按 7 段式生成手册：角色入口 → 业务流程图 → 分步操作（含截图）→ 角色矩阵 → 速查表 → FAQ。有系统访问时自动截图，否则生成「截图待补清单」由使用者补图。

## 迭代更新

`git pull` 后对照本目录内容检查是否有新增规则/配置项即可（本 Skill 无本地配置文件）。

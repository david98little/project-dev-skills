# feishu-doc-sync（知识库 → 飞书云文档同步 Skill）

把本地 Markdown 知识库文档原样同步为飞书云文档（docx）：`[[wiki-link]]` 解析为可点击飞书链接、图片上传归位、Mermaid 写入白板、版本历史追踪、增量更新。

## 安装与依赖

1. 复制本目录到本机 skills 目录（如 `~/.agents/skills/feishu-doc-sync`）
2. 安装依赖：`lark-cli`（`npm i -g lark-cli` + 授权）、`python`
3. 初始化配置：`cp references/config.example.md references/config.md`，填写 vault 根目录、脚本路径、映射文件路径
4. 转换脚本已内置在 `scripts/`（md2feishu.py、md_section_diff.py、feishu-to-md.py）

## 使用

告诉技能要同步的 Markdown 文件（或整个目录），技能按"读取 → 转 XML → 查重 → 新建/增量更新 → 图片/Mermaid 后处理 → 更新映射"流程执行。

## 迭代更新

`git pull` 后对照 `config.example.md` 检查新增配置项即可；本地 `config.md` 与映射文件不入库。

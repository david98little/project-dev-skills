# feishu-todo-create（飞书待办 + 反馈文档→缺陷表 Skill）

飞书多维表格待办事项快捷创建，以及测试反馈文档（.doc/.docx）解析写入缺陷表（含截图上传、逐条校验）。

## 安装与依赖

1. 复制本目录到本机 skills 目录（如 `~/.agents/skills/feishu-todo-create`）
2. 安装依赖：`lark-cli`（`npm i -g lark-cli` + 授权）；反馈文档解析需 `python-docx`（.docx）/ Word COM（.doc，Windows + Office）
3. 初始化配置：`cp references/config.example.md references/config.md`，填写 base_token、表 ID、字段 ID 映射、默认项目、默认责任人等

## 使用

- "创建待办/记个任务" → 按字段规则写入待办表（可自动建本地文件夹）
- 提供测试反馈文档 + "写入缺陷表" → 解析文档、匹配截图、批量创建缺陷记录、上传图片并逐条校验

## 迭代更新

`git pull` 后对照 `config.example.md` 检查新增配置项即可；本地 `config.md` 不入库。

---
name: feishu-doc-sync
description: >-
  将本地 Markdown 知识库文档原样同步为飞书云文档（docx）：正文不改写、
  标题取文件名、[[wiki-link]] 解析为可点击飞书链接（缺失时级联同步）、图片上传、
  Mermaid 写入白板、版本历史追踪、增量更新。当用户要求"同步飞书""创建飞书云文档"
  "把 XX 同步到飞书""知识库同步飞书"时使用。同步到飞书多维表格（bitable）用
  feishu-todo-create；把飞书文章抓取为 Markdown 用本 Skill 的 feishu-to-md 脚本。
---

# 知识库同步飞书（Markdown → 飞书云文档）

## 前置依赖检查与安装引导（首次使用必读）

| 依赖 | 用途 | 安装/验证 |
|------|------|----------|
| lark-cli | 飞书文档读写 | `npm i -g lark-cli`；`lark-cli auth status` 确认授权（未授权走设备码登录） |
| python | 运行转换/比对脚本 | `python --version` 验证（Windows 下用 `python`，不用 `python3`） |
| 转换脚本 | md→XML、增量比对 | 本 Skill `scripts/` 已内置 `md2feishu.py`、`md_section_diff.py`、`feishu-to-md.py`，路径在 config.md 配置 |

**首次使用向用户提示**：
1. 先初始化配置：把 `references/config.example.md` 复制为同目录 `config.md`，填写 vault 根目录、脚本路径、映射文件路径
2. 确认 lark-cli 已授权；未授权引导用户完成设备码登录
3. 同步会创建/修改飞书云文档，属写操作——先向用户确认同步范围

## 配置项（references/config.md）

| 配置 | 说明 | 示例 |
|------|------|------|
| vault_root | 本地知识库根目录 | `C:\Users\<user>\Documents\Vault` |
| scripts_dir | 转换脚本所在目录 | `<skill路径>\scripts` |
| map_file | 文档↔飞书 URL 映射文件（JSON） | `C:\Users\<user>\.config\feishu_doc_map.json` |
| docx 域名 | 飞书租户域名 | `https://<tenant>.feishu.cn` |

## 执行任何 docs 命令前

先读 lark-cli 内嵌规范（版本随 CLI 更新，不要凭 --help 猜参数）：

```powershell
lark-cli.cmd skills read lark-shared
lark-cli.cmd skills read lark-doc
lark-cli.cmd skills read lark-doc references/lark-doc-fetch.md
lark-cli.cmd skills read lark-doc references/lark-doc-update.md
lark-cli.cmd skills read lark-doc references/lark-doc-md.md
lark-cli.cmd skills read lark-doc references/lark-doc-media-insert.md
```

按实际操作类型选读即可。当前 CLI 的 docs 命令默认走 v2 API，无需 `--api-version` 参数。

## 核心规则

1. 正文原样复制，不优化不改写；跳过含"待办"的标题及其下属内容、`- [ ]`/`- [x]` 任务列表
2. 标题取文件名（去 `.md` 后缀）；新建时必须用 XML `<title>`（Markdown 模式不识别 `#` 为标题）
3. 长内容用 `--content @相对路径`（先 cd 到文件所在目录），避免 shell 展开吞掉 `$` 等特殊字符
4. 每次同步前必须查重（`drive +search` 或映射文件）；同名已存在 → 增量更新，否则新建
5. 版本追踪：从 frontmatter 取 `version`/`date`/`version-summary`，历史经 `--versions` 传入脚本，文档末尾生成版本表，同步后更新映射文件
6. `[[wiki-link]]` 必须解析为可点击飞书链接（优先级见 step 1.6），缺失时先级联同步关联文档
7. 图片必须上传并归位（step 4.5），Mermaid 必须写入白板（step 4.6），不得跳过
8. 已有文档更新默认走增量（step 4b），禁止直接 overwrite；变更超 60% 才回退全量

## 执行流程

### step 1 读取源文件

逐个读取用户指定的 Markdown 文件，确认存在、非空。

### step 1.5 提取版本信息

从 frontmatter 提取 `version`、`date`、`version-summary`；从映射文件取该文档已有 `versions` 数组（旧格式纯 URL 视为无历史，首次标记"初始版本"）。

### step 1.6 解析 [[wiki-link]]（强制）

1. 扫描源文件所有 `[[文件名]]` / `[[文件名|别名]]` 引用，去重；忽略 `![[...]]` 图片引用（交给 step 4.5）
2. 逐个解析飞书 URL，按优先级：
   - 映射文件：按相对路径或文件名匹配
   - 被引用文件 frontmatter 的 `feishu` 字段
   - `lark-cli.cmd drive +search --query "<文件名>" --doc-types docx --as user`
3. 均未找到 → 必须先将该关联文档完整同步到飞书（递归执行本流程），拿到 URL 后回填映射文件
4. 将 `[[文件名]]` / `[[文件名|别名]]` 替换为 `[文件名](飞书URL)`；非 .md 引用保留纯文本

仅替换当前文档正文中的引用，不递归展开被引用文档自身的 wiki-link。

### step 2 转换 Markdown → 飞书 XML

```powershell
python <scripts_dir>\md2feishu.py "源文件.md" "文档标题" "$env:TEMP\output.txt" `
  --map <map_file> `
  --versions '[{"version":"1.0","date":"YYYY-MM-DD","summary":"初始版本"}]' `
  --vault-root "<vault_root>" `
  --image-output "$env:TEMP\output.images.json" `
  --mermaid-output "$env:TEMP\output.mermaids.json"
```

脚本自动：去 frontmatter、`[[wikilink]]` → 飞书链接（查不到转纯文本）、图片 → `📷 文件名` 占位文本 + 图片清单 JSON、mermaid → `<whiteboard type="blank"/>` 占位 + 白板清单 JSON、`--versions` 与 frontmatter 合并去重后生成版本表。

转换映射：

| Markdown | 飞书 XML |
|---|---|
| `# 标题` | `<h1>标题</h1>` |
| `**加粗**` | `<b>加粗</b>` |
| `[文本](url)` | `<a href="url">文本</a>` |
| `![alt](url)` | `<img src="url" alt="alt"/>` |
| `![[image.png]]` | `📷 image.png` 文本标记 + 图片清单 |
| `[[文件名]]` | `<a href="飞书URL">文件名</a>`（step 1.6 已替换） |
| `` `代码` `` | `<code>代码</code>` |
| ```` ```mermaid ```` | `<whiteboard type="blank"/>` 占位 + 白板清单 |
| ```` ``` ```` | `<pre><code>...</code></pre>` |
| `---` | `<hr/>` |
| `> 引用` | `<callout emoji="💡"><p>引用</p></callout>` |
| `- 列表项` | `<ul><li>列表项</li></ul>` |
| 表格 | `<table><th>`/`<td>`，表头分隔行 `|---|---|` 跳过不输出 |

### step 3 查重

```powershell
lark-cli.cmd drive +search --query "<文档标题>" --doc-types docx --as user
```

返回 title 完全匹配 → 已有文档，取其 URL/token；搜索无权限或未命中 → 查映射文件；仍无 → 新建。

### step 4a 新建

```powershell
Set-Location $env:TEMP
lark-cli.cmd docs +create --as user --content "@output.txt"
```

新建后必须将映射追加到映射文件（对象格式，含 url + versions）。记录返回的 `doc_id`（后续图片插入用）。

### step 4b 增量更新（已有文档默认路径）

三步：拉取旧内容 → 预处理源文件 → 逐节比对，再按变更清单逆序执行。

```powershell
# 1. 拉取飞书当前内容为 Markdown（fetch 输出是 JSON，用管道提取 content 字段）
lark-cli.cmd docs +fetch --doc "<URL>" --doc-format markdown | python -c "import sys,json;print(json.load(sys.stdin)['data']['document']['content'])" | Out-File -Encoding utf8 "$env:TEMP\feishu_old.md"

# 2. 预处理源文件（去 frontmatter + 转 wikilink）
python <scripts_dir>\md_section_diff.py --prepare `
  --input "源文件.md" --map <map_file> `
  --output "$env:TEMP\source_clean.md"

# 3. 逐节比对，输出变更计划 JSON
python <scripts_dir>\md_section_diff.py --diff `
  --old "$env:TEMP\feishu_old.md" --new "$env:TEMP\source_clean.md"
```

变更计划含 `strategy`（incremental / overwrite）与 `changes`（modify / add / delete）。执行时**必须逆序**（从最后一个变更到第一个），防止 `...` 后缀锚点被前面的替换破坏：

```powershell
# modify：Markdown 模式支持跨行与 `前缀...后缀` 省略号匹配
lark-cli.cmd docs +update --as user --doc "<URL>" --command str_replace --doc-format markdown `
  --pattern "## 概要...## 详情" --content @change.txt

# add：追加到文末
lark-cli.cmd docs +update --as user --doc "<URL>" --command append --doc-format markdown --content @new_section.txt

# delete：--content 传空删除匹配段
lark-cli.cmd docs +update --as user --doc "<URL>" --command str_replace --doc-format markdown `
  --pattern "## 废弃章节...## 下一章" --content "## 下一章"
```

`strategy: overwrite`（>60% 节变更）→ 回退全量覆盖：`docs +update --command overwrite --content @output.txt`（注意会清空文档，图片/白板需按 step 4.5/4.6 重新处理）。

### step 4c 更新映射

版本变化时追加 `{"version","date","summary"}` 到 `versions` 数组（去重）；旧格式纯 URL → 替换为对象格式。

### step 4.5 图片后处理（强制）

1. 逐张上传：`lark-cli.cmd docs +media-insert --doc <doc_id> --file "./相对路径/图片.png" --as user`（返回 `block_id`；`--doc` 传 docx URL 或 doc_id，wiki URL 需先用 create 返回的 doc_id）
2. `lark-cli.cmd docs +fetch --doc "<URL>" --detail with-ids` 定位 `📷 文件名` 占位块 id，取占位块**前一个** block 作为目标
3. 移动：`docs +update --command block_move_after --block-id <目标块> --src-block-ids <上传块>`，再 `block_delete` 删除占位块

### step 4.6 Mermaid 后处理（强制）

创建/覆盖响应的 `new_blocks` 中按顺序取 `block_type=whiteboard` 的 token；逐个写入原始代码：

```powershell
Get-Content "$env:TEMP\mermaid_0.mmd" -Raw | lark-cli.cmd whiteboard +update `
  --whiteboard-token "<block_token>" --source - --input_format mermaid --as user
```

必须走 stdin（`--source -`），不可把 mermaid 代码嵌进 XML（`-->` 会被转义成 `--&gt;` 破坏语法）。

### step 5 返回结果

返回每篇文档的标题、URL、操作类型（新建/更新）。

## 批量处理

多个文件各自独立执行 step 1-3，可并行创建；每个文件独立映射条目与版本历史。

## Gotcha

1. PowerShell 用 `lark-cli.cmd`；`.ps1` shim 会被执行策略拦截
2. `Out-File -Encoding utf8` 写临时 Markdown；PowerShell 默认重定向可能是 UTF-16，会破坏 Python 脚本读取
3. `docs +fetch` 输出是 JSON 包装，正文在 `data.document.content`（step 4b 的管道命令已处理）
4. `str_replace` 的 `...` 省略号依赖标题文本做锚点；同步改标题会被识别为"新增+删除"而非"修改"
5. 首次增量更新噪声多属正常：XML 创建的旧文档转 Markdown 有格式差异，后续同步即收敛
6. 写操作后 block id 会失效（overwrite / block_replace / block_delete 后旧 id 不可复用），继续 block 级操作前重新 fetch
7. `docs +media-insert` 不支持 wiki URL 自动提取，用 create 返回的 `doc_id`
8. 长内容用 `@file` 传参，不要内联含 `$`、换行、引号的参数
9. 同步前必须查重，严禁不经查重直接创建

## 映射文件格式

`<map_file>`，key 为相对路径，value 支持新旧两种格式共存：

```json
{
  "docs/guide.md": "https://<tenant>.feishu.cn/docx/<TOKEN>",
  "docs/design.md": {
    "url": "https://<tenant>.feishu.cn/docx/<TOKEN>",
    "versions": [
      {"version": "1.0", "date": "YYYY-MM-DD", "summary": "初始版本"},
      {"version": "1.1", "date": "YYYY-MM-DD", "summary": "新增XX模块"}
    ]
  }
}
```

# 项目配置与飞书字段映射（模板）

> 用法：把本文件复制为 `references/config.md` 后填写（config.md 已被 .gitignore 排除，不会提交到 Git）。
> 多项目时复制本文件中的"项目配置"块，每个项目一份。

## 项目配置

### 飞书缺陷表

- base_token：`<BASE_TOKEN>`（飞书多维表格 app_token）
- 缺陷表 table_id：`<TABLE_ID>`
- 表入口：`<缺陷表 wiki/docx 链接>`
- 所属项目选项：`<项目名>`（缺陷表"所属项目"字段的动态选项；多项目时用 `lark-cli base +field-search-options` 查全量）
- 状态选项：待处理 / 处理中 / 待检查 / 重新打开 / 已关闭 / 不予处理 / 已检查sit（以实际表为准）

### 缺陷表字段映射

| 字段名 | field_id | 类型 |
|--------|----------|------|
| 缺陷描述 | `<fld_xxx>` | text |
| 详细描述 | `<fld_xxx>` | text |
| 类型 | `<fld_xxx>` | select（缺陷/优化） |
| 状态 | `<fld_xxx>` | select |
| 优先级 | `<fld_xxx>` | select |
| 处理人 | `<fld_xxx>` | user[] |
| 所属项目 | `<fld_xxx>` | select |
| 关联待办/功能 | `<fld_xxx>` | link→待办表 |
| 图片 | `<fld_xxx>` | attachment |
| 创建时间 | `<fld_xxx>` | datetime |

> 字段 ID 用 `lark-cli base +field-list --base-token <BASE_TOKEN> --table-id <TABLE_ID> --as user` 查询后回填。

### 测试环境

- 地址：`<https://测试环境域名:端口/.../#/login>`
- 管理员：`<管理员账号> / <密码>`
- 新建/重置用户初始密码：`<初始密码>`（如项目有"新建后需重置密码"的规则，按项目实际填写）
- 用户管理入口：登录后 → `<运维中心Tab>` → `<用户管理中心>` → 用户管理 → 新建用户（昵称/姓名/账号/电话/部门/岗位/角色）
- 角色选项：以用户管理界面为准（如：超级管理员、市级用户、区县用户、审核员、采集员等）

## 常用命令模板

### 筛选缺陷（待检查）

```bash
# filter.json（UTF-8 无 BOM）
# {"logic":"and","conditions":[["所属项目","==","<项目名>"],["状态","==","待检查"]]}
lark-cli.cmd base +record-search \
  --base-token <BASE_TOKEN> \
  --table-id <TABLE_ID> \
  --keyword "<项目名>" \
  --search-field 所属项目 \
  --filter-json "@defect_filter.json" \
  --field-id 缺陷描述 --field-id 详细描述 --field-id 类型 --field-id 状态 \
  --field-id 优先级 --field-id 处理人 --field-id 所属项目 --field-id 关联待办/功能 \
  --field-id 图片 --field-id 创建时间 --limit 200 --as user --format json
```

### 下载缺陷截图

```bash
lark-cli.cmd base +record-download-attachment \
  --base-token <BASE_TOKEN> --table-id <TABLE_ID> \
  --record-id <record_id> --output ./defect_imgs --as user
# 同名文件冲突时加 --overwrite；多个文件时 --output 必须为目录
```

### 批量回写状态（用户确认后）

```bash
# close.json（UTF-8 无 BOM）
# {"record_id_list":["rec_xxx","rec_yyy"],"patch":{"状态":"已关闭"}}
lark-cli.cmd base +record-batch-update \
  --base-token <BASE_TOKEN> --table-id <TABLE_ID> \
  --json "@close.json" --as user
```

### 读取参考飞书文档

```bash
lark-cli.cmd docs +fetch --doc "<docx 或 wiki URL>" --doc-format markdown --as user
```

### 测试环境 API 登录

```bash
python scripts/login.py --account <账号> --password "<密码>" --base-url <测试环境根地址>
# 输出登录 token；自动处理 MD5 密码与算术验证码
```

## 模式 B：缺陷写入命令模板

### 新增缺陷记录（发现问题后自动写入）

```bash
# defects.json（UTF-8 无 BOM，相对路径）
# {"fields":["缺陷描述","详细描述","类型","优先级","状态","所属项目","处理人","关联待办/功能"],
#  "rows":[[
#    "<一句话结论>",
#    "用例编号/步骤/实际表现",
#    "缺陷","P1（高优）","待处理","<项目名>",
#    [{"id":"ou_xxx"}],                        ← 处理人：嵌套数组（必填，见下方要点）
#    [{"id":"rec_xxx"}]                        ← 关联待办：嵌套数组
#  ],...]}
lark-cli.cmd base +record-batch-create \
  --base-token <BASE_TOKEN> --table-id <TABLE_ID> \
  --json "@defects.json" --as user
```

要点：
- select 字段传字符串（优先级用完整选项名，如 `P0（最高/紧急）`；类型 `缺陷`/`优化`；状态默认 `待处理`）
- **user/link 单元格必须是嵌套数组**（`[{"id":"ou_xxx"}]`），不是字符串 `"[...]"`——字符串会被校验拒绝；rows 每行本身是数组，user/link 单元格是"数组套在行数组里"
- **处理人（缺陷负责人）必填**：任务开始时用户未提供 → 测试完成后主动询问用户；用 `lark-cli contact +search-user --keyword <姓名> --as user --format json` 查 open_id 填入。用户暂未回复时先创建并标注"处理人待补"，拿到名单后 `+record-batch-update` 补处理人
- link 字段（关联待办/功能）：先用 `lark-cli base +record-search --table-id <待办表ID> --keyword <功能名> --search-field 待办事项` 查记录 ID，查不到留空
- **生成 JSON 用 Python / JSON 工具**，避免 PowerShell `ConvertTo-Json` 把多行数组拍平成一行；写文件用 UTF-8 无 BOM
- 创建后逐条 `+record-get` 验证 record_id，丢失的重建

### 上传缺陷截图（必做，缺陷有界面截图时）

> 截图命名建议 `issue-<序号>-<步骤>.png`；多张截图可多次调用本命令。

```bash
lark-cli.cmd base +record-upload-attachment \
  --base-token <BASE_TOKEN> --table-id <TABLE_ID> \
  --record-id <record_id> \
  --field-id <图片字段ID> \
  --file ./defect_imgs/xxx.png \
  --as user
# 上传后可用 +record-get 校验「图片」字段是否已挂载
```

### 校验写入

```bash
lark-cli.cmd base +record-get \
  --base-token <BASE_TOKEN> --table-id <TABLE_ID> \
  --record-id <record_id> --as user
```

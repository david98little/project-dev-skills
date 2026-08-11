# feishu-todo-create 配置模板

> 用法：复制本文件为同目录 `config.md` 后填写（config.md 不入库）。

```yaml
# 飞书多维表格（bitable）
base_token: "<BASE_TOKEN>"
todo_table_id: "<待办表 table_id>"
defect_table_id: "<缺陷表 table_id>"
requirement_table_id: "<功能需求明细表 table_id>"
table_url: "<表入口 wiki/docx 链接>"

# 默认项目（所属项目字段的动态选项名）
default_project: "<默认项目名>"

# 默认责任人（姓名 + open_id，open_id 用 contact +search-user 查）
default_owner_name: "<姓名>"
default_owner_open_id: "ou_xxxxxxxxxxxxxxxxxxxxxxxxxx"

# 功能需求明细表关联记录（任务性质 → 记录 ID，用 record-search 查）
related_records:
  考核验收: "rec_xxxx"
  运维: "rec_yyyy"

# 本地文件夹根目录（考核/运维类待办自动建文件夹）
local_folder_root: "C:\\path\\to\\project\\文件夹"

# 待办表字段 ID 映射（lark-cli base +field-list 查询）
todo_fields:
  待办事项: "fld_xxx"
  项目: "fld_xxx"
  详细描述: "fld_xxx"
  优先级: "fld_xxx"
  责任人: "fld_xxx"
  工时: "fld_xxx"
  开始日期: "fld_xxx"
  截止日期: "fld_xxx"
  完成日期: "fld_xxx"
  备注: "fld_xxx"
  附件: "fld_xxx"
  需求文档: "fld_xxx"
  进度: "fld_xxx"
  功能需求明细表: "fld_xxx"

# 缺陷表字段 ID 映射
defect_fields:
  缺陷描述: "fld_xxx"
  详细描述: "fld_xxx"
  优先级: "fld_xxx"
  状态: "fld_xxx"
  类型: "fld_xxx"
  处理人: "fld_xxx"
  所属项目: "fld_xxx"
  关联待办/功能: "fld_xxx"
  图片: "fld_xxx"
  附件: "fld_xxx"
```

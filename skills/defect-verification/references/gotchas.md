# 环境与操作坑位（Windows + 测试环境实测，通用）

## PowerShell / CLI

- 系统禁止执行 .ps1：`lark-cli`、`agent-browser` 必须用 `.cmd` 包装（`lark-cli.cmd`、`agent-browser.cmd`）。
- `@eN` 会被 PowerShell 当作 splatting 展开：传给 agent-browser 的元素引用要加引号，如 `agent-browser.cmd click "@e5"`。
- PowerShell 管道/命令行传中文易乱码：agent-browser 的 `eval` 一律把 JS 写文件后 `eval -b <base64>`（先转 UTF-8 字节再 Base64）。
- lark-cli `--json @file` / `--filter-json @file`：文件必须是**当前目录的相对路径**，且 **UTF-8 无 BOM**（PowerShell 5.1 的 `Set-Content -Encoding UTF8` 会带 BOM，改用 `[System.IO.File]::WriteAllText(path, text, (New-Object System.Text.UTF8Encoding $false))`）。
- lark-cli 需要用户授权：`lark-cli auth status` 检查；未授权走设备码流程（`auth login --domain base,contact --no-wait --json` → 展示验证 URL/二维码 → 用户授权后 `auth login --device-code <code>`）。

## agent-browser 操作

- 登录页"立即登录"按钮可能部分在视口外，点击无效：改为密码框 `click` 后 `press Enter`。
- ref 每次页面/弹窗重渲染都会失效：**每步操作前重新 snapshot**；对话框打开/关闭、下拉选择后 refs 会变。
- 截图默认保存到 daemon 的工作目录（通常用户主目录/知识库根），不是命令的 workdir：截图后要移动/检查实际落盘位置。
- 弹窗残留遮罩（`.slash-layer-mask` / `[id^=root_layer__layer]`）会挡住后续点击：先点 `.layer-header` 里的关闭图标清理，再继续。
- **hover 触发下拉**：部分按钮是 `n-dropdown trigger="hover"`（如编辑模式下「保存数据」），必须 `hover` 后再 snapshot 选菜单项；直接 `click` 会执行按钮默认行为（如退出编辑模式）。
- **弹窗内容可滚动**：小弹窗内容超出可视区时，截图前先把滚动容器（如 `.layer-content`）滚动到目标内容，或用 `screenshot "<选择器>" <path>` 截弹窗元素本身。
- **二次确认弹窗可能瞬时自动确认**（通过/驳回点下去直接执行）：截不到确认弹窗时，改截"操作态"（表单已填 + 按钮），并在报告里说明截图语义。
- 每次打开详情/弹窗后**主动关闭 layer**（点 `.layer-header` 关闭图标）再继续下一步，避免残留遮罩反复挡点击。
- 多账号并行：用 `--session <name>` 隔离（如 admin / 区县账号分开），互不干扰。
- 页面导航：菜单点击后 URL 不变时，用 `read` 确认实际内容是否切换；找不到入口时用 base64 eval 查 `document.body.innerText`。

## 测试环境业务坑位（按项目实测补充）

- 登录接口密码通常为 **MD5 十六进制**；偶发要求算术验证码（后端返回 `img` 如 `"61+94=?"`，解析数字与运算符求答案，随登录请求提交）。
- 连续多次登录失败会锁账号（如 15 分钟，返回"登录失败次数过多"）；批量试密码前先确认初始密码，不要盲猜。
- 新建用户后可能无法立即登录：先在用户管理"重置密码"（重置后即初始密码），再登录。
- 用户管理「新建用户」接口可能 500（实测报 `value too long for type character varying(32)`，插入用户表时生成字段超长）：新建失败时**降级复用既有测试账号**，用 `POST /api/AuthApp/authTbUser/update` 给账号追加/调整角色（先 `selectById` 拿全量字段再 update）；该 500 属系统缺陷，需同步记入缺陷表。
- 业务对象锁定属正常业务（非缺陷）：编辑模式点「审核中」对象提示"该对象正在审核中，仅可查看不可编辑"。
- 市级/区县账号权限差异（正常现象，非缺陷）：同一页面不同角色可见按钮不同；数据按区县隔离。
- 导出功能：文件落本地下载目录，需解压/打开后核验内容。
- 表单校验：必填项缺失、非法输入等是业务校验，不是缺陷。
- 测试产生的项目/账号/导出文件：报告后提示用户是否清理，同意后再删。
- 缺陷截图：命名按 `issue-<序号>-<步骤>.png`（如 `issue-001-报错弹窗.png`），截图既上传到缺陷表「图片」字段，也保留在报告 `images/` 供引用；报告引用的路径用相对路径，避免只留临时目录。

## 识图

- 识图先判断当前模型是否支持多模态：支持 → 直接用模型自身识图，无需 vision.js；不支持 → 图片一律用 `node vision.js "<图片路径>" "描述要求"`（位于 claude-vision skill）。
- 参考文档/缺陷截图/界面截图都用它辅助理解；识图失败先确认文件路径存在（中文文件名经管道可能乱码，用 glob 定位）。
- vision.js 对**小元素可能漏报**（按钮、附件名、局部文案）：先截全页 → 用 System.Drawing 裁剪目标区域 → 放大 2 倍 → 再识图复核，避免误判。

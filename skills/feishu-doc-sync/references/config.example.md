# feishu-doc-sync 配置模板

> 用法：复制本文件为同目录 `config.md` 后填写（config.md 不入库）。

```yaml
# 本地知识库根目录（Markdown 源文件所在）
vault_root: "C:\\Users\\<user>\\Documents\\Vault"

# 转换脚本目录（本 Skill scripts/ 已内置，也可指向自己的版本）
scripts_dir: "C:\\Users\\<user>\\.agents\\skills\\feishu-doc-sync\\scripts"

# 文档↔飞书 URL 映射文件（JSON，会自动创建）
map_file: "C:\\Users\\<user>\\.config\\feishu_doc_map.json"

# 飞书租户域名（用于拼接链接与搜索）
docx_domain: "https://<tenant>.feishu.cn"
```

> 安全提醒：映射文件含真实飞书 URL，属于本地数据，不要提交到 Git。

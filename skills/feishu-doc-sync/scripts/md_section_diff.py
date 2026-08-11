#!/usr/bin/env python3
"""
Markdown 文档逐节比对工具。两种模式：
  --prepare  去 frontmatter + 转换 [[wikilink]]
  --diff     逐节比对，输出增量更新计划 JSON
"""

import sys, json, re, hashlib, argparse

def strip_frontmatter(text):
    """去掉 YAML frontmatter（--- ... ---）"""
    return re.sub(r'^---\n.*?\n---\n\n?', '', text, count=1, flags=re.DOTALL)

def convert_wikilinks(text, url_map):
    """[[文件名]] → [文件名](飞书链接)，映射中找不到则转为纯文本"""
    def replacer(m):
        target = m.group(1)
        # 去掉别名部分 [[target|alias]]
        key = target.split('|')[0].strip()
        label = target.split('|')[1].strip() if '|' in target else key
        for map_key, map_val in url_map.items():
            # map_key 是 "vault/相对路径/doc.md"，取文件名（不含扩展名）匹配
            fname = map_key.rsplit('/', 1)[-1].replace('.md', '')
            if fname == key:
                url = map_val if isinstance(map_val, str) else map_val.get('url', '')
                return f'[{label}]({url})'
        return label  # 找不到映射，转纯文本
    return re.sub(r'\[\[([^\]]+)\]\]', replacer, text)

def parse_url_map(map_path):
    """读取 feishu_doc_map.json"""
    try:
        with open(map_path, encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def split_sections(text):
    """按标题拆分为节。返回 [{'heading': '## X', 'body': '...', 'full': '...'}]"""
    sections = []
    lines = text.split('\n')
    buf = []
    current_heading = None

    for line in lines:
        if re.match(r'^#{1,4}\s', line):
            if current_heading is not None or buf:
                body = '\n'.join(buf).strip()
                full = ((current_heading + '\n' + body) if current_heading else body).strip()
                sections.append({'heading': current_heading or '__top__', 'body': body, 'full': full})
            current_heading = line.strip()
            buf = []
        else:
            buf.append(line)

    if current_heading is not None or buf:
        body = '\n'.join(buf).strip()
        full = ((current_heading + '\n' + body) if current_heading else body).strip()
        sections.append({'heading': current_heading or '__top__', 'body': body, 'full': full})

    return sections

def normalize(text):
    """标准化空白用于比对"""
    text = re.sub(r'[ \t]+$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def content_hash(text):
    return hashlib.md5(normalize(text).encode()).hexdigest()

def build_pattern(old_sec, old_secs, idx):
    """为旧节构建 str_replace 匹配 pattern"""
    h = old_sec['heading']
    body = normalize(old_sec['body'])

    # 如果有下一节，用下一节标题做后缀锚点
    if idx + 1 < len(old_secs):
        next_h = old_secs[idx + 1]['heading']
        if next_h != '__top__':
            return f"{h}...{next_h}"

    # 最后一节：标题 + 正文前两行作为匹配特征
    body_lines = body.split('\n')
    snippet = '\n'.join(body_lines[:2])
    return h + '\n' + snippet if snippet else h

def build_content(new_sec, new_secs, idx):
    """为 modify 构建替换内容（含下一节标题作为新后缀）"""
    h = new_sec['heading']
    body = new_sec['body']

    if h == '__top__':
        content = body
    else:
        content = h + '\n' + body

    # 如果 pattern 用了下一节标题做后缀，content 也必须包含它
    if idx + 1 < len(new_secs):
        next_h = new_secs[idx + 1]['heading']
        if next_h != '__top__':
            content = content.rstrip() + '\n\n' + next_h

    return content

def diff_sections(old_md, new_md):
    """逐节比对，返回变更计划"""
    old_secs = split_sections(old_md)
    new_secs = split_sections(new_md)

    old_map = {s['heading']: s for s in old_secs}
    new_map = {s['heading']: s for s in new_secs}

    changes = []

    for i, sec in enumerate(new_secs):
        h = sec['heading']
        if h in old_map:
            old_idx = old_secs.index(old_map[h])
            if content_hash(old_map[h]['body']) != content_hash(sec['body']):
                changes.append({
                    'type': 'modify',
                    'heading': h,
                    'pattern': build_pattern(old_map[h], old_secs, old_idx),
                    'content': build_content(sec, new_secs, i),
                })
        else:
            prev_h = new_secs[i-1]['heading'] if i > 0 else None
            changes.append({
                'type': 'add',
                'heading': h,
                'content': build_content(sec, new_secs, i),
                'after_heading': prev_h,
            })

    for sec in old_secs:
        if sec['heading'] not in new_map:
            old_idx = old_secs.index(sec)
            changes.append({
                'type': 'delete',
                'heading': sec['heading'],
                'pattern': build_pattern(sec, old_secs, old_idx),
            })

    # 决策：超过 60% 节变更 → 回退 overwrite
    modify_count = len([c for c in changes if c['type'] == 'modify'])
    if len(old_secs) > 0 and modify_count > len(old_secs) * 0.6:
        return {
            'strategy': 'overwrite',
            'reason': f'{modify_count}/{len(old_secs)} 节变更（>60%），回退全量覆盖',
            'changes': changes,
        }

    return {'strategy': 'incremental', 'changes': changes}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Markdown 逐节比对工具')
    parser.add_argument('--prepare', action='store_true', help='预处理模式')
    parser.add_argument('--diff', action='store_true', help='比对模式')
    parser.add_argument('--input', help='源 Markdown 文件')
    parser.add_argument('--output', help='输出文件路径')
    parser.add_argument('--map', help='feishu_doc_map.json 路径')
    parser.add_argument('--old', help='飞书拉取的旧 Markdown')
    parser.add_argument('--new', help='预处理后的新 Markdown')
    args = parser.parse_args()

    if args.prepare:
        with open(args.input, encoding='utf-8') as f:
            text = f.read()
        text = strip_frontmatter(text)
        if args.map:
            url_map = parse_url_map(args.map)
            text = convert_wikilinks(text, url_map)
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"OK: prepared → {args.output}")
        else:
            print(text)

    elif args.diff:
        with open(args.old, encoding='utf-8') as f:
            old_md = f.read()
        with open(args.new, encoding='utf-8') as f:
            new_md = f.read()
        result = diff_sections(old_md, new_md)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    else:
        parser.print_help()

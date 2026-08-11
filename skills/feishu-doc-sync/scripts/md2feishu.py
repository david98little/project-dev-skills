#!/usr/bin/env python3
"""Convert Obsidian Markdown to Feishu docx XML format."""
import re, sys, json, os


def find_image_in_vault(filename, vault_root):
    """Search for an image file in the vault and common directories."""
    search_dirs = [
        vault_root,
        os.path.join(vault_root, 'attachments'),
        os.path.join(vault_root, 'assets'),
        os.path.join(vault_root, 'images'),
    ]
    for d in search_dirs:
        p = os.path.join(d, filename)
        if os.path.isfile(p):
            return os.path.abspath(p)
        # Also search one level deep (e.g. vault/05-Project/...)
        for root, _, files in os.walk(d):
            if filename in files:
                return os.path.join(root, filename)
    return None


def scan_obsidian_images(md_text, vault_root):
    """Find all ![[image.png]] refs and locate their files in vault.
    Returns dict: {filename: absolute_path_or_None}"""
    images = {}
    for match in re.finditer(r'!\[\[([^\]]+)\]\]', md_text):
        filename = match.group(1)
        if filename not in images:
            images[filename] = find_image_in_vault(filename, vault_root)
    return images


def parse_frontmatter(md_text):
    """Extract frontmatter fields. Returns (fm_dict, md_text_without_fm)."""
    fm = {}
    fm_match = re.match(r'^---\n(.*?)\n---', md_text, re.DOTALL)
    if fm_match:
        for line in fm_match.group(1).split('\n'):
            m = re.match(r'^(\S+):\s*(.*)', line)
            if m:
                key = m.group(1)
                val = m.group(2).strip().strip('"').strip("'")
                fm[key] = val
        md_text = re.sub(r'^---\n.*?\n---\n\n?', '', md_text, count=1, flags=re.DOTALL)
    return fm, md_text


def build_version_section(all_versions):
    """Generate XML for version history section. H1 heading, no chapter numbering, table format."""
    if not all_versions:
        return ''
    rows = ['<tr><th>版本</th><th>日期</th><th>更新内容</th></tr>']
    for v in all_versions:
        date = v.get('date', '')
        summary = v.get('summary', '版本更新')
        rows.append(f'<tr><td>v{v["version"]}</td><td>{date}</td><td>{summary}</td></tr>')
    return '<h1>文档版本</h1><table>' + ''.join(rows) + '</table>'


def md2feishu_xml(md_text, title, doc_map=None, versions=None, vault_root=None):
    """Markdown → Feishu XML. doc_map: {vault_rel_path: feishu_url}"""

    # Parse frontmatter
    fm, md_text = parse_frontmatter(md_text)

    # Scan for Obsidian image embeds
    image_map = scan_obsidian_images(md_text, vault_root) if vault_root else {}
    images_used = []  # track which images appear in output (filename, path)
    mermaids_used = []  # track mermaid diagrams for post-processing [(index, raw_code)]

    # Build index: filename → feishu_url for fuzzy match
    name_idx = {}
    if doc_map:
        for path, val in doc_map.items():
            name = os.path.splitext(os.path.basename(path))[0]
            url = val if isinstance(val, str) else val.get('url', '')
            name_idx[name] = url

    def get_url_for_path(target):
        """Get Feishu URL from doc_map, handling both old (str) and new (dict) formats."""
        if not doc_map:
            return None
        val = doc_map.get(target)
        if isinstance(val, str):
            return val
        elif isinstance(val, dict):
            return val.get('url')
        return None

    def resolve_wikilink(text):
        """[[target]] or [[target|label]] → <a href="url">label</a> or plain text"""
        parts = text.split('|', 1)
        target = parts[0].strip()
        label = parts[1].strip() if len(parts) > 1 else target
        url = get_url_for_path(target) or name_idx.get(target)
        if url:
            return f'<a href="{url}">{label}</a>'
        return f'<a>{label}</a>'  # no link found, plain text ref

    def resolve_image_embed(m):
        """![[image.png]] → marker text; track image for post-processing."""
        filename = m.group(1)
        path = image_map.get(filename)
        if filename not in [img['filename'] for img in images_used]:
            images_used.append({'filename': filename, 'path': path})
        if path:
            return f'📷 {filename}'
        return f'📷 {filename}（未找到）'

    def esc(s):
        s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
        s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
        s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img src="\2" alt="\1"/>', s)
        # Obsidian image embed: ![[image.png]] → marker (with image_map tracking)
        s = re.sub(r'!\[\[([^\]]+)\]\]', resolve_image_embed, s)
        # Standard wikilink: [[note]] or [[note|label]]
        s = re.sub(r'\[\[([^\]]+)\]\]', lambda m: resolve_wikilink(m.group(1)), s)
        s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
        return s

    lines = md_text.split('\n')
    xml = [f'<title>{title}</title>']
    i = 0
    skip_until_level = 0  # when >0, skip lines until heading at this level or higher

    while i < len(lines):
        line = lines[i]

        # Check if we should exit skip mode
        if skip_until_level > 0:
            if line.startswith('# ') and skip_until_level >= 1: skip_until_level = 0
            elif line.startswith('## ') and skip_until_level >= 2: skip_until_level = 0
            elif line.startswith('### ') and skip_until_level >= 3: skip_until_level = 0
            # Task list items
            elif re.match(r'^\s*- \[[ x]\]', line):
                i += 1; continue
            i += 1
            if skip_until_level > 0: continue

        # Skip standalone task list items
        if re.match(r'^\s*- \[[ x]\]', line):
            i += 1; continue

        # Code blocks: mermaid → whiteboard, others → pre/code
        code_match = re.match(r'^```(\w*)', line.strip())
        if code_match:
            lang = code_match.group(1).lower()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code = chr(10).join(code_lines)
            if lang == 'mermaid':
                # Use blank placeholder; raw code written later via whiteboard +update (avoids XML escaping)
                mermaids_used.append(code)
                xml.append('<whiteboard type="blank"></whiteboard>')
            else:
                xml.append(f'<pre><code>{esc(code)}</code></pre>')
            continue

        # Headings
        if line.startswith('# '):
            if '待办' in line:
                skip_until_level = 1; i += 1; continue
            xml.append(f'<h1>{esc(line[2:])}</h1>')
        elif line.startswith('## '):
            if '待办' in line:
                skip_until_level = 2; i += 1; continue
            xml.append(f'<h2>{esc(line[3:])}</h2>')
        elif line.startswith('### '):
            if '待办' in line:
                skip_until_level = 3; i += 1; continue
            xml.append(f'<h3>{esc(line[4:])}</h3>')
        elif line.startswith('#### '):
            if '待办' in line:
                skip_until_level = 4; i += 1; continue
            xml.append(f'<h4>{esc(line[5:])}</h4>')

        # Horizontal rule
        elif line.strip() == '---':
            xml.append('<hr/>')

        # Tables
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append(lines[i])
                i += 1
            i -= 1
            is_sep = [bool(re.match(r'^\|[\s\-:|]+\|$', r)) for r in rows]
            data_rows = [r for ri, r in enumerate(rows) if not is_sep[ri]]
            if data_rows:
                has_header = len(data_rows) > 1
                xml.append('<table>')
                for ri, row in enumerate(data_rows):
                    cells = [c.strip() for c in row.split('|')[1:-1]]
                    tag = 'th' if (ri == 0 and has_header) else 'td'
                    xml.append('<tr>' + ''.join(f'<{tag}>{esc(c)}</{tag}>' for c in cells) + '</tr>')
                xml.append('</table>')

        # Callout (blockquote)
        elif line.startswith('>'):
            paragraphs = []
            current = []
            while i < len(lines) and lines[i].startswith('>'):
                qt = lines[i][1:].strip()
                if qt:
                    current.append(qt)
                else:
                    if current:
                        paragraphs.append(' '.join(current))
                        current = []
                i += 1
            if current:
                paragraphs.append(' '.join(current))
            i -= 1
            body = ''.join(f'<p>{esc(p)}</p>' for p in paragraphs)
            xml.append(f'<callout emoji="💡">{body}</callout>')

        # Unordered list
        elif re.match(r'^\s*-\s', line):
            items = []
            while i < len(lines) and re.match(r'^\s*-\s', lines[i]):
                items.append(esc(lines[i].strip()[2:]))
                i += 1
            i -= 1
            xml.append('<ul>' + ''.join(f'<li>{item}</li>' for item in items) + '</ul>')

        # Skip empty lines
        elif line.strip() == '':
            pass

        # Regular paragraph
        else:
            xml.append(f'<p>{esc(line)}</p>')

        i += 1

    # Build version section and insert after title (H1, no chapter numbering, table format)
    all_versions = list(versions) if versions else []
    doc_version = fm.get('version', '')
    doc_date = fm.get('date', '')
    if doc_version and not any(v.get('version') == doc_version for v in all_versions):
        summary = fm.get('version-summary', '初始版本' if not all_versions else '版本更新')
        all_versions.append({'version': doc_version, 'date': doc_date, 'summary': summary})
    version_xml = build_version_section(all_versions)
    if version_xml:
        xml.insert(1, version_xml)  # right after <title>

    return ''.join(xml), images_used, mermaids_used


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Convert Obsidian MD to Feishu XML')
    parser.add_argument('input', help='Input markdown file')
    parser.add_argument('title', help='Document title')
    parser.add_argument('output', help='Output XML file')
    parser.add_argument('--map', help='Feishu doc map JSON file', default=None)
    parser.add_argument('--versions', help='JSON array of previous version objects', default='[]')
    parser.add_argument('--vault-root', help='Vault root directory for finding images', default=None)
    parser.add_argument('--image-output', help='Output JSON file for image manifest', default=None)
    parser.add_argument('--mermaid-output', help='Output JSON file for mermaid code manifest', default=None)
    args = parser.parse_args()

    with open(args.input, encoding='utf-8') as f:
        md = f.read()

    doc_map = None
    if args.map and os.path.exists(args.map):
        with open(args.map, encoding='utf-8') as f:
            doc_map = json.load(f)

    versions = json.loads(args.versions) if args.versions else []

    vault_root = args.vault_root or os.path.dirname(os.path.abspath(args.input))

    result, images, mermaids = md2feishu_xml(md, args.title, doc_map, versions, vault_root)
    with open(args.output, 'w', encoding='utf-8') as f:
        f.write(result)

    # Write image manifest for post-processing
    if args.image_output and images:
        with open(args.image_output, 'w', encoding='utf-8') as f:
            json.dump(images, f, ensure_ascii=False, indent=2)

    # Write mermaid manifest (raw code, one entry per diagram)
    if args.mermaid_output and mermaids:
        with open(args.mermaid_output, 'w', encoding='utf-8') as f:
            json.dump(mermaids, f, ensure_ascii=False, indent=2)

    print(f"OK: {len(result)} bytes → {args.output}")
    if images:
        found = sum(1 for img in images if img['path'])
        print(f"Images: {found}/{len(images)} found ({len(images) - found} missing)")
    if mermaids:
        print(f"Mermaids: {len(mermaids)} diagrams")

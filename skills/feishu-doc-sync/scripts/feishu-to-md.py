#!/usr/bin/env python3
"""
飞书文档 XML → Markdown 转换器
处理表格、grid 布局、callout、代码块、嵌套列表、图片等所有飞书文档块类型。
用法: lark-cli docs +fetch --api-version v2 --doc "TOKEN" --format json | python3 feishu-to-md.py
"""

import sys, json, html, re


def parse_content(raw):
    if isinstance(raw, str):
        data = json.loads(raw)
    else:
        data = raw
    content = data.get("data", data).get("document", {}).get("content", "")
    content = html.unescape(content)
    return Converter().convert(content)


class Buffer:
    """可嵌套的输出缓冲区"""
    def __init__(self, parent=None):
        self.parts = []      # 当前行片段
        self.lines = []      # 已完成的行
        self.parent = parent

    def emit(self, text):
        self.parts.append(text)

    def flush(self):
        """结束当前行，推入 lines"""
        line = "".join(self.parts).strip()
        if line:
            self.lines.append(line)
        self.parts = []

    def text(self):
        """获取完整文本"""
        self.flush()
        return " ".join(self.lines)

    def is_empty(self):
        return not self.parts and not self.lines


class Converter:
    def __init__(self):
        self.root = Buffer()        # 主输出缓冲区
        self.buf = self.root        # 当前活动缓冲区
        self.stack = []             # 标签栈
        self.list_depth = 0

    def convert(self, xml):
        self._walk(xml)
        self.buf.flush()
        text = "\n".join(self.root.lines).strip()
        text = re.sub(r"\n{4,}", "\n\n\n", text)
        return text + "\n"

    def _emit(self, text):
        self.buf.emit(text)

    def _emit_line(self, text):
        """直接追加一整行到当前缓冲区"""
        self.buf.flush()
        self.buf.lines.append(text)

    # ── 缓冲区栈 ──
    def _push_buf(self):
        self.buf = Buffer(parent=self.buf)

    def _pop_buf(self):
        """弹出当前缓冲区，返回其文本内容"""
        text = self.buf.text()
        self.buf = self.buf.parent
        return text

    # ── 上下文 ──
    def _find_ctx(self, ctx_type):
        """在标签栈中查找指定类型的上下文数据"""
        for t, d in reversed(self.stack):
            if t == ctx_type and d is not None:
                return d
        return None

    def _enter_ctx(self, ctx_type, data=None):
        self.stack.append((ctx_type, data))

    def _leave_ctx(self, ctx_type):
        if self.stack and self.stack[-1][0] == ctx_type:
            return self.stack.pop()
        return None

    # ── 主解析循环 ──
    def _walk(self, s):
        i, n = 0, len(s)
        while i < n:
            if s[i] == "<":
                end = s.find(">", i)
                if end == -1:
                    self._emit(s[i:]); break
                tag = s[i+1:end]
                is_close = tag.startswith("/")
                tagname = tag.lstrip("/").split()[0].rstrip("/").lower()
                is_self = tagname in ("br","hr","img","checkbox") or tag.rstrip().endswith("/")

                if is_close:
                    self._close(tagname)
                elif is_self:
                    self._self_close(tagname, tag)
                else:
                    self._open(tagname, tag)
                i = end + 1
            else:
                end = s.find("<", i)
                if end == -1:
                    self._emit(s[i:]); break
                text = s[i:end].strip("\n")
                if text:
                    self._emit(text)
                i = end

    # ── open ──
    def _open(self, tag, full):
        if tag in ("h1","h2","h3","h4","h5","h6","h7","h8","h9"):
            self.buf.flush()
            self._emit(f"\n\n{'#' * int(tag[1])} ")

        elif tag == "title":
            self.buf.flush()
            self._emit("\n# ")

        elif tag == "p":
            pass  # 段落内不主动换行

        elif tag == "b":   self._emit("**")
        elif tag == "em":  self._emit("*")
        elif tag == "del": self._emit("~~")
        elif tag == "code": self._emit("`")
        elif tag == "u":   self._emit("<u>")
        elif tag == "latex": self._emit("$")

        elif tag == "ul":
            self.buf.flush()
            self.list_depth += 1
        elif tag == "ol":
            self.buf.flush()
            self.list_depth += 1
        elif tag == "li":
            self.buf.flush()
            indent = "  " * max(0, self.list_depth - 1)
            prefix = "1. " if self._list_is_ol() else "- "
            self._emit(f"\n{indent}{prefix}")

        elif tag == "blockquote":
            self.buf.flush()
            self._emit("\n\n> ")

        elif tag == "callout":
            self.buf.flush()
            self._emit("\n\n> **📢 ")

        elif tag == "pre":
            self.buf.flush()
            self._emit_line("```")

        elif tag == "checklist":
            pass
        elif tag == "checkbox":
            self.buf.flush()
            checked = "checked" in full
            self._emit(f"\n- [{'x' if checked else ' '}] ")

        elif tag == "table":
            self.buf.flush()
            self._enter_ctx("table", {"rows": [], "header": False})

        elif tag == "thead":
            self._find_ctx("table")["header"] = True

        elif tag == "tr":
            tbl = self._find_ctx("table")
            if tbl:
                tbl["rows"].append([])

        elif tag in ("th", "td"):
            tbl = self._find_ctx("table")
            if tbl and tbl["rows"]:
                tbl["rows"][-1].append("")  # 占位
                self._enter_ctx("cell")
                self._push_buf()  # 创建单元格专用缓冲区

        elif tag in ("colgroup", "col"):
            pass

        elif tag == "grid":
            self.buf.flush()

        elif tag == "column":
            pass

        self.stack.append((tag, None))

    # ── close ──
    def _close(self, tag):
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

        if tag in ("h1","h2","h3","h4","h5","h6","h7","h8","h9","title"):
            self.buf.flush()

        elif tag == "p":
            self.buf.flush()

        elif tag == "b":   self._emit("**")
        elif tag == "em":  self._emit("*")
        elif tag == "del": self._emit("~~")
        elif tag == "code": self._emit("`")
        elif tag == "u":   self._emit("</u>")
        elif tag == "latex": self._emit("$")

        elif tag == "ul":
            self.list_depth = max(0, self.list_depth - 1)
        elif tag == "ol":
            self.list_depth = max(0, self.list_depth - 1)
        elif tag == "li":
            pass

        elif tag == "blockquote":
            self.buf.flush()

        elif tag == "callout":
            self._emit("**")
            self.buf.flush()

        elif tag == "pre":
            self._emit_line("```")

        elif tag in ("checklist", "checkbox"):
            pass

        elif tag in ("th", "td"):
            # 单元格结束：弹出单元格缓冲区，内容写入表格
            cell_text = self._pop_buf()
            tbl = self._find_ctx("table")
            if tbl and tbl["rows"] and tbl["rows"][-1]:
                tbl["rows"][-1][-1] = cell_text
            self._leave_ctx("cell")

        elif tag == "table":
            tbl = self._find_ctx("table")
            if tbl and tbl["rows"]:
                self._render_table(tbl)

        elif tag in ("thead","tbody","tr","colgroup","col"):
            pass

        elif tag == "grid":
            self.buf.flush()

        elif tag == "column":
            self.buf.flush()

    # ── self-close ──
    def _self_close(self, tag, full):
        if tag == "img":
            self.buf.flush()
            name = self._attr(full, "name") or ""
            href = self._attr(full, "href") or ""
            self._emit_line(f"![{name}]({href})")
        elif tag == "br":
            self.buf.flush()
        elif tag == "hr":
            self.buf.flush()
            self._emit_line("---")
        elif tag == "checkbox":
            self.buf.flush()
            checked = "checked" in full
            self._emit_line(f"- [{'x' if checked else ' '}] ")

    # ── 辅助 ──
    def _list_is_ol(self):
        for t, _ in reversed(self.stack):
            if t == "ol": return True
            if t == "ul": return False
        return False

    def _render_table(self, tbl):
        rows = tbl["rows"]
        if not rows:
            return
        max_cols = max(len(r) for r in rows)
        if max_cols == 0:
            return
        for r in rows:
            while len(r) < max_cols:
                r.append("")

        self.root.lines.append("")
        self.root.lines.append("| " + " | ".join(rows[0]) + " |")
        self.root.lines.append("| " + " | ".join(["---"] * max_cols) + " |")

        start = 1 if tbl["header"] else 1
        for r in rows[start:]:
            self.root.lines.append("| " + " | ".join(r) + " |")
        self.root.lines.append("")

    def _attr(self, tag_text, name):
        m = re.search(rf'{name}="([^"]*)"', tag_text)
        return m.group(1) if m else ""


def main():
    raw = sys.stdin.read()
    md = parse_content(raw)
    print(md)


if __name__ == "__main__":
    main()

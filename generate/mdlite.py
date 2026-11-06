"""generate.mdlite - a small, dependency-free Markdown renderer for the project's notes, proofs and docs.

Supported: headings (anchored, collected into a TOC), paragraphs, bullet and numbered lists (nested by indentation), pipe tables, fenced code, block quotes,
horizontal rules, inline code, **bold**, *italic*, [links](url), `#NN` references to catalogued machines, and repo paths in `code` that exist (linked to GitHub or the site).
Everything is HTML-escaped. Not supported (never used in this repository): raw HTML, images, footnotes, setext headings."""
import html, re

def slug(t):
    s = re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>', '', t).lower()).strip('-')
    return s or 'section'

class Renderer:
    def __init__(self, machine_url=None, path_url=None, known=()):
        """machine_url(n) -> href or None;  path_url(repo_relative_path) -> href or None;  known = set of catalogued machine indexes"""
        self.machine_url = machine_url or (lambda n: None); self.path_url = path_url or (lambda p: None); self.known = set(known)
        self.toc = []; self.ids = set()

    # ---------------------------------------------------------------- inline
    def inline(self, text, links=True):
        stash = []
        def put(h): stash.append(h); return '\x00%d\x00' % (len(stash) - 1)
        def code(m):
            c = m.group(1); h = html.escape(c, quote=False)
            if links and re.fullmatch(r'[A-Za-z0-9_./-]+\.(?:md|py|json|c|txt|xlsx)|(?:machines|bb|generate|tools|data|docs|archive)/[A-Za-z0-9_./*-]*', c):
                u = self.path_url(c)
                if u: return put('<a class="path" href="%s"><code>%s</code></a>' % (html.escape(u), h))
            return put('<code>%s</code>' % h)
        text = re.sub(r'`([^`]+)`', code, text)
        def link(m):
            return put('<a href="%s">%s</a>' % (html.escape(m.group(2).strip(), quote=True), self.inline(m.group(1), links=False)))
        if links: text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, text)
        text = html.escape(text, quote=False)
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', text)
        text = re.sub(r'(?<![\w])_(?!\s)([^_]+?)(?<!\s)_(?![\w])', r'<em>\1</em>', text)
        if links:
            def ref(m):
                n = int(m.group(1)); u = self.machine_url(n) if n in self.known else None
                return '<a class="mref" href="%s">#%d</a>' % (html.escape(u), n) if u else m.group(0)
            text = re.sub(r'(?<![\w#&/.])#(\d{1,6})(?![\w])', ref, text)
        return re.sub(r'\x00(\d+)\x00', lambda m: stash[int(m.group(1))], text)

    # ---------------------------------------------------------------- blocks
    def render(self, md, base_level=1, skip_h1=False):
        """-> html.  Headings are shifted so that '#' becomes <h{base_level}>; skip_h1 drops the first level-1 heading (the page supplies its own title)."""
        lines = md.replace('\r\n', '\n').split('\n'); out = []; i = 0; first_h1 = skip_h1
        def para_end(i):
            return i >= len(lines) or not lines[i].strip() or re.match(r'\s*(```|#{1,6} |>|\||---+\s*$|[*+-] |\d+[.)] )', lines[i])
        while i < len(lines):
            ln = lines[i]
            if not ln.strip(): i += 1; continue
            m = re.match(r'\s*```\s*([\w+-]*)', ln)
            if m:
                i += 1; buf = []
                while i < len(lines) and not lines[i].strip().startswith('```'): buf.append(lines[i]); i += 1
                i += 1; out.append('<pre class="code"><code>%s</code></pre>' % html.escape('\n'.join(buf), quote=False)); continue
            m = re.match(r'(#{1,6})\s+(.*?)\s*#*\s*$', ln)
            if m:
                lvl = len(m.group(1)); txt = m.group(2); i += 1
                if lvl == 1 and first_h1: first_h1 = False; continue
                h = min(6, lvl - 1 + base_level + (0 if skip_h1 else 0)) if skip_h1 else min(6, lvl - 1 + base_level)
                base = slug(txt); sid = base; k = 2
                while sid in self.ids: sid = '%s-%d' % (base, k); k += 1
                self.ids.add(sid); self.toc.append((h, sid, re.sub(r'<[^>]+>', '', self.inline(txt, links=False))))
                out.append('<h%d id="%s">%s<a class="anc" href="#%s" aria-label="link to this section">#</a></h%d>' % (h, sid, self.inline(txt), sid, h)); continue
            if re.match(r'\s*(---+|\*\*\*+)\s*$', ln): out.append('<hr>'); i += 1; continue
            if ln.lstrip().startswith('|') and i + 1 < len(lines) and re.match(r'\s*\|?\s*:?-{2,}', lines[i + 1]):
                rows = []
                while i < len(lines) and lines[i].lstrip().startswith('|'): rows.append(lines[i]); i += 1
                out.append(self.table(rows)); continue
            if ln.lstrip().startswith('>'):
                buf = []
                while i < len(lines) and lines[i].lstrip().startswith('>'): buf.append(re.sub(r'^\s*>\s?', '', lines[i])); i += 1
                out.append('<blockquote>%s</blockquote>' % self.render('\n'.join(buf), base_level)); continue
            if re.match(r'\s*([*+-]|\d+[.)])\s+', ln):
                html_, i = self.list(lines, i); out.append(html_); continue
            if ln.strip().startswith('<!--'):
                while i < len(lines) and '-->' not in lines[i]: i += 1
                i += 1; continue
            buf = [ln.strip()]; i += 1
            while not para_end(i): buf.append(lines[i].strip()); i += 1
            out.append('<p>%s</p>' % self.inline(' '.join(buf)))
        return '\n'.join(out)

    def table(self, rows):
        cells = lambda r: [c.strip() for c in re.sub(r'^\s*\||\|\s*$', '', r).split('|')]
        head = cells(rows[0]); align = []
        for c in cells(rows[1]): align.append('right' if c.endswith(':') and not c.startswith(':') else 'center' if c.startswith(':') and c.endswith(':') else '')
        h = '<div class="tw"><table><thead><tr>%s</tr></thead><tbody>' % ''.join('<th%s>%s</th>' % (' style="text-align:%s"' % align[k] if k < len(align) and align[k] else '', self.inline(c)) for k, c in enumerate(head))
        for r in rows[2:]:
            cs = cells(r); cs += [''] * (len(head) - len(cs))
            h += '<tr>%s</tr>' % ''.join('<td%s>%s</td>' % (' style="text-align:%s"' % align[k] if k < len(align) and align[k] else '', self.inline(c)) for k, c in enumerate(cs))
        return h + '</tbody></table></div>'

    def list(self, lines, i):
        """one (possibly nested) list starting at lines[i]; returns (html, next index)"""
        mk = re.compile(r'(\s*)([*+-]|\d+[.)])\s+(.*)')
        m0 = mk.match(lines[i]); indent = len(m0.group(1)); ordered = m0.group(2)[0].isdigit()
        tag = 'ol' if ordered else 'ul'; items = []
        while i < len(lines):
            m = mk.match(lines[i])
            if not m or len(m.group(1)) < indent or (len(m.group(1)) == indent and m.group(2)[0].isdigit() != ordered): break
            if len(m.group(1)) > indent: break
            body = [m.group(3)]; i += 1; sub = ''
            while i < len(lines):
                l = lines[i]
                if not l.strip():
                    j = i + 1
                    while j < len(lines) and not lines[j].strip(): j += 1
                    if j < len(lines) and (len(lines[j]) - len(lines[j].lstrip())) > indent and not re.match(r'\s*```', lines[j]): i = j; continue
                    break
                ind = len(l) - len(l.lstrip())
                if mk.match(l) and ind > indent: s, i = self.list(lines, i); sub += s; continue
                if mk.match(l) and ind <= indent: break
                if ind > indent and not l.lstrip().startswith(('```', '|', '#')): body.append(l.strip()); i += 1; continue
                break
            items.append('<li>%s%s</li>' % (self.inline(' '.join(body)), sub))
        return '<%s>%s</%s>' % (tag, ''.join(items), tag), i

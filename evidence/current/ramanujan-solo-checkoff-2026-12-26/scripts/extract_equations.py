#!/usr/bin/env python3
"""Extract every equation of Ramanujan's individually authored papers (Collected Papers 1-30), verbatim.

Input : raw/ramNN.html  (pages of ramanujan.sirinudi.org as fetched; the TeX of each formula sits in
        <script type="math/tex"> elements, which is what the site's author typed)
Output: ramanujan_solo_equations.csv  one row per displayed equation and per inline relation, TeX verbatim
        ramanujan_solo_papers.csv     one row per paper with counts
No prose is carried over: only the formula text, its label, the section number it stands in, and where it is.
"""
import csv, hashlib, html, re, sys
from html.parser import HTMLParser

RAW = sys.argv[1] if len(sys.argv) > 1 else 'raw'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'

REL = re.compile(r'(=|\\equiv|\\sim|\\approx|\\leq?(?![a-zA-Z])|\\geq?(?![a-zA-Z])|<|>|\\neq?(?![a-zA-Z])|\\to(?![a-zA-Z])|\\rightarrow|\\asymp|\\propto|\\lt(?![a-zA-Z])|\\gt(?![a-zA-Z]))')


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0            # depth inside a MathJax-rendered element (not the author's text)
        self.stack = []          # (tag, is_skip_root)
        self.in_script = None    # 'inline' | 'display' | 'other'
        self.buf = []
        self.items = []          # ('text', s) | ('inline', tex) | ('display', tex)
        self.title = ''
        self.journal = ''
        self.cls_stack = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get('class', '') or ''
        if tag == 'script':
            t = a.get('type', '')
            self.in_script = 'display' if 'mode=display' in t else ('inline' if t.startswith('math/tex') else 'other')
            self.buf = []
            return
        if tag in ('br', 'img', 'meta', 'link', 'hr'):
            return
        root = (cls.startswith('MathJax') or cls.startswith('MJX') or a.get('id', '').startswith('MathJax'))
        if root or self.skip:
            self.skip += 1
        self.stack.append((tag, cls))
        if tag in ('p', 'div') and not self.skip:
            self.items.append(('text', '\n'))

    def handle_endtag(self, tag):
        if tag == 'script':
            tex = ''.join(self.buf)
            if self.in_script in ('inline', 'display'):
                self.items.append((self.in_script, tex))
            self.in_script = None
            return
        if tag in ('br', 'img', 'meta', 'link', 'hr'):
            return
        # pop to the matching tag
        while self.stack:
            t, cls = self.stack.pop()
            if self.skip:
                self.skip -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if self.in_script:
            self.buf.append(data)
            return
        if self.skip:
            return
        cls = self.stack[-1][1] if self.stack else ''
        if cls == 'arttitle':
            self.title += data
        elif cls == 'journal':
            self.journal += data
        self.items.append(('text', data))


def labels_of(tex):
    labs = re.findall(r'\\tag\*?\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', tex)
    labs = [re.sub(r'^\(|\)[,.;]?$', '', l.strip()) for l in labs]
    # array-style labels "(1) & ..." at row starts, and \eqno
    for m in re.finditer(r'(?:^|\\\\)\s*\((\d+(?:\.\d+)*[a-z\']*)\)\s*&', tex):
        labs.append(m.group(1))
    for m in re.finditer(r'\\eqno\{?\s*\(([^)]*)\)', tex):
        labs.append(m.group(1))
    out = []
    for l in labs:
        if l and l not in out:
            out.append(l)
    return out


def autonum(tex, c):
    """The numbers MathJax's AMS auto-numbering gives this display (the site sets autoNumber: "AMS"):
    one per unstarred equation/multline, one per row of an unstarred eqnarray/align/gather without
    \\nonumber, \\notag or \\tag."""
    labs = []
    m = re.match(r'\\begin\{(equation|eqnarray|align|gather|multline)\}', tex)
    if not m:
        return labs, c
    e = m.group(1)
    if e in ('equation', 'multline'):
        if '\\nonumber' in tex or '\\notag' in tex or '\\tag' in tex:
            return labs, c
        return [str(c + 1)], c + 1
    body = re.sub(r'\\begin\{%s\}|\\end\{%s\}' % (e, e), '', tex)
    depth, cur, parts = 0, '', []
    for t in re.split(r'(\\begin\{[a-z*]+\}|\\end\{[a-z*]+\}|\\\\)', body):
        if t.startswith('\\begin'):
            depth += 1; cur += t
        elif t.startswith('\\end'):
            depth -= 1; cur += t
        elif t == '\\\\' and depth == 0:
            parts.append(cur); cur = ''
        else:
            cur += t
    parts.append(cur)
    for part in parts:
        if not part.strip() or '\\nonumber' in part or '\\notag' in part or '\\tag' in part:
            continue
        c += 1
        labs.append(str(c))
    return labs, c


def extract(n):
    h = open(f'{RAW}/ram{n:02d}.html', encoding='utf-8').read()
    p = Page()
    p.feed(h)
    rows = []
    section = ''
    seq = 0
    counter = 0
    pending = ''   # trailing text, to find a section number that opens a paragraph
    for kind, s in p.items:
        if kind == 'text':
            pending += s
            for m in re.finditer(r'(?:^|\n)\s*(\d{1,2})\.\s', pending):
                section = m.group(1)
            if len(pending) > 400:
                pending = pending[-200:]
            continue
        tex = s.strip()
        if not tex:
            continue
        if kind == 'display':
            seq += 1
            auto, counter = autonum(tex, counter)
            labs = labels_of(tex) + [a for a in auto]
            rows.append(dict(paper=n, seq=seq, kind='display', section=section,
                             label='; '.join(labs), tex=tex))
        else:
            if REL.search(tex):
                seq += 1
                rows.append(dict(paper=n, seq=seq, kind='inline', section=section, label='', tex=tex))
        pending += ' '
    return p.title.strip(), ' '.join(p.journal.split()), rows, hashlib.sha256(h.encode()).hexdigest()


def main():
    allrows, papers = [], []
    for n in range(1, 31):
        title, journal, rows, sha = extract(n)
        nd = sum(1 for r in rows if r['kind'] == 'display')
        ni = len(rows) - nd
        nl = sum(1 for r in rows if r['label'])
        papers.append(dict(paper=n, title=title, journal=journal, displayed=nd, inline_relations=ni,
                           labelled=nl, source=f'https://ramanujan.sirinudi.org/Volumes/published/ram{n:02d}.html',
                           page_sha256=sha))
        allrows += rows
    with open(f'{OUT}/ramanujan_solo_equations.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['id', 'paper', 'seq', 'kind', 'section', 'label', 'tex'])
        w.writeheader()
        for r in allrows:
            r = dict(r)
            r['id'] = f"R{r['paper']:02d}-{r['seq']:04d}"
            r['tex'] = ' '.join(r['tex'].split())
            w.writerow(r)
    with open(f'{OUT}/ramanujan_solo_papers.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(papers[0].keys()))
        w.writeheader()
        w.writerows(papers)
    print(f"{'paper':>5} {'displayed':>9} {'inline':>7} {'labelled':>8}  title")
    for p in papers:
        print(f"{p['paper']:>5} {p['displayed']:>9} {p['inline_relations']:>7} {p['labelled']:>8}  {p['title'][:70]}")
    print('total displayed', sum(p['displayed'] for p in papers), 'inline relations',
          sum(p['inline_relations'] for p in papers), 'rows', len(allrows))


if __name__ == '__main__':
    main()

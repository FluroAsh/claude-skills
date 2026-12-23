#!/usr/bin/env python3
"""Keep a vault note's body links in standard Markdown with note-relative paths, so the note
navigates in a plain Markdown viewer as well as in Obsidian.

- converts [[wikilinks]] and image ![[embeds]] (keeps a width: ![name|560](…))
- re-points standard links whose target moved, when one file in the vault has that name
- lists links to a heading (or ^block) its target note doesn't have
- leaves frontmatter, code, non-image embeds and anything it cannot resolve to one file, and lists those

usage: note_links.py [--write] <note or folder>...      (dry run without --write)
The vault root is the nearest parent folder holding `.obsidian`.
"""
import collections, os, re, sys
from urllib.parse import quote, unquote

IMAGES = {'.png', '.svg', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.avif'}   # what Obsidian embeds as an image
# shortcut: an indented code block is not recognised as code, fence the example if a note needs one
TOKEN = re.compile(
    r'(?P<code>(?P<fence>`{3,}|~{3,}).*?(?P=fence)|(?P<tick>`+)(?!`)[^\n]+?(?<!`)(?P=tick)(?!`))'   # returned untouched
    r'|(?P<embed>!?)\[\[(?P<wiki>[^\]\n]+)\]\]'
    r'|(?P<open>!?\[[^\]\n]*\]\()(?P<href>[^)\s<>]+)\)',
    re.S)
FRONTMATTER = re.compile(r'﻿?---\r?\n.*?\r?\n---\r?\n', re.S)

def build_index(vault):
    idx = collections.defaultdict(list)
    for d, dirs, files in os.walk(vault):
        dirs[:] = [x for x in dirs if not x.startswith('.')]
        for f in files:
            idx[f.lower()].append(os.path.join(d, f).replace(os.sep, '/'))
    return idx

def resolve(idx, name, log, miss, shown):
    """The one file a name or partial path points at. None or several: no guess, and it is listed."""
    hits = []
    for key in (name.lower(), name.lower() + '.md'):
        hits = [h for h in idx.get(key.rsplit('/', 1)[-1], []) if h.lower().endswith('/' + key)]
        if hits:
            break
    if len(hits) == 1:
        return hits[0]
    log['kept: ambiguous' if hits else miss].append(shown + (f' ({len(hits)} files share the name)' if hits else ''))

def rel(path, note_dir):
    return quote(os.path.relpath(path, note_dir).replace(os.sep, '/'))

def plain(heading):
    return re.sub(r'[\W_]+', '', heading).lower()       # Obsidian ignores punctuation when it matches a heading

def has_anchor(text, anchor):
    last = unquote(anchor).split('#')[-1]                # [[note#H1#H2]] points at H2
    text = re.sub(r'(?ms)^(`{3,}|~{3,}).*?^\1', '', text)
    if last.startswith('^'):
        return re.search(re.escape(last) + r'[ \t]*\r?$', text, re.M) is not None
    return plain(last) in {plain(h) for h in re.findall(r'^(?:> ?)*#{1,6} +(.+?)\r?$', text, re.M)}

def missing_headings(path):
    """The note's links whose file exists but whose heading doesn't."""
    def read(p):
        with open(p, encoding='utf-8') as f: return f.read()
    text = read(path); body = text[len((FRONTMATTER.match(text) or [''])[0]):]; out = []
    for m in TOKEN.finditer(body):
        href = m.group('href')
        if not href or href.startswith('/') or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:', href): continue
        target, _, anchor = href.partition('#')
        file = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(path)), unquote(target))) if target else path
        if anchor and file.endswith('.md') and os.path.isfile(file) and not has_anchor(read(file), anchor):
            out.append(href)
    return out

def convert(text, idx, note_dir, log, exists=os.path.exists):
    m = FRONTMATTER.match(text)
    head = m.group(0) if m else ''
    text = text[len(head):]

    def wikilink(m):
        embed, body = m.group('embed'), m.group('wiki')
        pipe = '\\|' if '\\|' in body else '|'           # keep the escape a table cell needs
        target, _, alias = body.replace('\\|', '|').partition('|')
        name, _, anchor = target.partition('#')
        frag = '#' + quote(anchor, safe='#') if anchor else ''
        if not name:                                      # [[#Heading]]: same note
            return f'[{alias or anchor}]({frag})'
        if embed and os.path.splitext(name)[1].lower() not in IMAGES:
            log['kept: non-image embed'].append(body); return m.group(0)
        path = resolve(idx, name, log, 'kept: unresolved', body)
        if not path:
            return m.group(0)
        href = rel(path, note_dir) + frag
        if embed:
            label = os.path.splitext(os.path.basename(name))[0]
            if re.fullmatch(r'\d+(x\d+)?', alias): label += pipe + alias   # Obsidian reads ![alt|300](…) as a width
            elif alias: label = alias
            log['embeds'].append(1); return f'![{label}]({href})'
        log['links'].append(1)
        return f'[{alias or name + (" > " + anchor if anchor else "")}]({href})'

    def standard(m):
        href = m.group('href')
        if href.startswith(('#', '/')) or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:', href):
            return m.group(0)
        target, sep, anchor = href.partition('#')
        if exists(os.path.normpath(os.path.join(note_dir, unquote(target)))):
            return m.group(0)
        path = resolve(idx, os.path.basename(unquote(target)), log, 'broken', href)
        if not path:
            return m.group(0)
        log['repaired'].append(href)
        return f'{m.group("open")}{rel(path, note_dir)}{sep}{anchor})'

    def sub(m):
        if m.group('code'): return m.group('code')
        return wikilink(m) if m.group('wiki') else standard(m)
    return head + TOKEN.sub(sub, text)

def selfcheck():
    idx = {'a.md': ['/v/x/a.md'], 'd.md': ['/v/x/d.md', '/v/y/d.md'], 'p.svg': ['/v/att/p.svg'], 'b.base': ['/v/b.base']}
    src = ('---\nr: "[[a]]"\n---\n[[a]] [[a\\|b]] [[a#H h]] ![[p.svg]] ![[p.svg|300]] | ![[p.svg\\|300]] | '
           '[[#Top]] [[zz]] `[[a]]` ``[[a]] ` ``  ![[b.base]] [[b.base|B]] [t](../old/a.md#H) ![p|9](gone/p.svg) '
           '[w](https://x.y/a.md) [g](nope.md) [[d]] [[y/d]] [m](old/d.md)\n````\n```\n[[a]]\n```\n````\n')
    want = ('---\nr: "[[a]]"\n---\n[a](a.md) [b](a.md) [a > H h](a.md#H%20h) ![p](../att/p.svg) ![p|300](../att/p.svg) | '
            '![p\\|300](../att/p.svg) | [Top](#Top) [[zz]] `[[a]]` ``[[a]] ` ``  ![[b.base]] [B](../b.base) [t](a.md#H) ![p|9](../att/p.svg) '
            '[w](https://x.y/a.md) [g](nope.md) [[d]] [y/d](../y/d.md) [m](old/d.md)\n````\n```\n[[a]]\n```\n````\n')
    nothing = lambda p: False
    log = collections.defaultdict(list)
    got = convert(src, idx, '/v/x', log, nothing)
    assert got == want, got
    assert log['broken'] == ['nope.md'] and len(log['repaired']) == 2 and len(log['kept: ambiguous']) == 2, dict(log)
    assert convert(got, idx, '/v/x', collections.defaultdict(list), nothing) == got   # a second run changes nothing
    crlf = '﻿---\r\nr: "[[a]]"\r\n---\r\n'
    assert convert(crlf + '[[a]]', idx, '/v/x', log, nothing) == crlf + '[a](a.md)'
    note = '# A9 · The backend\'s 409\n```\n# no\n```\n- item ^b1\n> ## In a callout\n'
    assert has_anchor(note, 'A9%20%C2%B7%20The%20backend%27s%20409') and has_anchor(note, 'x#In%20a%20callout') and has_anchor(note, '^b1')
    assert not has_anchor(note, 'A9') and not has_anchor(note, 'no') and not has_anchor(note, '^b2')

def vault_of(path):
    d = os.path.abspath(path)
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, '.obsidian')): return d
        d = os.path.dirname(d)
    sys.exit(f'no vault (.obsidian) above {path}')

if __name__ == '__main__':
    selfcheck()
    args = sys.argv[1:]; write = '--write' in args; targets = [a for a in args if a != '--write']
    if not targets: sys.exit(__doc__)
    for t in targets:
        if not os.path.exists(t): sys.exit(f'no such note or folder: {t}')
    idx = build_index(vault_of(targets[0])); log = collections.defaultdict(list); notes = []; changed = 0
    for t in targets:
        if os.path.isfile(t): notes.append(t); continue
        for d, dirs, files in os.walk(t):
            dirs[:] = [x for x in dirs if not x.startswith('.')]
            notes += [os.path.join(d, f) for f in files if f.endswith('.md')]
    for p in sorted(notes):
        read_at = os.stat(p).st_mtime_ns
        with open(p, encoding='utf-8', newline='') as f: old = f.read()
        new = convert(old, idx, os.path.dirname(os.path.abspath(p)), log)
        if new == old: continue
        if write and os.stat(p).st_mtime_ns != read_at:
            log['skipped: edited while this ran'].append(p); continue
        changed += 1
        # written in place: a synced vault tracks the file itself, and replacing it by rename swaps that file for a new one
        if write:
            with open(p, 'w', encoding='utf-8', newline='') as f: f.write(new)
    for p in notes: log['no such heading'] += [f'{os.path.basename(p)}: {h}' for h in missing_headings(p)]
    print(('wrote' if write else 'dry run:'), f'{changed} of {len(notes)} notes; converted {len(log["links"])} links and '
          f'{len(log["embeds"])} embeds, repaired {len(log["repaired"])}')
    for k in ('kept: unresolved', 'broken', 'no such heading', 'kept: non-image embed', 'kept: ambiguous', 'skipped: edited while this ran'):
        c = collections.Counter(log[k])
        if c: print(f'{k}: {sum(c.values())}')
        for v, n in c.most_common(): print(f'   {n}x {v}')

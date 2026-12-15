#!/usr/bin/env python3
"""Keep a vault note's body links in standard Markdown with note-relative paths, so the note
navigates in a plain Markdown viewer as well as in Obsidian.

- converts [[wikilinks]] and image ![[embeds]] (keeps a width: ![name|560](…))
- re-points standard links whose target moved, by file name
- leaves frontmatter, code, non-image embeds and anything it cannot resolve, and lists those

usage: note_links.py [--write] <note or folder>...      (dry run without --write)
The vault root is the nearest parent folder holding `.obsidian`.
"""
import collections, os, re, sys
from urllib.parse import quote, unquote

IMAGES = {'.png', '.svg', '.jpg', '.jpeg', '.gif', '.webp'}
TOKEN = re.compile(
    r'(```.*?```|~~~.*?~~~|`[^`\n]+`)'            # 1: code, returned untouched
    r'|(!?)\[\[([^\]\n]+)\]\]'                    # 2, 3: wikilink or embed
    r'|(!?\[[^\]\n]*\]\()([^)\s<>]+)\)',          # 4, 5: standard link or image
    re.S)

def build_index(vault):
    idx = collections.defaultdict(list)
    for d, dirs, files in os.walk(vault):
        dirs[:] = [x for x in dirs if not x.startswith('.')]
        for f in files:
            idx[f.lower()].append(os.path.join(d, f))
    return idx

def closest(idx, name, note_dir, log):
    """A bare name can match several files: take the one nearest the note, and say so."""
    hits = []
    for key in (name.lower(), name.lower() + '.md'):
        hits = [h for h in idx.get(os.path.basename(key), []) if h.lower().endswith('/' + key)]
        if hits:
            break
    if not hits:
        return None
    path = min(hits, key=lambda h: (len(os.path.relpath(h, note_dir).split(os.sep)), h))
    if len(hits) > 1:
        log['ambiguous'].append(f'{name} -> {os.path.relpath(path, note_dir)} ({len(hits)} candidates)')
    return path

def convert(text, idx, note_dir, log, exists=os.path.exists):
    head = ''
    if text.startswith('---\n') and '\n---\n' in text[4:]:
        i = text.index('\n---\n', 4) + 5
        head, text = text[:i], text[i:]

    def wikilink(m):
        embed, body = m.group(2), m.group(3)
        pipe = '\\|' if '\\|' in body else '|'           # keep the escape a table cell needs
        target, _, alias = body.replace('\\|', '|').partition('|')
        name, _, anchor = target.partition('#')
        frag = '#' + quote(anchor, safe='#') if anchor else ''
        if not name:                                      # [[#Heading]]: same note
            return f'[{alias or anchor}]({frag})'
        if embed and os.path.splitext(name)[1].lower() not in IMAGES:
            log['kept: non-image embed'].append(body); return m.group(0)
        path = closest(idx, name, note_dir, log)
        if not path:
            log['kept: unresolved'].append(body); return m.group(0)
        href = quote(os.path.relpath(path, note_dir)) + frag
        if embed:
            label = os.path.splitext(os.path.basename(name))[0]
            if re.fullmatch(r'\d+(x\d+)?', alias): label += pipe + alias   # Obsidian reads ![alt|300](…) as a width
            elif alias: label = alias
            log['embeds'].append(1); return f'![{label}]({href})'
        log['links'].append(1)
        return f'[{alias or name + (" > " + anchor if anchor else "")}]({href})'

    def standard(m):
        href = m.group(5)
        if href.startswith(('#', '/')) or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:', href):
            return m.group(0)
        target, sep, anchor = href.partition('#')
        if exists(os.path.normpath(os.path.join(note_dir, unquote(target)))):
            return m.group(0)
        path = closest(idx, os.path.basename(unquote(target)), note_dir, log)
        if not path:
            log['broken'].append(href); return m.group(0)
        log['repaired'].append(href)
        return f'{m.group(4)}{quote(os.path.relpath(path, note_dir))}{sep}{anchor})'

    def sub(m):
        if m.group(1): return m.group(1)
        return wikilink(m) if m.group(3) else standard(m)
    return head + TOKEN.sub(sub, text)

def selfcheck():
    idx = {'a.md': ['/v/x/a.md', '/v/y/a.md'], 'p.svg': ['/v/att/p.svg'], 'b.base': ['/v/b.base']}
    src = ('---\nr: "[[a]]"\n---\n[[a]] [[a\\|b]] [[a#H h]] ![[p.svg]] ![[p.svg|300]] | ![[p.svg\\|300]] | '
           '[[#Top]] [[zz]] `[[a]]` ![[b.base]] [[b.base|B]] [t](../old/a.md#H) ![p|9](gone/p.svg) '
           '[w](https://x.y/a.md) [g](nope.md)\n```\n[[a]]\n```\n')
    want = ('---\nr: "[[a]]"\n---\n[a](a.md) [b](a.md) [a > H h](a.md#H%20h) ![p](../att/p.svg) ![p|300](../att/p.svg) | '
            '![p\\|300](../att/p.svg) | [Top](#Top) [[zz]] `[[a]]` ![[b.base]] [B](../b.base) [t](a.md#H) ![p|9](../att/p.svg) '
            '[w](https://x.y/a.md) [g](nope.md)\n```\n[[a]]\n```\n')
    nothing = lambda p: False
    log = collections.defaultdict(list)
    got = convert(src, idx, '/v/x', log, nothing)
    assert got == want, got
    assert log['broken'] == ['nope.md'] and len(log['repaired']) == 2, dict(log)
    assert convert(got, idx, '/v/x', collections.defaultdict(list), nothing) == got   # a second run changes nothing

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
    idx = build_index(vault_of(targets[0])); log = collections.defaultdict(list); notes = []; changed = 0
    for t in targets:
        if os.path.isfile(t): notes.append(t); continue
        for d, dirs, files in os.walk(t):
            dirs[:] = [x for x in dirs if not x.startswith('.')]
            notes += [os.path.join(d, f) for f in files if f.endswith('.md')]
    for p in sorted(notes):
        old = open(p).read(); new = convert(old, idx, os.path.dirname(os.path.abspath(p)), log)
        if new != old:
            changed += 1
            if write: open(p, 'w').write(new)
    print(('wrote' if write else 'dry run:'), f'{changed} of {len(notes)} notes; converted {len(log["links"])} links and '
          f'{len(log["embeds"])} embeds, repaired {len(log["repaired"])}')
    for k in ('kept: unresolved', 'broken', 'kept: non-image embed', 'ambiguous'):
        c = collections.Counter(log[k])
        if c: print(f'{k}: {sum(c.values())}')
        for v, n in c.most_common(40): print(f'   {n}x {v}')

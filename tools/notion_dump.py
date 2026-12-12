#!/usr/bin/env python3
"""Public Notion page -> readable dump with ALL chunks and hyperlinks."""
import json, sys, urllib.request

SITE = 'https://ripe-syrup-5b9.notion.site/api/v3/loadPageChunk'

def load_chunk(page_id, cursor=None, n=0):
    body = {"pageId": page_id, "limit": 200, "cursor": cursor or {"stack": []},
            "chunkNumber": n, "verticalColumns": False}
    req = urllib.request.Request(SITE, data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json',
                                          'User-Agent': 'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(req, timeout=60))

def load_all(page_id):
    blocks = {}
    cursor = None
    for n in range(12):
        d = load_chunk(page_id, cursor, n)
        blocks.update(d['recordMap'].get('block', {}))
        cursor = d.get('cursor')
        if not cursor or not cursor.get('stack'):
            break
    return blocks

def rt(prop):
    """render rich text, keeping links as [text](url)"""
    if not prop:
        return ''
    out = []
    for seg in prop:
        if not isinstance(seg, list) or not seg:
            continue
        txt = str(seg[0])
        link = None
        if len(seg) > 1 and isinstance(seg[1], list) and seg[1]:
            first = seg[1][0]
            if isinstance(first, str):
                link = first
            elif isinstance(first, list) and len(first) > 1:
                link = first[1]
        if link and str(link).startswith('http'):
            out.append('[%s](%s)' % (txt, link))
        else:
            out.append(txt)
    return ''.join(out)

def dump(page_id, maxdepth=14):
    blocks = load_all(page_id)
    lines = []
    seen = set()
    def walk(cid, depth=0):
        if cid in seen or depth > maxdepth:
            return
        seen.add(cid)
        v = (blocks.get(cid) or {}).get('value', {}).get('value')
        if not v:
            return
        t = v.get('type'); props = v.get('properties') or {}
        title = rt(props.get('title'))
        if t == 'page':
            lines.append('  ' * depth + '(subpage) ' + title)
            return
        if t == 'table_row':
            cells = [rt(c) for c in (props.get('title') or [])]
            lines.append('  ' * depth + '| ' + ' | '.join(cells))
            return
        if title or t in ('divider',):
            lines.append('  ' * depth + ('─────' if t == 'divider' else '[%s] %s' % (t, title)))
        for c in v.get('content') or []:
            walk(c, depth + 1)
    root = (blocks.get(page_id) or {}).get('value', {}).get('value')
    if not root:
        return 'PAGE LOAD FAIL (%d blocks)' % len(blocks)
    lines.append('TITLE: ' + rt((root.get('properties') or {}).get('title')))
    for cid in root.get('content') or []:
        walk(cid, 1)
    return '\n'.join(lines)

if __name__ == '__main__':
    pid = sys.argv[1]
    if len(pid) == 32:
        pid = '%s-%s-%s-%s-%s' % (pid[:8], pid[8:12], pid[12:16], pid[16:20], pid[20:])
    text = dump(pid)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w', encoding='utf-8').write(text)
        print('saved', sys.argv[2], len(text), 'chars', text.count('\n'), 'lines')
    else:
        print(text)

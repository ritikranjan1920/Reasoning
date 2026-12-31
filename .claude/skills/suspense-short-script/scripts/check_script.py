#!/usr/bin/env python3
"""Measures a Short script written as a markdown table | Time | On screen | Dialogue |.

usage: check_script.py script.md [--target 60 or 60-80] [--action 10] [--wpm 150] [--reveal 0:54] [--secret "word,two words"] [--maxline 12]
Counts only what is spoken: names, (stage directions) and rows in other tables are left out."""
import argparse, re, sys

a = argparse.ArgumentParser(); a.add_argument('file'); a.add_argument('--target', default='60'); a.add_argument('--action', type=float, default=10); a.add_argument('--wpm', type=float, default=150)
a.add_argument('--reveal'); a.add_argument('--secret', default=''); a.add_argument('--maxline', type=int, default=12); o = a.parse_args()
lo, hi = ([float(x) for x in o.target.split('-')] * 2)[:2]; lo, hi = (lo * .9, hi * 1.1) if lo == hi else (lo * .95, hi * 1.03)
secs = lambda t: int(t.split(':')[0]) * 60 + int(t.split(':')[1])
words = lambda s: re.findall(r"[^\W_]+(?:['’-][^\W_]+)*", s)

rows, dcol, scol = [], None, None
for line in open(o.file, encoding='utf-8'):
    if not line.strip().startswith('|'): dcol = None if not line.strip() or not line.startswith('|') else dcol; continue
    c = [x.strip() for x in re.split(r'(?<!\\)\|', line.strip().strip('|'))]; low = [x.lower().strip('* ') for x in c]
    if 'dialogue' in low: dcol = low.index('dialogue'); scol = next((i for i, x in enumerate(low) if x.startswith(('on screen', 'screen', 'picture', 'visual'))), None); continue
    if dcol is None or len(c) <= dcol: continue
    m = re.search(r'(\d+:\d\d)', c[0])
    if m: rows.append((m.group(1), secs(m.group(1)), c[scol] if scol is not None else '', c[dcol]))
if not rows: sys.exit('No rows found. The table needs a "Time" column (0:21) and a column called "Dialogue".')

def lines(cell):  # -> [(name, spoken words)]
    out = []
    for part in re.split(r'<br\s*/?>|\s/\s(?=\**[^:/|]{1,28}:)', cell):
        part = re.sub(r'\*?\([^)]*\)\*?', ' ', part).replace('*', ''); m = re.match(r'\s*([^:]{1,28}):\s*(.*)', part); name, said = (m.group(1).strip(), m.group(2)) if m else ('(voice)', part)
        if words(said): out.append((name, said.strip()))
    return out

total, by, notes, says = 0, {}, [], []
for i, (t, s, screen, cell) in enumerate(rows):
    n = 0
    for name, said in lines(cell):
        k = len(words(said)); n += k; by[name] = by.get(name, 0) + k; says.append((t, s, said))
        for piece in re.split(r'(?<=[.!?…])\s+', said):
            if len(words(piece)) > o.maxline: notes.append(f'{t}  long line ({len(words(piece))} words): "{piece}"')
    total += n
    if i + 1 < len(rows):
        room = rows[i + 1][1] - s
        if room > 0 and n / room > o.wpm / 60 * 1.35: notes.append(f'{t}  too full: {n} words in {room} s, room for about {round(room * o.wpm / 60)}')
length = total / o.wpm * 60 + o.action; off = length - hi if length > hi else length - lo if length < lo else 0
print(f'Rows: {len(rows)}   Spoken words: {total}   Estimated length: {length:.0f} s ({total / o.wpm * 60:.0f} s speech at {o.wpm:.0f} words a minute + {o.action:.0f} s action)')
print(f'Target {o.target} s: ' + (('OK' + (' (a longer Short: does every extra beat change what the viewer believes, and does it end on a cliffhanger?)' if length > 67 else '')) if not off else f'{"too long" if off > 0 else "too short"}, {"cut" if off > 0 else "add"} about {round(abs(off) * o.wpm / 60)} words'))
print('Who speaks: ' + ', '.join(f'{k} {v}' for k, v in sorted(by.items(), key=lambda x: -x[1])))
if says[0][1] > 3: notes.insert(0, f'slow start: the first words come at {says[0][0]}')
if o.reveal:
    r = secs(o.reveal); end = max(length, rows[-1][1] + 2); print(f'Reveal at {o.reveal} = {100 * r / end:.0f}% of the Short' + ('' if r / end >= (.82 if length <= 67 else .77) else '   EARLY: aim for the last 10 to 18%, or up to 23% with a cliffhanger in a longer Short'))
    marks = [x.strip().lower() for x in o.secret.split(',') if x.strip()] + ['???']
    for t, s, screen, cell in rows:
        if s < r:
            for w in marks:
                for where, txt in (('on screen', screen), ('dialogue', cell)):
                    if w in txt.lower(): notes.append(f'{t}  POSSIBLE LEAK before the reveal, {where}: "{w}"')
print('\n'.join(['', 'To look at:'] + ['- ' + x for x in notes]) if notes else '\nNothing to fix in length, line size or leaked words.')
print('\nThe checker sees words only. Leaks in colour, sound, faces, title and thumbnail need your own eyes.')

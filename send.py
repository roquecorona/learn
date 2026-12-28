#!/usr/bin/env python3
"""Sends a progress update from a live lesson chat to the learning app.

  python3 send.py CODE WHERE KIND [--part l6,l7] [--n 4] [--right id,id] [--missed id,id] [--done] [--half]

CODE   the app code in the start message.   WHERE  ela12 or ms2 (a lesson), ela-u3 (a unit), ela (the course),
       or a step code such as p807e761a (any course, book, paper or project; they are in steps.txt).
KIND   part   finished parts of a step: --part with codes from steps.txt, or --part all for a step with no parts. It ticks them.
       at     how far into the lesson (or into the part he is on), --n 1 to 7 (8 steps; the lesson itself is finished by a check with --done)
       entry, open, check, retry, exam, final     answers: --right and --missed

It adds one scrambled line to updates.txt on the `progress` branch and pushes it. The app reads it within about two minutes while it is
open, or the next time it is opened. It always prints a link that saves the same thing by hand; the app never counts it twice."""
import argparse, base64, hashlib, hmac, os, re, subprocess, sys, time
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); MAX = 300
def seal(code, text, nonce=None):
    nonce = nonce or os.urandom(8).hex(); b = text.encode(); ks = b''; i = 0
    while len(ks) < len(b): ks += hashlib.sha256(f'{code}|{nonce}|{i}'.encode()).digest(); i += 1
    c = base64.urlsafe_b64encode(bytes(x ^ y for x, y in zip(b, ks))).decode().rstrip('=')
    return f'1.{nonce}.{c}.' + hmac.new(code.encode(), f'{nonce}.{c}'.encode(), hashlib.sha256).hexdigest()[:32]
def build(a, at=None):
    ids = set(open(os.path.join(HERE, 'ids.txt')).read().split()); L = lambda s: [x for x in (s or '').split(',') if x]; ok, no = L(a.right), L(a.missed)
    bad = [i for i in ok + no if i not in ids]
    if bad: sys.exit('Unknown ideas: ' + ', '.join(bad))
    if set(ok) & set(no): sys.exit('An idea is in both lists: ' + ', '.join(set(ok) & set(no)))
    at = at or datetime.now(timezone.utc).strftime('%y%m%d%H%M')
    if a.kind == 'at':
        if not 1 <= a.n <= 7: sys.exit('--n is 1 to 7')
        return f'{a.where}.at/n={a.n}&at={at}'
    if a.kind == 'part':
        S = dict(l.split(' | ')[:2] for l in open(os.path.join(HERE, 'steps.txt')) if ' | ' in l); have = S.get(a.where, '').split(','); ks = L(a.part)
        if not ks or any(k not in have for k in ks): sys.exit('Parts of ' + a.where + ': ' + (', '.join(have) if a.where in S else 'not a step code'))
        return f'{a.where}.part/part={",".join(ks)}&at={at}'
    if not ok + no: sys.exit('No ideas given')
    return f'{a.where}.{a.kind}/ok={",".join(ok)}&again={",".join(no)}&at={at}' + ('&done=1' if a.done else '') + ('&half=1' if a.half else '')
def git(*x): return subprocess.run(['git', '-C', HERE, *x], capture_output=True, text=True)
def push(line):
    for k in range(4):
        git('fetch', '-q', 'origin', 'progress'); git('reset', '-q', '--hard', 'origin/progress')
        p = os.path.join(HERE, 'updates.txt'); old = open(p).read().split() if os.path.exists(p) else []
        open(p, 'w').write('\n'.join((old + [line])[-MAX:]) + '\n')
        git('add', 'updates.txt'); git('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', 'update')
        r = git('push', '-q', 'origin', 'HEAD:progress')
        if r.returncode == 0: return ''
        time.sleep(1 + k)
    return r.stderr.strip()[-300:]
if __name__ == '__main__':
    P = argparse.ArgumentParser(); P.add_argument('code'); P.add_argument('where'); P.add_argument('kind', choices='at part entry open check retry exam final'.split())
    P.add_argument('--n', type=int, default=0); P.add_argument('--part'); P.add_argument('--right'); P.add_argument('--missed'); P.add_argument('--done', action='store_true'); P.add_argument('--half', action='store_true'); P.add_argument('--dry', action='store_true')
    a = P.parse_args()
    if not re.fullmatch(r'[0-9a-f]{32}', a.code): sys.exit('The app code is 32 letters and digits, in the start message.')
    t = build(a); line = seal(a.code, t)
    if a.dry: print(line); print(t); sys.exit()
    e = push(line)
    print('Sent to the app.' if not e else 'NOT SENT. Give him the link instead. Reason: ' + e)
    print('Link: https://roquecorona.github.io/learn/#live/' + t)

"""BLOODY CHRISTMAS の譜面を作る → charts/bloodyxmas.json
使い方: python3 chart_bloodyxmas.py /tmp/bx/feat.npz
SEC: [開始小節, NORMALの遊び, HARDの遊び, 叩く音の重み, NORMAL/HARDの1小節の数, 16分の最大連続数, SPACEを置く位置]"""
import numpy as np, json, sys
from pathlib import Path

z = np.load(sys.argv[1])
s16 = z['s16']
P = 60 / 148
DOWNBEAT = 1  # beat index mod 4 aligned to bar downbeats

V  = dict(vox=1.0, mel=.25)
L  = dict(mel=1.0, vox=.3)
BS = dict(bass=.8, mel=.45, vox=.25)
VL = dict(vox=.9, mel=.9)
DR = dict(vox=.8, snare=.55, kick=.45, hat=.45)

X4 = (0, 4, 8, 12)            # 4つ打ち
XU = (2, 6, 10, 14)           # 裏拍
XM = (0, 4, 8, 12, 14)        # 4つ打ち＋最後に裏
XA = (0, 2, 4, 8, 10, 12, 14) # 表裏まぜ

SEC = [
    (0,   'K', 'K', L,  3,  9,  6, ()),        # イントロ（MERRY MART CM風）
    (8,   'K', 'M', V,  4, 11,  6, (X4, XM)),  # 開幕サビ（MERRY! MERRY! BLOODY CHRISTMAS）
    (20,  'D', 'B', L,  4, 12,  5, XU),        # 間奏ブラス・リフ
    (24,  'T', 'T', V,  4,  9,  3, ()),        # 1番Aメロ（シャンシャンシャンと鈴が鳴る）
    (35,  'D', 'D', DR, 4, 13,  8, ()),        # 1番Bメロ（断頭台にもイルミネーション）
    (40,  'A', 'A', VL, 3,  8,  2, ()),        # 1番Cメロ（赤いのどれだ 僕の血か）
    (46,  'K', 'M', V,  4, 11,  6, (X4, XM)),  # サビ1（血まみれまみれてメリクリスマス）
    (58,  'D', 'B', VL, 4, 12,  5, XU),        # ポストサビ1（FA LA LA LA LA）
    (65,  'T', 'T', V,  4,  9,  3, ()),        # 2番Aメロ（監視カメラ・ビスクドール）
    (72,  'K', 'K', V,  5, 14, 12, ()),        # 2番Bメロ（結婚 血統 血管 血液…早口）
    (76,  'D', 'D', BS, 4, 13,  8, ()),        # 2番Cメロ（去年の僕なら食っちまった）
    (82,  'A', 'A', DR, 4,  8,  2, ()),        # ブリッジ（もっと！もっと！欲張って！）
    (88,  'K', 'M', V,  4, 12,  6, (XM, XU)),  # サビ2（天国なんかに用はない！）
    (100, 'D', 'B', VL, 4, 12,  5, XU),        # ポストサビ2（骸骨並べてキャンドルライト）
    (107, 'A', 'A', DR, 3,  8,  2, ()),        # セピア間奏（DEC. 25 1997..2005）
    (112, 'T', 'T', V,  4,  9,  3, ()),        # セピア落ちサビ〜展開（一歳 二歳…）
    (125, 'K', 'M', VL, 5, 12,  6, (X4, XU)),  # ラスサビ（365人分の僕！）
    (136, 'D', 'B', DR, 5, 13,  6, XU),        # クライマックス（生まれてよかった！最悪だ！）
    (142, 'K', 'M', VL, 5, 13,  8, (XM, XA)),  # ファイナル（FA LA LA LA LA / 来年も僕の名前を使え！）
    (150, 'T', 'T', L,  3,  7,  3, ()),        # 巻き戻し〜アウトロ（MERRY MART）
]

# 連打ゾーン（開始小節, 開始16分, 終了小節, 終了16分）：場面転換のタメ
MASH = [
    (7,   0,  7, 10),   # NO SIGNAL → 開幕サビ突入
    (45,  0, 45, 10),   # 銃装填 → サビ1突入
    (87,  0, 87, 10),   # ガラス突入 → サビ2突入
    (124, 0, 124, 10),  # DEC.25 2026 9分割 → ラスサビ突入
    (149, 0, 149, 10),  # 名前を使え！ → 巻き戻しアウトロ
]

END = 155
LEAD, OUT = .48, .56

at = lambda b, s: (DOWNBEAT + 4 * b) * 4 + s
T  = lambda i: round(float(s16[i] + .005), 4)

def pick(b, w, n, run, hard, last, mode):
    if not hard:
        w = {k: v for k, v in w.items() if k != 'hat'}
    i0 = at(b, 0)
    sal = sum(v * z[k][i0:i0+16] for k, v in w.items()) / max(w.values())
    sc = sal + np.array([.35, 0, .16, 0] * 4) + .12 * z['snare'][i0:i0+16]
    if hard:
        sal = np.maximum(sal, .75 * z['hat'][i0:i0+16])
        sc = np.maximum(sc, sal) + np.array([.1, 0, .3, 0] * 4)
    else:
        sc[1::2] = -9
    if mode in 'TA':
        sc[1::2] -= .3
    top = 10 if last else 14 if mode == 'A' else 15
    on = np.zeros(16, bool)
    for s in np.argsort(-sc, kind='stable'):
        if on.sum() >= n:
            break
        if sc[s] < -5 or s > top or sal[s] < (.24 if hard else .36):
            continue
        on[s] = True
        a = s
        while a > 0 and on[a-1]: a -= 1
        e = s
        while e < 15 and on[e+1]: e += 1
        if e - a + 1 > run or (mode == 'A' and e > a):
            on[s] = False
    return [s for s in range(16) if on[s]], sal

def hold(b, ss, w, hard, last):
    i0 = at(b, 0); top = 10 if last else 16; best = None
    voc = w.get('vox', 0) >= w.get('mel', 0)
    if voc:
        for s in ss:
            n = 1
            while s + n < top and n < 8 and z['vox'][i0+s+n] < .8 and z['vr'][i0+s+n] > .28:
                n += 1
            if n >= 3 and (best is None or n > best[1]):
                best = (s, n)
    elif b % 2 == 0:
        for s in (0, 8, 2, 10):
            if s in ss and s + 6 <= top:
                best = (s, 6)
                break
    return best

def lanes(idx, w):
    voc = w.get('vox', 0) >= w.get('mel', 0)
    p = np.array([z['pv'][i] if voc and np.isfinite(z['pv'][i]) else np.nan if voc else z['pm'][i] for i in idx], float)
    ok = np.isfinite(p)
    if ok.sum() < 2:
        p = np.arange(len(idx)) % 4 * 1.0
    else:
        p = np.interp(np.arange(len(p)), np.flatnonzero(ok), p[ok])
    lo, hi = np.percentile(p, [8, 92])
    r = (p - lo) / max(hi - lo, 3)
    return np.clip((r * 4).astype(int), 0, 3)

out = []
for hard in (0, 1):
    notes = []
    for si, (b0, mn, mh, w, nn, nh, run, sp) in enumerate(SEC):
        mode = mh if hard else mn
        b1 = SEC[si+1][0] if si + 1 < len(SEC) else END
        held = {}; used = {}
        prev = -1; d = 1
        for b in range(b0, b1):
            last = b == b1 - 1 and b1 != END
            ss, sal = pick(b, w, nh if hard else nn, run, hard, last, mode)
            idx = [at(b, s) for s in ss]
            if mode in 'BM' and hard:
                for s in (sp[(b - b0) % 2] if isinstance(sp[0], tuple) else sp):
                    if s <= (10 if last else 15) and z['kick'][at(b, s)] + z['snare'][at(b, s)] + z['hat'][at(b, s)] > .4:
                        notes.append((at(b, s), 0, 1))
            if mode == 'A':
                notes += [(i, 0, 1) for i in idx]
                continue
            if not idx:
                continue
            if mode in 'DB':
                for i, s in zip(idx, ss):
                    j = 1 if s % 8 == 0 else 2 if s % 8 == 4 else (1 if z['bass'][i] + z['kick'][i] > z['mel'][i] + z['hat'][i] * .5 else 2)
                    if hard and i - used.get(j, -9) < 2:
                        j = 3 - j
                    used[j] = i
                    notes.append((i, j, 4))
                continue
            hd = hold(b, ss, w, hard, last) if mode in 'KM' else None
            for i, s, l in zip(idx, ss, lanes(idx, w)):
                if not hard and hd and hd[0] < s <= hd[0] + hd[1]:
                    continue
                l = int(l)
                busy = {q for q in range(4) if i <= held.get(q, -9) + 1}
                gap = 2 if hard else 3
                if l in busy or mode == 'T' or i - used.get(l, -99) < gap or (l == prev and i - used.get(l, -99) < 4 and hard):
                    c = [q for q in range(4) if i - used.get(q, -99) >= gap and q != prev and q not in busy] or \
                        [q for q in range(4) if i - used.get(q, -99) >= 2 and q not in busy]
                    if not c:
                        continue
                    l = min(c, key=lambda q: (abs(q - l), -(q - l) * d))
                if prev >= 0 and l != prev:
                    d = 1 if l > prev else -1
                used[l] = i; prev = l
                if hd and s == hd[0]:
                    held[l] = i + hd[1]; used[l] = i + hd[1]
                    notes.append((i, l, 0, hd[1]))
                    continue
                notes.append((i, l, 0))
                if hard and mode == 'K' and s in (4, 12, 6, 14) and sal[s] > .4 and z['snare'][i] + z['hat'][i] > .55:
                    q = (l + 2) % 4
                    if i - used.get(q, -99) >= 3 and i > held.get(q, -9) + 1:
                        used[q] = i
                        notes.append((i, q, 0))
    zone = [(at(a, b), at(c, d)) for a, b, c, d in MASH]
    keep = []
    for e in set(notes):
        if any(a - 1 <= e[0] <= b + 1 for a, b in zone):
            continue
        if len(e) > 3:
            n = min([e[3]] + [a - 2 - e[0] for a, b in zone if a > e[0]])
            e = e[:3] + ((n,) if n >= 3 else ())
        keep.append(e)
    notes = sorted(keep + [(a, 0, 5, b - a) for a, b in zone], key=lambda e: (e[0], e[2] == 0, e[2] == 4, e[1]))
    out.append(notes)

cuts = [0] + [round(T(at(s[0], 0)) - .06, 4) for s in SEC[1:]]
data = dict(
    levels=[[[T(e[0]), e[1], e[2]] + ([round(T(e[0] + e[3]) - T(e[0]), 4)] if len(e) > 3 else []) for e in n] for n in out],
    parts=[[c, s[1]] for c, s in zip(cuts, SEC)],
    beats=[round(float(x), 4) for x in z['beat']],
    swap=[[i, s[1], s[2]] for i, s in enumerate(SEC) if s[1] != s[2]],
    lead=LEAD,
    out=OUT,
)
here = Path(__file__).parent
(here / 'charts').mkdir(exist_ok=True)
(here / 'charts/bloodyxmas.json').write_text(json.dumps(data, separators=(',', ':')))

# ---- 点検 ----
for h, n in enumerate(out):
    H = [e for e in n if len(e) > 3 and e[2] == 0]
    print('HARD' if h else 'NORMAL', '長押し', len(H), '連打', sum(e[2] == 5 for e in n),
          '長さ', sorted(e[3] for e in H)[::max(1, len(H) // 8)])
    for e in H:
        assert not [q for q in n if q is not e and q[1] == e[1] and q[2] == 0 and e[0] <= q[0] <= e[0] + e[3] + 1], e
    for e in n:
        if len(e) > 3:
            c = min([x for x in cuts if x > T(e[0])] + [999])
            assert T(e[0] + e[3]) <= c - .5, (e, c)

out_no_mash = [[e[:3] for e in n if e[2] != 5] for n in out]
for h, n in enumerate(out_no_mash):
    t = np.array([T(i) for i, _, _ in n])
    print('HARD' if h else 'NORMAL', len(n), '個  平均%.1f/秒' % (len(n) / 254),
          '最大%d/秒' % max(((t >= x) & (t < x + 1)).sum() for x in np.arange(0, 254, .25)))
    by = {}
    for i, j, m in n:
        by.setdefault((j, m), []).append(i)
    print(' 同じ鍵の最短間隔(16分):', {
        f'{"DFJK"[k[0]] if k[1]==0 else "SPACE" if k[1]==1 else "FJ"[k[0]-1]+"太鼓"}': int(np.diff(v).min())
        for k, v in by.items()
    })
    c = np.array(cuts + [999])
    sec = np.searchsorted(c, t, 'right') - 1
    for k in range(len(SEC) - 1):
        assert t[sec == k].max() <= c[k + 1] - .54, (k, t[sec == k].max(), c[k + 1])
    assert all((sec == k).any() for k in range(len(SEC)))
    print(' 区間ごと', [(SEC[k][0], (SEC[k][2] if h else SEC[k][1]), int((sec == k).sum())) for k in range(len(SEC))])
    allo = np.maximum.reduce([z[k] for k in ('kick', 'snare', 'hat', 'vox', 'mel', 'bass')])
    u = np.array([i for i, _, _ in n])
    print(' 鳴っている音に乗っている割合 %.1f%%' % (100 * (allo[u] > .35).mean()))

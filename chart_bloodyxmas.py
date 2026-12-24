"""BLOODY CHRISTMAS の譜面を作る → charts/bloodyxmas.json
使い方: python chart_bloodyxmas.py   （charts/bloodyxmas_feat.npz = 楽器ごとに分けて測った音の強さ）

曲は約222BPM（冒頭207→34秒で219→終盤222と少しずつ速くなる）。148BPMではない。
1マス = 8分音符（約0.135秒）。s16 に全マスの実際の時刻が入っている。1小節 = 8マス。
偶数マスでスネア、奇数マスでキックが鳴る疾走系のドラム。
SEC: [開始小節, NORMALの遊び, HARDの遊び, 叩く音の重み, NORMAL/HARDの1小節の数, SPACEを置くマス]"""
import json
import numpy as np
from pathlib import Path

here = Path(__file__).parent
z = dict(np.load(here / 'charts/bloodyxmas_feat.npz'))
s16 = z['s16']
V = dict(vox=1, mel=.25)            # 歌
L = dict(mel=1, vox=.3)             # 伴奏
VL = dict(vox=1, mel=.7)
DR = dict(vox=.8, snare=.6, kick=.6)
X4 = (0, 4); XU = (2, 6); XM = (0, 4, 6); XA = (0, 2, 4, 6)
SEC = [
    (0,   'K', 'K', L,  2, 6, ()),        # イントロ（MERRY MART CM風）
    (12,  'K', 'M', V,  3, 6, (X4, XM)),  # 開幕サビ
    (30,  'D', 'B', L,  3, 6, (XU,)),     # 間奏ブラス・リフ
    (36,  'T', 'T', V,  2, 5, ()),        # 1番Aメロ
    (52,  'D', 'D', DR, 3, 7, ()),        # 1番Bメロ
    (60,  'A', 'A', VL, 2, 4, ()),        # 1番Cメロ
    (69,  'K', 'M', V,  3, 6, (X4, XM)),  # サビ1
    (86,  'D', 'B', VL, 3, 6, (XU,)),     # ポストサビ1
    (97,  'T', 'T', V,  2, 5, ()),        # 2番Aメロ（監視カメラ）
    (107, 'K', 'K', V,  3, 7, ()),        # 2番Bメロ（結婚 血統…早口）
    (113, 'D', 'D', DR, 3, 7, ()),        # 2番Cメロ
    (122, 'A', 'A', DR, 2, 4, ()),        # ブリッジ（もっと！もっと！）
    (131, 'K', 'M', V,  3, 6, (XM, XU)),  # サビ2
    (149, 'D', 'B', VL, 3, 6, (XU,)),     # ポストサビ2
    (160, 'A', 'A', DR, 2, 4, ()),        # セピア間奏
    (167, 'T', 'T', V,  2, 5, ()),        # セピア落ちサビ〜展開
    (187, 'K', 'M', VL, 3, 7, (X4, XM)),  # ラスサビ
    (203, 'D', 'B', DR, 3, 7, (XU,)),     # クライマックス
    (212, 'K', 'M', VL, 3, 7, (XM, XA)),  # ファイナル
    (224, 'T', 'T', L,  2, 3, ()),        # 巻き戻し〜アウトロ
]
MASH = [12, 69, 131, 187, 224]      # この小節の直前に連打ゾーン（1小節ぶん）
END = 234
LEAD, OUT = .48, .56
GAP = 4                             # 場面の終わり4マスは画面の切り替えのため空ける
METER = np.array([.45, 0, .22, 0, .34, 0, .26, 0])   # 拍の強さ：表を基準にして裏は音があるときだけ
T = lambda i: round(float(s16[i]), 4)


def pick(b, w, n, hard, mode):
    i0 = b * 8
    sal = sum(v * np.minimum(z[k][i0:i0+8], 1.4) for k, v in w.items()) / max(w.values())
    drum = np.maximum(z['kick'], z['snare'])[i0:i0+8]
    if hard:
        sal = np.maximum(sal, .7 * np.minimum(drum, 1.3))
    sc = sal + METER
    if not hard or mode == 'A':
        sc[1::2] = -9
    elif mode == 'T':
        sc[1::2] -= .35
    ss = []
    for s in np.argsort(-sc, kind='stable'):
        if len(ss) >= n:
            break
        if sc[s] > -5 and sal[s] >= (.3 if s % 2 == 0 else .45):
            ss.append(int(s))
    return sorted(ss), sal


def hold(b, ss, w):
    """1小節で1か所、いちばん長く声が伸びる所を長押しに。伴奏の場面は2小節に1回"""
    i0 = b * 8; best = None
    if w.get('vox', 0) >= w.get('mel', 0):
        for s in ss:
            n = 1
            while n < 6 and i0 + s + n < len(s16) and z['vox'][i0+s+n] < .75 and z['vr'][i0+s+n] > .3:
                n += 1
            if n >= 3 and s % 2 == 0 and (best is None or n > best[1]):
                best = (s, n)
    elif b % 2 == 0 and 0 in ss:
        best = (0, 4)
    return best


def lanes(idx, w):
    """音の高さ→レーン（低いD〜高いK）"""
    voc = w.get('vox', 0) >= w.get('mel', 0)
    p = np.array([z['pv' if voc else 'pm'][i] for i in idx], float)
    ok = np.isfinite(p)
    if ok.sum() < 2:
        return np.array(idx) % 4
    p = np.interp(np.arange(len(p)), np.flatnonzero(ok), p[ok])
    lo, hi = np.percentile(p, [8, 92])
    return np.clip(((p - lo) / max(hi - lo, 3) * 4).astype(int), 0, 3)


out = []
for hard in (0, 1):
    notes = []
    for si, (b0, mn, mh, w, nn, nh, sp) in enumerate(SEC):
        mode = mh if hard else mn
        b1 = SEC[si+1][0] if si + 1 < len(SEC) else END
        end = b1 * 8 - GAP if b1 != END else END * 8
        zone = (b1 * 8 - 12, b1 * 8 - 4) if b1 in MASH else None
        stop = zone[0] - 1 if zone else end          # ここから先には置かない
        held = {}; used = {}; prev = -1; d = 1
        for b in range(b0, b1):
            ss, sal = pick(b, w, nh if hard else nn, hard, mode)
            i0 = b * 8
            idx = [i0 + s for s in ss if i0 + s < stop]
            if hard and mode in 'BM':
                for s in sp[(b - b0) % len(sp)]:
                    i = i0 + s
                    if i < stop and max(z['kick'][i], z['snare'][i], z['hat'][i]) > .4:
                        notes.append((i, 0, 1))
            if mode == 'A':
                notes += [(i, 0, 1) for i in idx]
                continue
            if not idx:
                continue
            if mode in 'DB':
                for i in idx:
                    s = i % 8                        # 1拍目=ドン 3拍目=カッ、ほかは鳴っている方
                    j = 1 if s == 0 else 2 if s == 4 else 1 if z['kick'][i] >= z['snare'][i] else 2
                    if i - used.get(j, -9) < 2:
                        j = 3 - j
                    if i - used.get(j, -9) < 2:
                        continue
                    used[j] = i
                    notes.append((i, j, 4))
                continue
            hd = hold(b, ss, w) if mode in 'KM' else None
            for i, l in zip(idx, lanes(idx, w)):
                s = i % 8; l = int(l)
                if not hard and hd and hd[0] < s <= hd[0] + hd[1]:
                    continue
                busy = {q for q in range(4) if i <= held.get(q, -9) + 1}
                gap = 2 if hard else 3
                free = [q for q in range(4) if q not in busy and i - used.get(q, -99) >= gap]
                if l not in free or l == prev or mode == 'T':
                    c = [q for q in free if q != prev] or free
                    if not c:
                        continue
                    l = min(c, key=lambda q: (abs(q - l), -(q - l) * d))
                if prev >= 0 and l != prev:
                    d = 1 if l > prev else -1
                used[l] = i; prev = l
                n = min(hd[1], stop - 1 - i) if hd and s == hd[0] else 0
                if n >= 3:
                    held[l] = used[l] = i + n
                    notes.append((i, l, 0, n))
                else:
                    notes.append((i, l, 0))
                # 同時押し：小節の頭と、歌とスネアが重なる強い所（SPACEと重なる所には足さない）
                hit = max(z['kick'][i], z['snare'][i])
                if hard and mode == 'K' and n < 3 and (s == 0 and hit > .5 or s in (2, 4, 6) and sal[s] > .75 and z['snare'][i] > .8):
                    q = (l + 2) % 4
                    if i - used.get(q, -99) >= 3 and i > held.get(q, -9) + 1:
                        used[q] = i
                        notes.append((i, q, 0))
        if zone:
            notes.append((zone[0], 0, 5, zone[1] - zone[0]))
    out.append(sorted(set(notes), key=lambda e: (e[0], e[2] == 0, e[2] == 4, e[1])))

cuts = [0] + [round(T(s[0] * 8) - .06, 4) for s in SEC[1:]]
data = dict(
    levels=[[[T(e[0]), e[1], e[2]] + ([round(T(e[0] + e[3]) - T(e[0]), 4)] if len(e) > 3 else []) for e in n] for n in out],
    parts=[[c, s[1]] for c, s in zip(cuts, SEC)],
    beats=[round(float(x), 4) for x in s16[::4]],
    swap=[[i, s[1], s[2]] for i, s in enumerate(SEC) if s[1] != s[2]],
    lead=LEAD, out=OUT,
)
(here / 'charts/bloodyxmas.json').write_text(json.dumps(data, separators=(',', ':')))

# ---- 点検 ----
for h, n in enumerate(out):
    H = [e for e in n if len(e) > 3 and e[2] == 0]; N = [e for e in n if e[2] != 5]
    t = np.array([T(e[0]) for e in N])
    print('HARD' if h else 'NORMAL', len(n), '長押し', len(H), '連打', len(n) - len(N), '平均%.1f/秒' % (len(N) / 250),
          '最大%d/秒' % max(((t >= x) & (t < x + 1)).sum() for x in np.arange(0, 250, .25)))
    for e in H:
        assert not [q for q in n if q is not e and q[1] == e[1] and q[2] == 0 and e[0] <= q[0] <= e[0] + e[3] + 1], e
    for e in n:
        assert T(e[0] + (e[3] if len(e) > 3 else 0)) <= min([x for x in cuts if x > T(e[0])] + [999]) - .46, e
    by = {}
    for e in N:
        by.setdefault((e[1], e[2]), []).append(e[0])
    print(' 同じ鍵の最短間隔(マス)', {k: int(np.diff(v).min()) for k, v in sorted(by.items())})
    snd = np.maximum.reduce([z[k] for k in ('kick', 'snare', 'vox', 'mel', 'bass')])
    print(' 音に乗っている割合 %.1f%%' % (100 * np.mean([snd[e[0]] > .4 for e in N])))
    q = np.searchsorted(cuts, t, 'right') - 1
    print(' 場面ごとの密度/秒', [(s[2] if h else s[1], round(float((q == i).sum() / ((cuts + [252])[i+1] - cuts[i])), 1)) for i, s in enumerate(SEC)])

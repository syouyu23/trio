"""東京安楽街 の譜面を作る → charts/anrakugai.json
使い方: python chart_anrakugai.py

曲は 180.0 BPM（1拍 = 1/3秒, 1小節 = 4/3秒, 1マス = 8分音符 = 1/6秒）。
1小節 = 8マス。表拍(0,2,4,6)と裏拍(1,3,5,7)でキレのある疾走ピアノロック＆早口ボーカルを表現。
"""
import json
import subprocess
from pathlib import Path
import numpy as np
from scipy.signal import stft

HERE = Path(__file__).parent
AUDIO_PATH = HERE / "assets/small/anrakugai.m4a"

BPM = 180.0
BEAT = 60.0 / BPM          # 0.333333...s
STEP = BEAT / 2.0          # 0.166666...s (8th note, 8 steps per bar)
T0 = 0.265                 # Downbeat of bar 0
END_BAR = 125              # 125 bars -> ~166.93s (song ends abruptly at ~167.0s)
LEAD, OUT = 0.44, 0.52
GAP = 3                    # 3 eighth-notes (0.50s) clear before mode cuts

# Section definitions:
# (start_bar, normal_mode, hard_mode, weights, n_normal_per_bar, n_hard_per_bar, space_patterns_hard)
V = dict(vox=1.0, mel=0.35)
L = dict(mel=1.0, vox=0.25)
VL = dict(vox=0.9, mel=0.75)
DR = dict(vox=0.7, snare=0.75, kick=0.75)
HT = dict(kick=0.9, snare=0.9, vox=0.5)

X4 = (0, 4)
XU = (2, 6)
XM = (0, 4, 6)
XA = (0, 2, 4, 6)

SEC = [
    (0,   'K', 'K', L,  3, 6, ()),        # イントロ（疾走ピアノリフ）
    (4,   'T', 'T', V,  3, 5, ()),        # 1番Aメロ（早口ボーカル）
    (12,  'D', 'D', DR, 3, 6, ()),        # 1番Bメロ（ドライブ感）
    (20,  'K', 'M', VL, 3, 6, (X4, XM)),  # サビ1
    (36,  'A', 'A', L,  2, 4, ()),        # 間奏（ピアノ＆スウィング）
    (40,  'D', 'B', DR, 3, 6, (XU,)),     # 2番Aメロ（早口＆ビート）
    (48,  'S', 'S', V,  3, 5, ()),        # 2番Bメロ：SLASH
    (56,  'N', 'N', VL, 3, 6, (X4, XM)),  # サビ2：TUNNEL
    (72,  'A', 'A', HT, 2, 3, ()),        # ハーフタイム・ブリッジ
    (80,  'D', 'B', DR, 3, 7, (X4, XU)),  # ブリッジ加速〜ブレイクダウン〜ライザー
    (91,  'K', 'M', VL, 4, 7, (XM, XA)),  # ラスサビ（最大火力）
    (107, 'D', 'B', DR, 3, 7, (XU, XM)),  # アウトロ前半（「もう一回！」）
    (115, 'S', 'S', VL, 3, 5, ()),        # アウトロ後半：SLASH〜フィニッシュ
]

# 作り直す区間（SEC の番号）。ほかの区間は、今の charts/anrakugai.json のノーツをそのまま残す
REMAKE = {6, 7, 12}

# Mash (連打) zones right before major drops: placed at the end of the preceding section
# Format: target_bar -> (start_step, end_step) in 8th-note steps
MASH_BEFORE = {
    20: (19 * 8 + 0, 19 * 8 + 5),   # Pre-Chorus 1 -> Chorus 1
    56: (55 * 8 + 0, 55 * 8 + 5),   # Pre-Chorus 2 -> Chorus 2
    91: (89 * 8 + 4, 90 * 8 + 5),   # Breakdown Riser -> Final Chorus (1.125 bars!)
}


def extract_features():
    # ゲームに入っている音源から直接読む（要 ffmpeg）
    sr = 44100
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(AUDIO_PATH), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

    hop = 220
    nperseg = 1024
    f, _, Zxx = stft(y, fs=sr, nperseg=nperseg, noverlap=nperseg - hop, window="hann")
    M = np.abs(Zxx)
    fps = sr / hop

    def band_onset(lo, hi):
        idx = (f >= lo) & (f < hi)
        sub = np.log1p(30.0 * M[idx] / (np.percentile(M[idx], 99.5) + 1e-9))
        d = np.maximum(0.0, sub[:, 2:] - sub[:, :-2]).mean(axis=0)
        d = np.r_[0.0, d, 0.0]
        return d / (np.percentile(d, 98) + 1e-9)

    def band_rms(lo, hi):
        idx = (f >= lo) & (f < hi)
        r = np.sqrt(np.mean(M[idx] ** 2, axis=0))
        return r / (np.percentile(r, 95) + 1e-9)

    F = dict(
        kick=band_onset(30, 140),
        snare=band_onset(180, 2200),
        hat=band_onset(6000, 14000),
        mel=band_onset(250, 5200),
        vox=band_onset(320, 3600),
        vr=band_rms(320, 3600),
    )

    n_steps = END_BAR * 8 + 4
    s16 = T0 + np.arange(n_steps) * STEP

    # Sample peak onset within ±20ms around each 8th-note step
    z = {"s16": s16}
    w_frames = 4  # ~20ms
    for k, arr in F.items():
        idx = np.round(s16 * fps).astype(int)
        vals = []
        for i in idx:
            if 0 <= i < len(arr):
                vals.append(float(arr[max(0, i - w_frames) : min(len(arr), i + w_frames + 1)].max()))
            else:
                vals.append(0.0)
        z[k] = np.array(vals, dtype=np.float32)

    # Estimate spectral centroid / dominant pitch in vocal/melody band for musical lane mapping
    mel_mask = (f >= 220) & (f <= 2400)
    f_mel = f[mel_mask]
    M_mel = M[mel_mask]
    pitch = np.zeros(n_steps, dtype=np.float32)
    for si, t in enumerate(s16):
        i0 = max(0, int((t + 0.01) * fps))
        i1 = min(M_mel.shape[1], int((t + 0.09) * fps) + 1)
        if i1 > i0:
            spec = M_mel[:, i0:i1].mean(axis=1)
            # Weighted log-frequency centroid
            w_s = spec ** 2
            if w_s.sum() > 1e-9:
                pitch[si] = float(np.sum(np.log2(f_mel) * w_s) / np.sum(w_s))
            else:
                pitch[si] = np.nan
        else:
            pitch[si] = np.nan
    z["pitch"] = pitch
    return z


def main():
    z = extract_features()
    s16 = z["s16"]
    T = lambda i: round(float(s16[i]), 4)
    METER = np.array([0.45, 0.0, 0.24, 0.0, 0.36, 0.0, 0.28, 0.0])

    def pick(b, w, n, hard, mode):
        i0 = b * 8
        sal = sum(v * np.minimum(z[k][i0 : i0 + 8], 1.4) for k, v in w.items()) / max(w.values())
        drum = np.maximum(z["kick"], z["snare"])[i0 : i0 + 8]
        if hard:
            sal = np.maximum(sal, 0.68 * np.minimum(drum, 1.3))
        sc = sal + METER
        if not hard or mode == "A":
            sc[1::2] = -9.0
        elif mode in "TS":
            sc[1::2] -= 0.32
        ss = []
        for s in np.argsort(-sc, kind="stable"):
            if len(ss) >= n:
                break
            thresh = 0.25 if s % 2 == 0 else 0.42
            if sc[s] > -5.0 and sal[s] >= thresh:
                ss.append(int(s))
        # Ensure at least downbeat on strong bars if empty
        if not ss and sal[0] > 0.15:
            ss = [0]
        return sorted(ss), sal

    def hold(b, ss, w):
        i0 = b * 8
        best = None
        for s in ss:
            if s % 2 != 0:
                continue
            n = 1
            while n < 5 and i0 + s + n < len(s16) and z["vox"][i0 + s + n] < 0.72 and z["vr"][i0 + s + n] > 0.35:
                n += 1
            if n >= 3 and (best is None or n > best[1]):
                best = (s, n)
        if best is None and b % 4 == 0 and 0 in ss and w.get("mel", 0) >= 0.7:
            best = (0, 3)
        return best

    def lanes(idx):
        p = np.array([z["pitch"][i] for i in idx], dtype=float)
        ok = np.isfinite(p)
        if ok.sum() < 2:
            return np.array(idx) % 4
        p = np.interp(np.arange(len(p)), np.flatnonzero(ok), p[ok])
        lo, hi = np.percentile(p, [10, 90])
        return np.clip(((p - lo) / max(hi - lo, 0.15) * 4).astype(int), 0, 3)

    out = []
    for hard in (0, 1):
        notes = []
        for si, (b0, mn, mh, w, nn, nh, sp) in enumerate(SEC):
            mode = mh if hard else mn
            b1 = SEC[si + 1][0] if si + 1 < len(SEC) else END_BAR
            end = b1 * 8 - GAP if b1 != END_BAR else END_BAR * 8
            zone = MASH_BEFORE.get(b1)
            stop = zone[0] - 1 if zone else end
            held = {}
            used = {}
            prev = -1
            direction = 1

            for b in range(b0, b1):
                ss, sal = pick(b, w, nh if hard else nn, hard, mode)
                i0 = b * 8
                idx = [i0 + s for s in ss if i0 + s < stop]

                if hard and mode in "BMN" and sp:
                    for s in sp[(b - b0) % len(sp)]:
                        i = i0 + s
                        if i < stop and max(z["kick"][i], z["snare"][i], z["hat"][i]) > 0.35:
                            notes.append((i, 0, 1))

                if mode == "A":
                    notes += [(i, 0, 1) for i in idx]
                    continue

                if not idx:
                    continue

                if mode in "DB":
                    for i in idx:
                        s = i % 8
                        # Beat 1 & 3 = F (ドン), Beat 2 & 4 = J (カッ)
                        j = 1 if s in (0, 4) else 2 if s in (2, 6) else (1 if z["kick"][i] >= z["snare"][i] else 2)
                        if i - used.get(j, -9) < 2:
                            j = 3 - j
                        if i - used.get(j, -9) < 2:
                            continue
                        used[j] = i
                        notes.append((i, j, 4))
                    continue

                hd = hold(b, ss, w) if mode in "KM" else None
                for i, l in zip(idx, lanes(idx)):
                    s = i % 8
                    l = int(l)
                    if not hard and hd and hd[0] < s <= hd[0] + hd[1]:
                        continue
                    busy = {q for q in range(4) if i <= held.get(q, -9) + 1}
                    gap = 2 if hard else 3
                    free = [q for q in range(4) if q not in busy and i - used.get(q, -99) >= gap]
                    if l not in free or l == prev or mode in "TS":
                        c = [q for q in free if q != prev] or free
                        if not c:
                            continue
                        l = min(c, key=lambda q: (abs(q - l), -(q - l) * direction))
                    if prev >= 0 and l != prev:
                        direction = 1 if l > prev else -1
                    used[l] = i
                    prev = l
                    n_hold = min(hd[1], stop - 1 - i) if hd and s == hd[0] else 0
                    if n_hold >= 3:
                        held[l] = used[l] = i + n_hold
                        notes.append((i, l, 0, n_hold))
                    else:
                        notes.append((i, l, 0))

                    # Double-note chords on HARD KEYS on strong accents
                    hit = max(z["kick"][i], z["snare"][i])
                    if hard and mode == "K" and n_hold < 3 and (s == 0 and hit > 0.55 or s in (2, 4, 6) and sal[s] > 0.8 and z["snare"][i] > 0.75):
                        q = (l + 2) % 4
                        if i - used.get(q, -99) >= 3 and i > held.get(q, -9) + 1:
                            used[q] = i
                            notes.append((i, q, 0))

            if zone:
                notes.append((zone[0], 0, 5, zone[1] - zone[0]))

        # Crisp final finishing hit on bar 124 beat 1 (165.60s) if not already present
        final_step = 124 * 8
        if not any(e[0] == final_step for e in notes):
            notes.append((final_step, 3, 0))

        out.append(sorted(set(notes), key=lambda e: (e[0], e[2] == 0, e[2] == 4, e[1])))

    cuts = [0.0] + [round(T(s[0] * 8) - 0.06, 4) for s in SEC[1:]]
    data = dict(
        levels=[
            [[T(e[0]), e[1], e[2]] + ([round(T(e[0] + e[3]) - T(e[0]), 4)] if len(e) > 3 else []) for e in n]
            for n in out
        ],
        parts=[[c, s[1]] for c, s in zip(cuts, SEC)],
        beats=[round(float(x), 4) for x in s16[::2]],  # Quarter-note beats
        swap=[[i, s[1], s[2]] for i, s in enumerate(SEC) if s[1] != s[2]],
        lead=LEAD,
        out=OUT,
    )

    out_path = HERE / "charts/anrakugai.json"
    if out_path.exists():
        now = json.loads(out_path.read_text("utf-8"))
        sec = lambda e: max(i for i, c in enumerate(cuts) if c <= e[0])
        data["levels"] = [
            sorted([e for e in old if sec(e) not in REMAKE] + [e for e in new if sec(e) in REMAKE], key=lambda e: (e[0], e[2] == 0, e[2] == 4, e[1]))
            for old, new in zip(now["levels"], data["levels"])
        ]
    out_path.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")

    # Verification
    for h, n in enumerate(out):
        H = [e for e in n if len(e) > 3 and e[2] == 0]
        N = [e for e in n if e[2] != 5]
        t = np.array([T(e[0]) for e in N])
        print(
            "HARD" if h else "NORMAL",
            len(n),
            "長押し", len(H),
            "連打", len(n) - len(N),
            f"平均{len(N)/167:.2f}/秒",
            f"最大{max(((t >= x) & (t < x + 1)).sum() for x in np.arange(0, 167, 0.25))}/秒",
        )
        # Check no hold overlap on same lane
        for e in H:
            assert not [q for q in n if q is not e and q[1] == e[1] and q[2] == 0 and e[0] <= q[0] <= e[0] + e[3] + 1], e
        # Check transition gap safety
        for e in n:
            end_t = T(e[0] + (e[3] if len(e) > 3 else 0))
            next_cut = min([x for x in cuts if x > T(e[0])] + [999.0])
            assert end_t <= next_cut - 0.42, (e, end_t, next_cut)
        # Check every section has at least 1 non-mash note
        for si, c0 in enumerate(cuts):
            c1 = cuts[si + 1] if si + 1 < len(cuts) else 999.0
            sec_notes = [e for e in N if c0 <= T(e[0]) < c1]
            assert len(sec_notes) >= 1, f"Empty section {si} ({c0}-{c1})"


if __name__ == "__main__":
    main()

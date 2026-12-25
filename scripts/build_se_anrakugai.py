"""「東京安楽街」専用カスタム打音（SE）を合成して assets/se_anrakugai_*.wav に保存する。
曲調（180 BPM / Fマイナー / 疾走ピアノロック×退廃東京ネオン×和モダン）に合わせて設計：
  0. keys      : 拍子木×スタカートピアノ・クリック（F5/C6 倍音）
  1. drum_f    : 締太鼓×タイト・エレクトロパンチ（F2 チューニング）
  2. drum_j    : 漆塗り拍子木×ドライ・リムショット
  3. space     : ネオンコイン×キャバレー・サブインパクト（F6-C7-F7 コード）
  4. trace     : 三味線撥×シンセフリック（Fマイナー倍音）
  5. hold_end  : 硝子風鈴・ネオンチャイム（C6 -> F6）
  6. mash      : 歌舞伎拍子木・オーバードライブ連打
  7. clear     : 東京ネオン・FMベル（F6 基音）
"""
from pathlib import Path
import wave
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000
ASSETS = Path(__file__).resolve().parent.parent / "assets"
rng = np.random.default_rng(20261225)


def hp(sig, cutoff, order=3):
    b, a = butter(order, cutoff / (SR * 0.5), btype="high")
    return lfilter(b, a, sig)


def bp(sig, low, high, order=2):
    b, a = butter(order, [low / (SR * 0.5), high / (SR * 0.5)], btype="band")
    return lfilter(b, a, sig)


def soft_clip(sig, drive=1.45):
    return np.tanh(sig * drive) / np.tanh(drive)


def finish_sample(sig, peak=0.92):
    sig = sig - np.mean(sig)
    fi = min(int(SR * 0.0004), len(sig))
    fo = min(int(SR * 0.006), len(sig))
    if fi > 1:
        sig[:fi] *= np.linspace(0.0, 1.0, fi)
    if fo > 1:
        sig[-fo:] *= np.linspace(1.0, 0.0, fo)
    m = np.max(np.abs(sig))
    if m > 1e-9:
        sig = sig * (peak / m)
    return sig.astype(np.float32)


def save_wav(path: Path, sig: np.ndarray):
    pcm = np.clip(np.round(sig * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def synth_anrakugai_keys():
    """0: Hyoshigi-Clav Snap (F5=698.46 Hz fundamental + crisp wood/piano hammer click)"""
    dur = 0.082
    n = int(SR * dur)
    t = np.arange(n) / SR

    # 1. Lacquered wooden clack transient (modern hyoshigi click)
    wood_noise = bp(rng.standard_normal(n), 2200, 9200, 2) * np.exp(-t / 0.0040) * 0.72
    wood_res = (
        np.sin(2 * np.pi * 1680 * t) * np.exp(-t / 0.009) * 0.42
        + np.sin(2 * np.pi * 2793.8 * t) * np.exp(-t / 0.007) * 0.30  # F7
    )

    # 2. Staccato upright-piano / clavinet pluck tuned to F5 (698.46 Hz) + C6 (1046.5 Hz) + F6 (1396.9 Hz)
    f0 = 698.46
    clav = (
        np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.026) * 0.58
        + np.sin(2 * np.pi * (f0 * 2.0) * t) * np.exp(-t / 0.017) * 0.36
        + np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t / 0.014) * 0.22
    )

    # 3. Micro tactile button thump (tight, zero mud at 180 BPM)
    f_sub = 98 + 140 * np.exp(-t / 0.006)
    sub = np.sin(2 * np.pi * np.cumsum(f_sub) / SR) * np.exp(-t / 0.014) * 0.38

    return finish_sample(soft_clip(wood_noise + wood_res + clav + sub, drive=1.5), 0.92)


def synth_anrakugai_drum_f():
    """1: Tight Shime-Daiko Punch tuned to F2 (87.31 Hz) — cuts cleanly through 180 BPM rock drums"""
    dur = 0.135
    n = int(SR * dur)
    t = np.arange(n) / SR

    # High-tension shime-daiko skin body sweeping into F2 (87.31 Hz)
    f0 = 87.31 + 175 * np.exp(-t / 0.011)
    body = np.sin(2 * np.pi * np.cumsum(f0) / SR) * np.exp(-t / 0.044) * 0.95

    # Tight overtone ring (F3 = 174.61 Hz + C4 = 261.63 Hz)
    f1 = 174.61 + 220 * np.exp(-t / 0.009)
    harm = np.sin(2 * np.pi * np.cumsum(f1) / SR) * np.exp(-t / 0.025) * 0.42

    # Crisp bachi-on-skin attack crack
    slap = bp(rng.standard_normal(n), 1300, 6800, 2) * np.exp(-t / 0.0055) * 0.68
    crack = np.sin(2 * np.pi * 2793.8 * t) * np.exp(-t / 0.0035) * 0.24

    return finish_sample(soft_clip(body + harm + slap + crack, drive=1.75), 0.94)


def synth_anrakugai_drum_j():
    """2: Sharp Hyoshigi Rimshot (crisp lacquered woodblock clack + dry snare rim snap)"""
    dur = 0.088
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Classic hyoshigi paired hardwood resonance (bright, dry, unmistakable Japanese edge)
    clack = (
        np.sin(2 * np.pi * 1568.0 * t) * np.exp(-t / 0.016) * 0.55
        + np.sin(2 * np.pi * 2489.0 * t) * np.exp(-t / 0.012) * 0.48
        + np.sin(2 * np.pi * 3951.0 * t) * np.exp(-t / 0.007) * 0.30
    )

    # Dry double-transient wood strike + rim snap
    raw = bp(rng.standard_normal(n), 2400, 11500, 2)
    env1 = np.exp(-t / 0.009)
    shift = int(SR * 0.0038)
    env2 = np.zeros(n)
    env2[shift:] = np.exp(-t[: n - shift] / 0.013) * 0.48
    snap = raw * (env1 + env2) * 0.72

    return finish_sample(soft_clip(clack + snap, drive=1.6), 0.92)


def synth_anrakugai_space():
    """3: Neon Coin-Drop & Cabaret Impact (F1 sub drop + bright metallic coin shimmer in F minor)"""
    dur = 0.185
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Deep F1/F2 club sub-drop (43.65 Hz -> 87.31 Hz)
    f_sub = 58.0 + 130.0 * np.exp(-t / 0.015)
    sub = np.sin(2 * np.pi * np.cumsum(f_sub) / SR) * np.exp(-t / 0.058) * 0.85

    # Sparkling metallic neon-coin / cash-register chime (F6, Ab6, C7, F7)
    coin = (
        np.sin(2 * np.pi * 1396.9 * t) * np.exp(-t / 0.068) * 0.36   # F6
        + np.sin(2 * np.pi * 1661.2 * t) * np.exp(-t / 0.055) * 0.24 # Ab6
        + np.sin(2 * np.pi * 2093.0 * t) * np.exp(-t / 0.052) * 0.30 # C7
        + np.sin(2 * np.pi * 2793.8 * t) * np.exp(-t / 0.036) * 0.22 # F7
        + np.sin(2 * np.pi * 4186.0 * t) * np.exp(-t / 0.022) * 0.14 # C8
    )

    # Metallic clink attack
    atk = bp(rng.standard_normal(n), 3200, 13000, 2) * np.exp(-t / 0.006) * 0.56

    return finish_sample(soft_clip(sub + coin + atk, drive=1.5), 0.93)


def synth_anrakugai_trace():
    """4: Shamisen-Synth Flick (plucky upward shamisen twang in F minor + glassy neon swish)"""
    dur = 0.088
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Sharp shamisen-style plucked string (rich harmonics with quick upward pitch snap to F6=1396.9 Hz)
    f_twang = 1396.9 - 350.0 * np.exp(-t / 0.008)
    ph = 2 * np.pi * np.cumsum(f_twang) / SR
    # Sawari-like harmonic buzz (fundamental + 2nd + 3rd harmonic)
    twang = (
        np.sin(ph) * 0.52
        + np.sin(2 * ph) * 0.30
        + np.sin(3 * ph) * 0.18
    ) * np.exp(-t / 0.022)

    # High neon glass shimmer (C7 + F7)
    shimmer = (
        np.sin(2 * np.pi * 2093.0 * t) * np.exp(-t / 0.026) * 0.28
        + np.sin(2 * np.pi * 2793.8 * t) * np.exp(-t / 0.017) * 0.20
    )

    # Crisp bachi pick noise
    pick = hp(rng.standard_normal(n), 4200, 3) * np.exp(-t / 0.009) * 0.45

    return finish_sample(soft_clip(twang + shimmer + pick, drive=1.4), 0.90)


def synth_anrakugai_hold_end():
    """5: Glass Wind-Chime (Furin) Release — bright C6 -> F6 two-tone crystal release"""
    dur = 0.140
    n = int(SR * dur)
    t = np.arange(n) / SR

    # C6 (1046.5 Hz) -> F6 (1396.9 Hz) + F7 sparkle
    tone1 = np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t / 0.028) * 0.45
    dly = int(SR * 0.020)
    tone2 = np.zeros(n)
    t2 = t[: n - dly]
    tone2[dly:] = (
        np.sin(2 * np.pi * 1396.9 * t2) * np.exp(-t2 / 0.052) * 0.54
        + np.sin(2 * np.pi * 2793.8 * t2) * np.exp(-t2 / 0.030) * 0.26
        + np.sin(2 * np.pi * 4186.0 * t2) * np.exp(-t2 / 0.018) * 0.12
    )
    click = bp(rng.standard_normal(n), 3800, 12000, 2) * np.exp(-t / 0.004) * 0.30

    return finish_sample(soft_clip(tone1 + tone2 + click, drive=1.25), 0.88)


def synth_anrakugai_mash():
    """6: Kabuki Hyoshigi Overdrive Tick — ultra-crisp wood-synth hit that scales cleanly with pitch-up"""
    dur = 0.064
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Tight hardwood punch + bright F6 metallic edge
    f_hit = 349.23 + 520 * np.exp(-t / 0.0045)  # lands on F4
    punch = np.sin(2 * np.pi * np.cumsum(f_hit) / SR) * np.exp(-t / 0.015) * 0.70
    wood = np.sin(2 * np.pi * 1950 * t) * np.exp(-t / 0.010) * 0.42
    snap = bp(rng.standard_normal(n), 2600, 10500, 2) * np.exp(-t / 0.0045) * 0.52

    return finish_sample(soft_clip(punch + wood + snap, drive=1.6), 0.90)


def synth_anrakugai_clear():
    """7: Tokyo Neon FM Bell (F6=1396.9 Hz) — crystalline milestone / mash-clear bell"""
    dur = 0.24
    n = int(SR * dur)
    t = np.arange(n) / SR

    f0 = 1396.91  # F6
    mod = np.sin(2 * np.pi * (f0 * 2.0) * t) * 1.5 * np.exp(-t / 0.032)
    bell = np.sin(2 * np.pi * f0 * t + mod) * np.exp(-t / 0.090) * 0.64
    over = (
        np.sin(2 * np.pi * (f0 * 1.5) * t) * np.exp(-t / 0.055) * 0.24  # C7
        + np.sin(2 * np.pi * (f0 * 2.0) * t) * np.exp(-t / 0.045) * 0.22  # F7
    )
    atk = hp(rng.standard_normal(n), 5500, 2) * np.exp(-t / 0.004) * 0.20

    return finish_sample(soft_clip(bell + over + atk, drive=1.2), 0.88)


def main():
    specs = [
        ("se_anrakugai_keys.wav", synth_anrakugai_keys),
        ("se_anrakugai_drum_f.wav", synth_anrakugai_drum_f),
        ("se_anrakugai_drum_j.wav", synth_anrakugai_drum_j),
        ("se_anrakugai_space.wav", synth_anrakugai_space),
        ("se_anrakugai_trace.wav", synth_anrakugai_trace),
        ("se_anrakugai_hold_end.wav", synth_anrakugai_hold_end),
        ("se_anrakugai_mash.wav", synth_anrakugai_mash),
        ("se_anrakugai_clear.wav", synth_anrakugai_clear),
    ]
    total = 0
    for fname, fn in specs:
        sig = fn()
        p = ASSETS / fname
        save_wav(p, sig)
        sz = p.stat().st_size
        total += sz
        print(f"  {fname:28s}: {len(sig)/SR*1000:5.1f} ms, {sz/1024:5.1f} KB")
    print(f"Total custom SE pack: {total/1024:.1f} KB")


if __name__ == "__main__":
    main()

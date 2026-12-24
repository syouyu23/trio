import base64
import io
import json
import math
import os
import re
import subprocess
import wave
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000
BASE_DIR = "/working_dir/c_d801f251b158acea"
HTML_PATH = os.path.join(BASE_DIR, "artifacts/file_generation/ttl=63d/output/index.html")
VIDEO_PATH = os.path.join(BASE_DIR, "artifacts/file_generation/ttl=63d/output/zendo_ojisan_play.mp4")
VIDEO_TMP = os.path.join(BASE_DIR, "artifacts/file_generation/ttl=63d/intermediate/zendo_ojisan_play_se.mp4")
LAYOUT_PATH = "/tmp/song3_layout.json"
BGM_PATH = "/tmp/song3_audio.bin"

rng = np.random.default_rng(20261224)


def hp(sig, cutoff, order=3):
    b, a = butter(order, cutoff / (SR * 0.5), btype="high")
    return lfilter(b, a, sig)


def lp(sig, cutoff, order=3):
    b, a = butter(order, cutoff / (SR * 0.5), btype="low")
    return lfilter(b, a, sig)


def bp(sig, low, high, order=2):
    b, a = butter(order, [low / (SR * 0.5), high / (SR * 0.5)], btype="band")
    return lfilter(b, a, sig)


def soft_clip(sig, drive=1.4):
    return np.tanh(sig * drive) / np.tanh(drive)


def finish_sample(sig, peak=0.92):
    sig = sig - np.mean(sig)
    # 0.5ms micro fade-in to avoid DC click, 6ms fade-out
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


def synth_keys():
    """0: Arcade Crystal Tap (crisp glass transient + tight woody/crystal knock + micro sub punch)"""
    dur = 0.088
    n = int(SR * dur)
    t = np.arange(n) / SR

    # 1. Razor-crisp crystal attack click (high resonant ping + short filtered burst)
    click_n = rng.standard_normal(n)
    click = bp(click_n, 2800, 11500, 2) * np.exp(-t / 0.0042) * 0.72
    ping = (
        np.sin(2 * np.pi * 4350 * t) * np.exp(-t / 0.011) * 0.34
        + np.sin(2 * np.pi * 6820 * t) * np.exp(-t / 0.0075) * 0.24
    )

    # 2. Tight glassy/arcade mid-knock (fast downward pitch sweep)
    f_mid = 660 + 820 * np.exp(-t / 0.0065)
    ph_mid = 2 * np.pi * np.cumsum(f_mid) / SR
    mid = np.sin(ph_mid) * np.exp(-t / 0.022) * 0.62

    # 3. Tight tactile sub-thump for arcade button punch
    f_sub = 82 + 120 * np.exp(-t / 0.008)
    ph_sub = 2 * np.pi * np.cumsum(f_sub) / SR
    sub = np.sin(ph_sub) * np.exp(-t / 0.019) * 0.48

    sig = soft_clip(click + ping + mid + sub, drive=1.55)
    return finish_sample(sig, 0.92)


def synth_drum_f():
    """1: Arcade Taiko DON (punchy electro-taiko low body + crisp head slap)"""
    dur = 0.155
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Deep chesty drum body
    f0 = 76 + 135 * np.exp(-t / 0.014)
    ph0 = 2 * np.pi * np.cumsum(f0) / SR
    body = np.sin(ph0) * np.exp(-t / 0.058) * 0.95

    # Warm second harmonic resonance
    f1 = 152 + 190 * np.exp(-t / 0.012)
    ph1 = 2 * np.pi * np.cumsum(f1) / SR
    harm = np.sin(ph1) * np.exp(-t / 0.032) * 0.36

    # Crisp drum-skin transient slap
    slap = bp(rng.standard_normal(n), 1100, 5800, 2) * np.exp(-t / 0.0065) * 0.62
    stick = np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.004) * 0.28

    sig = soft_clip(body + harm + slap + stick, drive=1.75)
    return finish_sample(sig, 0.94)


def synth_drum_j():
    """2: Arcade Rim KA (sharp metallic/wooden rim shot + snappy arcade clap)"""
    dur = 0.095
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Dual wooden/metallic rim resonance
    rim = (
        np.sin(2 * np.pi * 1240 * t) * np.exp(-t / 0.019) * 0.56
        + np.sin(2 * np.pi * 2460 * t) * np.exp(-t / 0.013) * 0.42
        + np.sin(2 * np.pi * 3920 * t) * np.exp(-t / 0.008) * 0.25
    )

    # Snappy 2-tap micro-clap/rim noise
    raw = bp(rng.standard_normal(n), 2100, 10500, 2)
    env1 = np.exp(-t / 0.014)
    shift = int(SR * 0.0045)
    env2 = np.zeros(n)
    env2[shift:] = np.exp(-t[: n - shift] / 0.018) * 0.55
    snap = raw * (env1 + env2) * 0.78

    sig = soft_clip(rim + snap, drive=1.65)
    return finish_sample(sig, 0.92)


def synth_space():
    """3: Arcade SPACE / ROULETTE Impact (punchy sub-drop + crystalline chrome chord shimmer)"""
    dur = 0.195
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Punchy arcade bass impact
    f_sub = 56 + 115 * np.exp(-t / 0.018)
    ph_sub = 2 * np.pi * np.cumsum(f_sub) / SR
    sub = np.sin(ph_sub) * np.exp(-t / 0.068) * 0.85

    # Sparkling major-5th chrome bell chord (C6, G6, C7, G7)
    chord = (
        np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t / 0.072) * 0.34
        + np.sin(2 * np.pi * 1568.0 * t) * np.exp(-t / 0.062) * 0.28
        + np.sin(2 * np.pi * 2093.0 * t) * np.exp(-t / 0.048) * 0.22
        + np.sin(2 * np.pi * 3136.0 * t) * np.exp(-t / 0.032) * 0.14
    )

    # Metallic transient attack
    atk = bp(rng.standard_normal(n), 2600, 12000, 2) * np.exp(-t / 0.007) * 0.58

    sig = soft_clip(sub + chord + atk, drive=1.5)
    return finish_sample(sig, 0.93)


def synth_trace():
    """4: Arcade TRACE Flick (crisp upward crystal laser-tick, clearly distinct from KEYS)"""
    dur = 0.092
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Upward crystalline flick sweep
    f_up = 1350 + 2250 * (1.0 - np.exp(-t / 0.012))
    ph_up = 2 * np.pi * np.cumsum(f_up) / SR
    flick = np.sin(ph_up) * np.exp(-t / 0.022) * 0.55

    # Sparkling high bell harmonics (E7 + B7)
    sparkle = (
        np.sin(2 * np.pi * 2637.0 * t) * np.exp(-t / 0.028) * 0.32
        + np.sin(2 * np.pi * 3951.0 * t) * np.exp(-t / 0.018) * 0.22
    )

    # Airy high-passed swish transient
    air = hp(rng.standard_normal(n), 4800, 3) * np.exp(-t / 0.015) * 0.42

    sig = soft_clip(flick + sparkle + air, drive=1.35)
    return finish_sample(sig, 0.90)


def synth_hold_end():
    """5: Arcade HOLD Release (bright rising 2-tone crystal chime)"""
    dur = 0.145
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Quick upward two-note crystal release (A6 -> E7)
    tone1 = np.sin(2 * np.pi * 1760.0 * t) * np.exp(-t / 0.032) * 0.48
    dly = int(SR * 0.022)
    tone2 = np.zeros(n)
    t2 = t[: n - dly]
    tone2[dly:] = (
        np.sin(2 * np.pi * 2637.0 * t2) * np.exp(-t2 / 0.055) * 0.52
        + np.sin(2 * np.pi * 5274.0 * t2) * np.exp(-t2 / 0.030) * 0.20
    )
    click = bp(rng.standard_normal(n), 3500, 11000, 2) * np.exp(-t / 0.004) * 0.32

    sig = soft_clip(tone1 + tone2 + click, drive=1.25)
    return finish_sample(sig, 0.88)


def synth_mash():
    """6: Arcade MASH Overdrive Tick (ultra-tight percussive synth hit that scales cleanly with pitch-up)"""
    dur = 0.068
    n = int(SR * dur)
    t = np.arange(n) / SR

    f_hit = 310 + 480 * np.exp(-t / 0.005)
    ph_hit = 2 * np.pi * np.cumsum(f_hit) / SR
    punch = np.sin(ph_hit) * np.exp(-t / 0.018) * 0.72
    edge = np.sin(2 * np.pi * 1880 * t) * np.exp(-t / 0.011) * 0.38
    snap = bp(rng.standard_normal(n), 2400, 9500, 2) * np.exp(-t / 0.0055) * 0.52

    sig = soft_clip(punch + edge + snap, drive=1.6)
    return finish_sample(sig, 0.90)


def synth_chime():
    """7: Arcade Milestone / Mash Clear Bell (pure crystalline FM bell note for 3-note fanfare)"""
    dur = 0.25
    n = int(SR * dur)
    t = np.arange(n) / SR

    # Pure bright FM bell (C6 fundamental = 1046.5 Hz)
    f0 = 1046.5
    mod = np.sin(2 * np.pi * (f0 * 2.0) * t) * 1.6 * np.exp(-t / 0.035)
    bell = np.sin(2 * np.pi * f0 * t + mod) * np.exp(-t / 0.095) * 0.65
    over = (
        np.sin(2 * np.pi * (f0 * 2.0) * t) * np.exp(-t / 0.065) * 0.28
        + np.sin(2 * np.pi * (f0 * 3.0) * t) * np.exp(-t / 0.038) * 0.16
    )
    atk = hp(rng.standard_normal(n), 5500, 2) * np.exp(-t / 0.004) * 0.22

    sig = soft_clip(bell + over + atk, drive=1.2)
    return finish_sample(sig, 0.88)


def float_to_wav_b64(sig):
    pcm = np.clip(np.round(sig * 32767.0), -32768, 32767).astype("<i2")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return base64.b64encode(buf.getvalue()).decode("ascii")


def resample_linear(sig, rate):
    if abs(rate - 1.0) < 1e-4:
        return sig
    new_len = max(1, int(round(len(sig) / rate)))
    xp = np.arange(len(sig), dtype=np.float64)
    x = np.arange(new_len, dtype=np.float64) * rate
    x = np.clip(x, 0.0, len(sig) - 1.0001)
    return np.interp(x, xp, sig).astype(np.float32)


def add_stereo_event(mix, sig, t_sec, rate=1.0, vol=1.0, pan=0.0):
    s = resample_linear(sig, rate) * vol
    idx = int(round(t_sec * SR))
    if idx >= mix.shape[0] or idx + len(s) <= 0:
        return
    src_start = max(0, -idx)
    dst_start = max(0, idx)
    copy_len = min(len(s) - src_start, mix.shape[0] - dst_start)
    if copy_len <= 0:
        return
    seg = s[src_start : src_start + copy_len]
    # Equal-power stereo pan (-1..+1)
    angle = (pan + 1.0) * (math.pi / 4.0)
    gl = math.cos(angle)
    gr = math.sin(angle)
    mix[dst_start : dst_start + copy_len, 0] += seg * gl
    mix[dst_start : dst_start + copy_len, 1] += seg * gr


def main():
    print("1. Synthesizing 8 arcade SE samples at 48kHz...")
    bank = [
        synth_keys(),      # 0: KEYS
        synth_drum_f(),    # 1: DRUM F
        synth_drum_j(),    # 2: DRUM J
        synth_space(),     # 3: SPACE / ROULETTE
        synth_trace(),     # 4: TRACE
        synth_hold_end(),  # 5: HOLD END
        synth_mash(),      # 6: MASH HIT
        synth_chime(),     # 7: CHIME / CLEAR
    ]
    b64_list = [float_to_wav_b64(s) for s in bank]
    total_b64 = sum(len(x) for x in b64_list)
    for i, s in enumerate(bank):
        print(f"   sample[{i}]: {len(s)/SR*1000:.1f} ms, peak={np.max(np.abs(s)):.3f}, b64={len(b64_list[i])} chars")
    print(f"   Total embedded SE size: {total_b64/1024:.1f} KB")

    print("2. Updating index.html with arcade SE bank & routing...")
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    # Replace samples=[...]
    s_start = html.index('const pressed={},samples=[')
    s_end = html.index(']', s_start) + 1
    new_samples_js = "const pressed={},samples=" + json.dumps(b64_list)
    html = html[:s_start] + new_samples_js + html[s_end:]

    # Replace playFX(e, when=0)
    old_playfx = (
        "function playFX(e,when=0){\n"
        " let id=e.m==0?0:e.m==1?3:e.j==1?1:2\n"
        " let o=ac.createBufferSource(),g=ac.createGain(),p=ac.createStereoPanner()\n"
        " o.buffer=bank[id];o.playbackRate.value=id==0?[.93,1,1.04,1.1][e.j]:1\n"
        " p.pan.value=id==0?(e.j-1.5)*.18:id==1?-.09:id==2?.09:0\n"
        " g.gain.value=fxVol*[.81,.78,.69,.61][id]\n"
        " o.connect(g).connect(p).connect(bus);o.start(Math.max(0,when));if(when)scheduled.push(o)\n"
        "}"
    )
    new_playfx = (
        "function playFX(e,when=0){\n"
        " let id=e.m==0?(e.tx!=null?4:0):e.m==1?3:e.j==1?1:2\n"
        " let o=ac.createBufferSource(),g=ac.createGain(),p=ac.createStereoPanner()\n"
        " o.buffer=bank[id];o.playbackRate.value=id==0?[.94,1,1.06,1.13][e.j]:id==4?[.95,1,1.07,1.15][e.j]:1\n"
        " p.pan.value=(id==0||id==4)?(e.j-1.5)*.22:id==1?-.12:id==2?.12:0\n"
        " g.gain.value=fxVol*[.86,.84,.78,.72,.78][id]\n"
        " o.connect(g).connect(p).connect(bus);o.start(Math.max(0,when));if(when)scheduled.push(o)\n"
        "}"
    )
    assert old_playfx in html, "Could not locate playFX() in index.html"
    html = html.replace(old_playfx, new_playfx, 1)

    # Replace chime()
    old_chime = "function chime(){if(!bank)return;[1.5,1.9,2.25].forEach((q,i)=>sample(3,q,.4,ac.currentTime+i*.055))}"
    new_chime = "function chime(){if(!bank)return;[1,1.25,1.5].forEach((q,i)=>sample(7,q,.48,ac.currentTime+i*.052))}"
    assert old_chime in html, "Could not locate chime() in index.html"
    html = html.replace(old_chime, new_chime, 1)

    # Replace holdEnd SE
    old_hold = "if(!autoplay&&bank)sample(3,1.6,.45)"
    new_hold = "if(!autoplay&&bank)sample(5,1,.62)"
    assert old_hold in html, "Could not locate holdEnd SE in index.html"
    html = html.replace(old_hold, new_hold, 1)

    # Replace mash SE
    old_mash = "if(!autoplay&&bank)sample(e.n%2?1:2,1+Math.min(1,e.n/e.goal)*.7,.6)"
    new_mash = "if(!autoplay&&bank)sample(6,1+Math.min(1,e.n/e.goal)*.82,.68)"
    assert old_mash in html, "Could not locate mash SE in index.html"
    html = html.replace(old_mash, new_mash, 1)

    # Replace autoplay scheduling SE
    old_auto = "if(autoplay)for(let e of chart){if(e.m==5)for(let i=0;i*.1014<e.d;i++)sample(i%2?2:1,1+Math.min(1,i/e.goal)*.7,.6,origin+e.t+i*.1014);else{playFX(e,origin+e.t-.006);if(e.d)sample(3,1.6,.45,origin+e.t+e.d)}}"
    new_auto = "if(autoplay)for(let e of chart){if(e.m==5){for(let i=0;i*.1014<e.d;i++){sample(6,1+Math.min(1,i/e.goal)*.82,.65,origin+e.t+i*.1014);if(i+1==e.goal)[1,1.25,1.5].forEach((q,k)=>sample(7,q,.45,origin+e.t+i*.1014+k*.052))}}else{playFX(e,origin+e.t-.006);if(e.d)sample(5,1,.62,origin+e.t+e.d)}}"
    assert old_auto in html, "Could not locate autoplay SE loop in index.html"
    html = html.replace(old_auto, new_auto, 1)

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"   Wrote updated index.html ({len(html):,} chars)")

    # Syntax check extracted script with node --check
    m_script = re.search(r"<script>([\s\S]*)</script>", html)
    assert m_script is not None
    tmp_js = "/tmp/check_se_index.js"
    with open(tmp_js, "w", encoding="utf-8") as f:
        f.write(m_script.group(1))
    subprocess.run(["node", "--check", tmp_js], check=True)
    print("   node --check passed with 0 errors!")

    print("3. Rendering synchronized 48kHz stereo SE track for Song 3...")
    with open(LAYOUT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    duration = float(data["len"])
    chart = data["chart"]

    total_samples = int(math.ceil((duration + 0.5) * SR))
    se_mix = np.zeros((total_samples, 2), dtype=np.float32)

    keys_rates = [0.94, 1.0, 1.06, 1.13]
    trace_rates = [0.95, 1.0, 1.07, 1.15]
    playfx_vols = [0.86, 0.84, 0.78, 0.72, 0.78]

    # Track combo milestones for AUTO HARD too (30, 100, 200, 300, ...)
    chain = 0
    for e in chart:
        m = e["m"]
        j = e["j"]
        t0 = float(e["t"])
        d = float(e.get("d", 0) or 0)
        is_trace = e.get("tx") is not None

        if m == 5:
            goal = max(1, int(math.ceil(d * 9)))
            i = 0
            while i * 0.1014 < d:
                hit_t = t0 + i * 0.1014
                rate = 1.0 + min(1.0, i / goal) * 0.82
                pan = -0.10 if (i % 2 == 0) else 0.10
                add_stereo_event(se_mix, bank[6], hit_t, rate=rate, vol=0.65, pan=pan)
                chain += 1
                if i + 1 == goal:
                    for k, q in enumerate([1.0, 1.25, 1.5]):
                        add_stereo_event(se_mix, bank[7], hit_t + k * 0.052, rate=q, vol=0.46, pan=0.0)
                i += 1
        else:
            if m == 0:
                sid = 4 if is_trace else 0
                rate = trace_rates[j] if is_trace else keys_rates[j]
                pan = (j - 1.5) * 0.22
            elif m == 1:
                sid = 3
                rate = 1.0
                pan = 0.0
            else:
                sid = 1 if j == 1 else 2
                rate = 1.0
                pan = -0.12 if sid == 1 else 0.12
            add_stereo_event(se_mix, bank[sid], max(0.0, t0 - 0.006), rate=rate, vol=playfx_vols[sid], pan=pan)
            chain += 1
            if chain in (30, 100, 200) or (chain > 200 and chain % 100 == 0):
                for k, q in enumerate([1.0, 1.25, 1.5]):
                    add_stereo_event(se_mix, bank[7], t0 + k * 0.052, rate=q, vol=0.40, pan=0.0)
            if d > 0:
                add_stereo_event(se_mix, bank[5], t0 + d, rate=1.0, vol=0.62, pan=pan)
                chain += 1

    # Soft bus limiting (mimicking Web Audio DynamicsCompressor)
    se_mix = np.tanh(se_mix * 0.72) / np.tanh(1.0) * 0.88
    se_wav_path = "/tmp/song3_se_arcade.wav"
    pcm_stereo = np.clip(np.round(se_mix * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(se_wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm_stereo.tobytes())
    print(f"   Rendered SE track: {se_wav_path} (peak={np.max(np.abs(se_mix)):.3f}, total_hits={chain})")

    print("4. Mixing SE + BGM and remuxing Discord video (lossless video copy)...")
    cmd = [
        "ffmpeg", "-y", "-v", "warning",
        "-i", VIDEO_PATH,
        "-i", BGM_PATH,
        "-i", se_wav_path,
        "-filter_complex",
        "[1:a]volume=0.84[bgm];[2:a]volume=0.68[se];[bgm][se]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95:attack=2:release=40[aout]",
        "-map", "0:v:0",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "112k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        VIDEO_TMP,
    ]
    subprocess.run(cmd, check=True)
    os.replace(VIDEO_TMP, VIDEO_PATH)
    sz = os.path.getsize(VIDEO_PATH)
    print(f"   Final video: {VIDEO_PATH} -> {sz:,} bytes ({sz/1024/1024:.2f} MB)")
    assert sz < 10 * 1024 * 1024, f"Video exceeded 10MB: {sz}"


if __name__ == "__main__":
    main()

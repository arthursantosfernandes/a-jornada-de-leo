"""Gera as músicas e os efeitos sonoros do jogo (estilo chiptune) por síntese.

Os arquivos de áudio já vêm prontos em assets/sounds/. Este script só é
necessário se você quiser recriá-los ou alterar as melodias.

    pip install numpy
    python tools/gerar_audio.py

Se o programa ffmpeg estiver instalado, os arquivos saem em .ogg (compactados);
caso contrário, saem em .wav (o jogo aceita os dois formatos).
"""
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

RATE = 22050
ROOT = Path(__file__).resolve().parent.parent / "assets" / "sounds"
MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]


# =========================================================================== síntese básica
def wave_shape(kind, freq, samples, duty=0.5):
    t = np.arange(samples) / RATE
    phase = (freq * t) % 1.0
    if kind == "square":
        return np.where(phase < duty, 1.0, -1.0)
    if kind == "triangle":
        return 4 * np.abs(phase - 0.5) - 1
    if kind == "saw":
        return 2 * phase - 1
    if kind == "sine":
        return np.sin(2 * np.pi * freq * t)
    rng = np.random.default_rng(int(freq) + samples)
    return rng.uniform(-1, 1, samples)


def envelope(samples, attack=0.005, release=0.05, decay=0.0):
    env = np.ones(samples)
    a = min(samples, max(1, int(attack * RATE)))
    r = min(samples, max(1, int(release * RATE)))
    env[:a] = np.linspace(0, 1, a)
    env[-r:] *= np.linspace(1, 0, r)
    if decay:
        env *= np.exp(-decay * np.arange(samples) / RATE)
    return env


def tone(kind, freq, seconds, volume=1.0, decay=0.0, duty=0.5, release=0.05):
    samples = max(1, int(seconds * RATE))
    return wave_shape(kind, freq, samples, duty) * envelope(samples, release=release, decay=decay) * volume


def sweep(kind, start, end, seconds, volume=1.0, decay=0.0):
    """Tom que desliza de uma frequência a outra."""
    samples = max(1, int(seconds * RATE))
    freqs = np.linspace(start, end, samples)
    phase = (np.cumsum(freqs) / RATE) % 1.0
    if kind == "square":
        signal = np.where(phase < 0.5, 1.0, -1.0)
    elif kind == "saw":
        signal = 2 * phase - 1
    else:
        signal = 4 * np.abs(phase - 0.5) - 1
    return signal * envelope(samples, decay=decay) * volume


def noise(seconds, volume=1.0, decay=8.0, seed=1):
    samples = max(1, int(seconds * RATE))
    rng = np.random.default_rng(seed)
    return rng.uniform(-1, 1, samples) * envelope(samples, decay=decay) * volume


def join(*parts):
    return np.concatenate(parts)


def mix(*parts):
    out = np.zeros(max(len(part) for part in parts))
    for part in parts:
        out[:len(part)] += part
    return out


def smooth(signal, width=3):
    return np.convolve(signal, np.ones(width) / width, mode="same")


def midi(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def save(folder, name, signal, peak=0.8):
    signal = smooth(np.asarray(signal, dtype=float))
    top = np.max(np.abs(signal)) or 1.0
    data = (signal / top * peak * 32767).astype(np.int16)
    folder.mkdir(parents=True, exist_ok=True)
    wav_path = folder / (name + ".wav")
    with wave.open(str(wav_path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(data.tobytes())
    if shutil.which("ffmpeg"):
        ogg_path = folder / (name + ".ogg")
        result = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
                                 "-c:a", "libvorbis", "-q:a", "3", str(ogg_path)])
        if result.returncode == 0 and ogg_path.stat().st_size > 0:
            wav_path.unlink()
            return ogg_path
    return wav_path


# =========================================================================== efeitos sonoros
def effects():
    folder = ROOT / "effects"
    arp = lambda notes, step, kind="square", vol=0.6, decay=6: join(
        *[tone(kind, midi(n), step, vol, decay) for n in notes])
    sounds = {
        "jump": sweep("square", 260, 620, 0.14, 0.5, 6),
        "double_jump": join(sweep("square", 420, 760, 0.08, 0.5, 4), sweep("square", 620, 1100, 0.12, 0.5, 8)),
        "shoot": mix(sweep("saw", 1300, 380, 0.14, 0.5, 10), noise(0.05, 0.2, 30)),
        "enemy_hit": mix(noise(0.08, 0.6, 30, 2), sweep("square", 300, 140, 0.08, 0.4, 10)),
        "enemy_die": mix(noise(0.25, 0.6, 12, 3), sweep("square", 500, 80, 0.25, 0.5, 8)),
        "enemy_shoot": sweep("triangle", 700, 250, 0.16, 0.6, 8),
        "coin": join(tone("square", midi(83), 0.06, 0.5), tone("square", midi(88), 0.2, 0.5, 9)),
        "heal": arp([72, 76, 79, 84], 0.07, "triangle", 0.7, 3),
        "fragment": mix(arp([72, 76, 79, 84, 88, 91, 96], 0.09, "square", 0.45, 2),
                        arp([60, 64, 67, 72, 76, 79, 84], 0.09, "triangle", 0.5, 2),
                        join(np.zeros(int(0.63 * RATE)), tone("triangle", midi(96), 0.8, 0.5, 3))),
        "checkpoint": arp([67, 72, 79], 0.1, "triangle", 0.7, 4),
        "hurt": mix(sweep("square", 420, 110, 0.22, 0.6, 6), noise(0.1, 0.4, 20, 4)),
        "death": join(sweep("square", 520, 300, 0.18, 0.6), sweep("square", 300, 160, 0.2, 0.6),
                      sweep("square", 160, 50, 0.45, 0.6, 3)),
        "boss_hit": mix(noise(0.06, 0.5, 30, 5), tone("square", 180, 0.1, 0.5, 14)),
        "boss_roar": mix(sweep("saw", 160, 60, 0.7, 0.7, 2), noise(0.7, 0.35, 3, 6)),
        "boss_defeat": mix(noise(1.4, 0.7, 2.5, 7), sweep("saw", 300, 30, 1.4, 0.6, 1.5),
                           join(np.zeros(int(0.5 * RATE)), noise(0.6, 0.5, 5, 8))),
        "slam": mix(noise(0.35, 0.8, 9, 9), sweep("triangle", 140, 40, 0.35, 0.9, 6)),
        "flame": noise(0.5, 0.5, 5, 10) * np.linspace(0.3, 1, int(0.5 * RATE)),
        "ice_crack": mix(noise(0.12, 0.6, 25, 11), tone("square", 1800, 0.05, 0.3, 30)),
        "shield": join(tone("square", midi(91), 0.04, 0.4), tone("square", midi(95), 0.1, 0.4, 14)),
        "shield_down": sweep("saw", 900, 150, 0.5, 0.6, 3),
        "teleport": join(sweep("triangle", 300, 1400, 0.15, 0.5), sweep("triangle", 1400, 500, 0.12, 0.4, 6)),
        "menu_move": tone("square", midi(76), 0.05, 0.4, 16),
        "menu_select": join(tone("square", midi(76), 0.05, 0.4), tone("square", midi(83), 0.12, 0.4, 10)),
        "victory": mix(join(arp([72, 72, 72, 76], 0.13, "square", 0.5, 2), tone("square", midi(79), 0.26, 0.5),
                            tone("square", midi(76), 0.13, 0.5), tone("square", midi(79), 0.13, 0.5),
                            tone("square", midi(84), 0.9, 0.5, 2)),
                       join(arp([48, 48, 48, 52], 0.13, "triangle", 0.6, 2), tone("triangle", midi(55), 0.26, 0.6),
                            tone("triangle", midi(52), 0.26, 0.6), tone("triangle", midi(48), 0.9, 0.6, 2))),
    }
    for name, signal in sounds.items():
        print("  efeito", save(folder, name, signal, 0.7).name)


# =========================================================================== músicas
def parse(bars):
    """'0/1 2/.5 -/1.5 | ...' -> lista de (grau da escala ou None, duração em tempos)."""
    notes = []
    for number, bar in enumerate(bars.split("|")):
        total = 0.0
        for token in bar.split():
            degree, beats = token.split("/")
            beats = float(beats)
            notes.append((None if degree == "-" else int(degree), beats))
            total += beats
        assert abs(total - 4) < 1e-6, f"compasso {number + 1} tem {total} tempos: {bar}"
    return notes


def degree_to_midi(root, scale, degree):
    return root + 12 * (degree // 7) + scale[degree % 7]


def compose(bpm, root, scale, chords, melody_a, melody_b=None, lead="square", drums=True,
            bass_pattern="eighths", arp_speed=0.5, lead_volume=0.5):
    """Monta uma música em laço: melodia + baixo + arpejo + bateria."""
    beat = 60.0 / bpm
    sections = [parse(melody_a), parse(melody_b) if melody_b else
                [(None if d is None else d + 7, b) for d, b in parse(melody_a)]]
    bars_per_section = len(chords)
    total = int(bars_per_section * 2 * 4 * beat * RATE)
    track = np.zeros(total + RATE)                      # 1 s de folga para as caudas

    def put(signal, start_beat):
        start = int(start_beat * beat * RATE)
        track[start:start + len(signal)] += signal[:len(track) - start]

    for section, melody in enumerate(sections):
        offset = section * bars_per_section * 4
        position = 0.0
        for degree, beats in melody:                    # melodia
            if degree is not None:
                freq = midi(degree_to_midi(root, scale, degree))
                put(tone(lead, freq, beats * beat * 0.92, lead_volume, 1.5, duty=0.25 if section else 0.5), offset + position)
            position += beats
        for bar, chord in enumerate(chords):            # acompanhamento
            start = offset + bar * 4
            notes = [degree_to_midi(root - 12, scale, chord + step) for step in (0, 2, 4, 7)]
            bass = midi(degree_to_midi(root - 24, scale, chord))
            if bass_pattern == "eighths":
                for index in range(8):
                    freq = bass * (2 if index % 4 == 3 else 1)
                    put(tone("triangle", freq, beat * 0.45, 0.75, 3), start + index * 0.5)
            else:                                       # notas longas
                put(tone("triangle", bass, beat * 3.8, 0.7, 0.6, release=0.3), start)
                put(tone("triangle", bass * 1.5, beat * 1.9, 0.3, 0.8, release=0.3), start + 2)
            steps = int(4 / arp_speed)
            for index in range(steps):
                note = notes[(index * (3 if section else 1)) % 4]
                put(tone("square", midi(note), beat * arp_speed * 0.8, 0.16, 6, duty=0.125), start + index * arp_speed)
            if drums:
                for index in range(8):
                    put(noise(0.03, 0.12, 60, index), start + index * 0.5)          # chimbal
                for kick in (0, 2):
                    put(sweep("triangle", 150, 45, 0.12, 0.9, 12), start + kick)
                for snare in (1, 3):
                    put(noise(0.12, 0.35, 22, 50 + snare), start + snare)
    track[:RATE] += track[total:total + RATE]           # a cauda volta ao início (laço sem estalo)
    return track[:total]


def music():
    folder = ROOT / "music"
    tracks = {
        "menu": compose(88, 69, MINOR, [0, 5, 2, 6, 0, 5, 3, 4],
                        "0/1 2/1 4/2 | 5/1 7/1 9/2 | 9/1.5 8/.5 6/2 | 8/1 6/1 8/2 |"
                        "7/1 9/1 11/2 | 9/1 7/1 5/2 | 5/1 3/1 5/1 7/1 | 4/4",
                        lead="triangle", drums=False, bass_pattern="long", lead_volume=0.7),
        "forest": compose(120, 67, MAJOR, [0, 4, 5, 3, 0, 4, 3, 0],
                          "4/1 2/1 0/1 2/1 | 4/1.5 6/.5 8/2 | 9/1 7/1 5/1 7/1 | 7/1.5 5/.5 3/2 |"
                          "4/1 7/1 9/1 7/1 | 8/1.5 6/.5 4/2 | 5/1 3/1 5/1 7/1 | 7/2 4/1 -/1",
                          "0/.5 2/.5 4/.5 2/.5 4/.5 7/.5 4/1 | 1/.5 4/.5 6/.5 4/.5 6/.5 8/.5 6/1 |"
                          "5/.5 7/.5 9/.5 7/.5 9/1 7/1 | 7/.5 5/.5 3/.5 5/.5 7/2 |"
                          "9/1 7/.5 4/.5 7/2 | 8/1 6/.5 4/.5 6/2 | 7/.5 5/.5 3/.5 5/.5 7/.5 5/.5 3/1 | 4/1 2/1 0/2"),
        "volcano": compose(138, 62, MINOR, [0, 0, 5, 6, 0, 0, 3, 4],
                           "0/.5 0/.5 4/.5 0/.5 2/1 4/1 | 7/1.5 4/.5 2/1 0/1 | 5/.5 5/.5 9/.5 5/.5 7/1 9/1 | 8/1.5 6/.5 8/2 |"
                           "7/.5 7/.5 9/.5 7/.5 4/1 2/1 | 4/1.5 2/.5 0/2 | 3/.5 5/.5 7/.5 5/.5 7/1 10/1 | 8/1 6/1 4/2",
                           lead="saw", lead_volume=0.4),
        "ice": compose(84, 64, MINOR, [0, 5, 2, 6, 0, 5, 3, 4],
                       "4/2 2/1 0/1 | 7/3 5/1 | 4/2 6/1 9/1 | 8/3 -/1 | 7/2 9/1 11/1 | 9/3 7/1 | 5/2 7/1 5/1 | 4/4",
                       lead="triangle", drums=False, bass_pattern="long", arp_speed=0.5, lead_volume=0.7),
        "castle": compose(104, 60, MINOR, [0, 5, 3, 4, 0, 5, 6, 4],
                          "0/1.5 2/.5 4/2 | 5/1.5 4/.5 2/2 | 3/1 5/1 7/1.5 5/.5 | 4/3 -/1 |"
                          "7/1.5 9/.5 11/2 | 9/1.5 7/.5 5/2 | 6/1 8/1 10/1 8/1 | 8/2 4/2",
                          lead="square", arp_speed=1.0, lead_volume=0.45),
        "boss": compose(158, 64, MINOR, [0, 0, 5, 6, 0, 0, 5, 4],
                        "0/.5 4/.5 7/.5 4/.5 0/.5 4/.5 7/.5 4/.5 | 9/1 7/1 4/2 |"
                        "5/.5 7/.5 9/.5 7/.5 5/.5 7/.5 9/.5 12/.5 | 10/1 8/1 6/2 |"
                        "7/.5 7/.5 9/.5 7/.5 4/.5 4/.5 7/.5 4/.5 | 11/1 9/1 7/2 |"
                        "9/.5 7/.5 5/.5 7/.5 9/1 12/1 | 11/1 8/1 6/1 4/1",
                        lead="saw", lead_volume=0.4),
        "ending": compose(96, 60, MAJOR, [0, 3, 4, 0, 5, 3, 4, 0],
                          "4/2 7/2 | 5/1 7/1 9/2 | 8/1.5 6/.5 4/2 | 7/3 4/1 |"
                          "9/2 7/1 5/1 | 5/1 7/1 10/2 | 8/1 6/1 8/1 11/1 | 11/4",
                          lead="triangle", drums=False, bass_pattern="long", lead_volume=0.7),
    }
    for name, signal in tracks.items():
        path = save(folder, name, signal, 0.6)
        print(f"  música {path.name} ({len(signal) / RATE:.0f} s, {path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    print("Gerando efeitos sonoros...")
    effects()
    print("Gerando músicas...")
    music()

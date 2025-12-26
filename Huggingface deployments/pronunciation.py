# pronunciation.py
import os, json
import librosa
import numpy as np
from fastdtw import fastdtw
from scipy.spatial.distance import euclidean

SR = 16000
N_MFCC = 13
N_FFT = 400
HOP_LENGTH = 160

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GOLD_DIR = os.path.join(BASE_DIR, "gold")
PHONEME_MAP_PATH = os.path.join(BASE_DIR, "phoneme_map.json")

with open(PHONEME_MAP_PATH, "r", encoding="utf-8") as f:
    PHONEME_MAP = json.load(f)

def load_audio(path):
    y, _ = librosa.load(path, sr=SR, mono=True)
    y = librosa.util.normalize(y)
    y, _ = librosa.effects.trim(y, top_db=20)
    return y

def extract_mfcc(y):
    mfcc = librosa.feature.mfcc(
        y=y, sr=SR,
        n_mfcc=N_MFCC,
        n_fft=N_FFT,
        hop_length=HOP_LENGTH
    )
    return mfcc.T

def frame_to_time(idx):
    return idx * HOP_LENGTH / SR

def best_gold_mfcc(user_mfcc, gold_paths):
    best = None
    best_dist = float("inf")
    for p in gold_paths:
        g = extract_mfcc(load_audio(p))
        d, _ = fastdtw(user_mfcc, g, dist=euclidean)
        if d < best_dist:
            best_dist, best = d, g
    return best

def analyze(word, wav_path):
    if word not in PHONEME_MAP:
        return {"error": "Unknown word"}

    user_mfcc = extract_mfcc(load_audio(wav_path))

    gold_dir = os.path.join(GOLD_DIR, word)
    golds = [os.path.join(gold_dir, f) for f in os.listdir(gold_dir) if f.endswith(".wav")]

    gold_mfcc = best_gold_mfcc(user_mfcc, golds)
    _, path = fastdtw(user_mfcc, gold_mfcc, dist=euclidean)

    phonemes = PHONEME_MAP[word]["phonemes"]
    results = []

    for p in phonemes:
        frames = [u for u, g in path if p["start"] <= frame_to_time(g) < p["end"]]
        if not frames:
            continue

        g_start = int(p["start"] * SR / HOP_LENGTH)
        g_end = int(p["end"] * SR / HOP_LENGTH)

        d, _ = fastdtw(
            user_mfcc[frames],
            gold_mfcc[g_start:g_end],
            dist=euclidean
        )
        score = d / len(frames)

        status = "GOOD" if score < 2.5 else "OK" if score < 4.5 else "BAD"
        results.append({"phoneme": p["symbol"], "status": status, "score": round(score, 2)})

    return {
        "word": word,
        "phoneme_results": results,
        "word_score": sum(1 for r in results if r["status"] == "GOOD") / len(results)
    }

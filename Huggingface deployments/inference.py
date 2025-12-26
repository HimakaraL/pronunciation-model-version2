# inference.py
import os
from pronunciation import analyze

TEMP_DIR = "temp_audio"
os.makedirs(TEMP_DIR, exist_ok=True)

WORD_MAP = {
    1: "බල්ලා", 2: "ඉබ්බා", 3: "දත්", 4: "පොඩ්ඩක්", 5: "සමනලයා",
    6: "මදුරුවා", 7: "ලූනු", 8: "අන්නාසි", 9: "හාවා", 10: "යතුර",
    11: "තරුව", 12: "ඔලුව", 13: "අහස", 14: "ගස", 15: "කහ",
    16: "සබන්", 17: "අයිස්ක්‍රීම්", 18: "අම්මා", 19: "ප්‍රශ්න", 20: "ක්‍රීඩාව"
}

def run_inference(wav_path, word_no):
    word = WORD_MAP.get(word_no)
    if not word:
        return {"error": "Invalid word number"}
    return analyze(word, wav_path)

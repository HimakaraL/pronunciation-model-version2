from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil # Needed for removing directories/trees
from inference import run_inference, TEMP_DIR # Import TEMP_DIR

app = FastAPI(root_path="")

# Allow CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from pydub import AudioSegment

def convert_to_wav(input_path, output_path):
    audio = AudioSegment.from_file(input_path)  # auto-detect format
    audio = audio.set_channels(1).set_frame_rate(16000)  # mono, 16kHz
    audio.export(output_path, format="wav")

def clean_temp_dir(directory):
    """Removes all files in a directory."""
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                # Using shutil.rmtree might be safer if TEMP_DIR could contain subdirs
                # but os.unlink is enough if it only contains files.
                # For safety, let's stick to files only based on your inference logic.
                pass
        except Exception as e:
            print(f'Failed to delete {file_path}. Reason: {e}')

# Ensure folders exist
os.makedirs("userFiles", exist_ok=True)
# TEMP_DIR is already ensured in inference.py, but for completeness:
os.makedirs(TEMP_DIR, exist_ok=True)

@app.get("/")
def root():
    return {"message": "Pronunciation API is running!"}

@app.post("/api/pronunciation-check")
async def pronunciation_check(
    file: UploadFile = File(...),
    word_no: int = Form(...)
):
    orig_path = f"userFiles/{file.filename}"
    wav_path = f"userFiles/{file.filename}.wav"

    try:
        # Save uploaded audio
        with open(orig_path, "wb") as f:
            f.write(await file.read())

        # Convert to WAV
        convert_to_wav(orig_path, wav_path)

        # Run inference
        result = run_inference(wav_path, word_no)

    except Exception as e:
        # Handle errors gracefully
        result = {"error": f"An error occurred during processing: {e}"}
        
    finally:
        # --- 🧹 CLEANUP SECTION 🧹 ---
        
        # 1. Clean up userFiles folder
        try:
            if os.path.exists(orig_path):
                os.remove(orig_path)
            if os.path.exists(wav_path):
                os.remove(wav_path)
        except Exception as e:
            print(f"Error cleaning user files: {e}")

        # 2. Clean up temporaryFileSavePath folder (TEMP_DIR)
        clean_temp_dir(TEMP_DIR)
        
        # --- ---------------------- ---

    return result
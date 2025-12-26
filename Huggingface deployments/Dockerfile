# Start from a robust Python base image
# Use the official Python image
FROM python:3.10

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- FFmpeg Installation (Crucial for pydub) ---
# Install FFmpeg using apt-get (common on Linux/Ubuntu base images)
# This is required for your 'pydub' library to convert audio files.
RUN apt-get update && apt-get install -y ffmpeg

# Copy the rest of your application code
COPY . .

# Expose the port that the app will run on
# Hugging Face Spaces typically use port 7860
EXPOSE 7860

# Command to run the application using uvicorn
# 'app' is the name of your file (app.py)
# 'app' is the name of your FastAPI object (app = FastAPI())
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
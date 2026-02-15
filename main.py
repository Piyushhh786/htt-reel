import os
import shutil
import asyncio
from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from fastapi.responses import FileResponse
from typing import List
from caption_engine.transition import add_crazy_transitions
from caption_generator.caption_file_generator import (
    prepare_file_for_adding_captions_n_headings_thru_html
)
from caption_engine.burn_caption import burn_captions
from fastapi.middleware.cors import CORSMiddleware

# from caption_engine.utils import get_output_paths


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_KEY = "my-secret-key"
BASE_UPLOAD_DIR = "uploads"
os.makedirs(BASE_UPLOAD_DIR, exist_ok=True)


# ---------- ASYNC FFMPEG ----------
async def run_ffmpeg(command):
    process = await asyncio.create_subprocess_exec(
        *command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()

    if process.returncode != 0:
        raise Exception(f"FFmpeg error:\n{stderr.decode()}")


# ---------- MAIN API ----------
@app.post("/reel-edit/{id}")
async def reel_edit(
    id: str,
    clips: List[UploadFile] = File(...),
    x_api_key: str = Header(None)
):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    upload_dir = os.path.join(BASE_UPLOAD_DIR, id)
    os.makedirs(upload_dir, exist_ok=True)

    processed_files = []

    # ---------- SAVE & SCALE ----------
    for i, clip in enumerate(clips):
        original_path = os.path.join(upload_dir, f"clip-{i}.mp4")
        processed_path = os.path.join(upload_dir, f"processed-{i}.mp4")

        with open(original_path, "wb") as buffer:
            shutil.copyfileobj(clip.file, buffer)

        # Scale to 720x1280 (Reel size)
        await run_ffmpeg([
            "ffmpeg",
            "-y",

            # Main video
            "-i", original_path,

            # Background music (loop infinitely)
            "-stream_loop", "-1",
            "-i", "assets/positive_bgm.mp3",

            # Video scaling
            "-vf", "scale=720:1280",

            # Audio processing
            "-filter_complex",

            # Clean original voice
            "[0:a]"
            "afftdn,"
            "silenceremove="
            "start_periods=1:"
            "start_duration=0.3:"
            "start_threshold=-35dB:"
            "stop_periods=-1:"
            "stop_duration=0.3:"
            "stop_threshold=-35dB"
            "[voice];"

            # Lower BGM volume
            "[1:a]volume=0.35[bgm];"

            # Duck music when speaking
            "[bgm][voice]"
            "sidechaincompress=threshold=0.02:ratio=8"
            "[bgmduck];"

            # Mix voice + bgm
            "[voice][bgmduck]"
            "amix=inputs=2:duration=shortest:dropout_transition=2"
            "[aout]",

            # Map video + final audio
            "-map", "0:v",
            "-map", "[aout]",

            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",
            "-c:a", "aac",

            # Stop when video ends
            "-shortest",

            processed_path
        ])


        processed_files.append(processed_path)

    # =====================================================
    # 🎬 STEP 1: MERGE USING YOUR TRANSITION FUNCTION
    # =====================================================

    merged_path = os.path.join(upload_dir, "merged_with_transition.mp4")
    # keywords = extract_keywords_from_json(json_path)
    # print("Extracted Keywords:", keywords)

    # if keywords:
    #     images = fetch_unsplash_images(keywords[0])
    #     print("Images:", images)

    # Your custom transition function
    # It should merge processed_files and output merged_path
    add_crazy_transitions(processed_files, merged_path)

    # =====================================================
    # 🎙 STEP 2: GENERATE TRANSCRIPT + WORD TIMESTAMPS JSON
    # =====================================================

    prepare_file_for_adding_captions_n_headings_thru_html(merged_path)
    json_path = os.path.join(upload_dir, "word_timestamps.json")


    # =====================================================
    # 🖼 STEP 3: OPTIONAL IMAGE INSERTION (if needed)
    # =====================================================


        # If you want image transitions before captions:
        # add_crazy_transitions([merged_path] + images, merged_path)

    # =====================================================
    # 📝 STEP 4: BURN CAPTIONS ON FINAL VIDEO
    # =====================================================

    final_output_path = os.path.join(upload_dir, "final_with_caption.mp4")

    burn_captions(
        merged_path,        # input video
        json_path,          # timestamps
        final_output_path   # output video
    )

    return FileResponse(
        final_output_path,
        media_type="video/mp4",
        filename="final.mp4"
    )
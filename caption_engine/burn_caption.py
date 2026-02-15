import json
import os
from moviepy.editor import (
    VideoFileClip,
    TextClip,
    CompositeVideoClip,
    AudioFileClip,
    CompositeAudioClip
)
from moviepy.config import change_settings


# --- CONFIGURATION ---
IMAGEMAGICK_PATH = r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"
change_settings({"IMAGEMAGICK_BINARY": IMAGEMAGICK_PATH})


def burn_captions(video_in, json_in, video_out):

    print("Loading video...")
    video = VideoFileClip(video_in)
    
    print("Loading word timestamps...")
    with open(json_in, 'r') as f:
        word_data = json.load(f)

    layers = [video]

    print(f"Generating {len(word_data)} caption clips...")
    for item in word_data:
        duration = item['end'] - item['start']
        
        if duration <= 0:
            continue

        txt = (TextClip(
                    item['word'].strip().upper(), 
                    fontsize=90, 
                    color='white', 
                    font='Arial-Bold', 
                    stroke_color='black',
                    stroke_width=5,
                    method='caption')
               .set_opacity(0.9)
               .set_start(item['start'])
               .set_duration(duration)
               .set_position(('center', video.h * 0.85))
               )

        layers.append(txt)

    print("Compositing video...")
    final_result = CompositeVideoClip(layers)

    # ==========================================
    # 🎵 ADD BACKGROUND MUSIC
    # ==========================================

    print("Adding background music...")

    original_audio = video.audio

    bgm_path = "assets/positive_bgm.mp3"
    if not os.path.exists(bgm_path):
        raise FileNotFoundError("Background music not found at assets/positive_bgm.mp3")

    bgm = AudioFileClip(bgm_path)

    # Loop BGM to match video duration
    bgm = bgm.audio_loop(duration=video.duration)

    # Lower BGM volume (important!)
    bgm = bgm.volumex(0.10)

    # Mix original audio + BGM
    final_audio = CompositeAudioClip([original_audio, bgm])

    final_result = final_result.set_audio(final_audio)

    print("Rendering final video...")

    final_result.write_videofile(
        video_out,
        codec="libx264",
        audio_codec="aac",
        fps=video.fps,
        threads=4
    )

    print(f"Done! Saved to: {video_out}")

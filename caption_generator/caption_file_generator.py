from moviepy.editor import VideoFileClip
import whisper
import json
import os

def extract_audio(video_path, audio_path):
    video = VideoFileClip(video_path)
    video.audio.write_audiofile(audio_path)

def prepare_file_for_adding_captions_n_headings_thru_html(input_video_path):

    output_dir = os.path.dirname(input_video_path)

    audio_path = os.path.join(output_dir, "audio.wav")

    try:
        extract_audio(input_video_path, audio_path)
        print("Audio extracted successfully!")
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return

    model = whisper.load_model("base")
    captions_data = model.transcribe(audio_path, word_timestamps=True)

    word_timestamps = []
    position_index = 0

    for segment in captions_data["segments"]:
        for word_data in segment.get("words", []):
            word_timestamps.append({
                "word": word_data["word"].lower(),
                "start": word_data["start"],
                "end": word_data["end"],
                "position": position_index,
                "matched": False
            })
            position_index += 1

    json_path = os.path.join(output_dir, "word_timestamps.json")

    with open(json_path, "w") as f:
        json.dump(word_timestamps, f, indent=4)

    print(f"Extracted captions saved to {json_path}")

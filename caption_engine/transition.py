import subprocess
import os

import subprocess
import os

def add_crazy_transitions(processed_files, output_path):
    """
    Simple merge without transitions.
    """

    if len(processed_files) < 1:
        raise ValueError("No clips provided")

    # Create temporary file list
    filelist_path = "temp_filelist.txt"

    with open(filelist_path, "w") as f:
        for file in processed_files:
            f.write(f"file '{os.path.abspath(file)}'\n")

    command = [
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", filelist_path,
        "-c:v", "libx264",
        "-c:a", "aac",
        "-preset", "veryfast",
        "-crf", "23",
        output_path
    ]

    subprocess.run(command, check=True)

    os.remove(filelist_path)

def get_video_duration(path):
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return float(result.stdout.strip())

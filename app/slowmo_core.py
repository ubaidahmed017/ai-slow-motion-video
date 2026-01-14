import os
import shutil
import subprocess
from uuid import uuid4

# Base directory of the ECCV2022-RIFE repo (this file is in app/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


def run_rife_slowmo(
    src_path: str,
    slow_factor: int = 2,
    resolution: str = "original",
) -> str:
    """
    1) Copy uploaded video into ECCV2022-RIFE root with a unique name.
    2) Run RIFE via inference_video.py to increase FPS (2x or 4x).
       We FORCE integer output FPS (60 or 120) to avoid codec/timebase issues.
    3) Use ffmpeg setpts to create real slow motion (duration stretched).
    4) Optionally rescale (e.g. 720p).
    5) Move final result into OUTPUT_DIR and return its absolute path.
    """
    if slow_factor not in (2, 4):
        raise ValueError("slow_factor must be 2 or 4")

    # 1) Prepare unique filename in repo root
    src_path = os.path.abspath(src_path)
    ext = os.path.splitext(src_path)[1].lower() or ".mp4"
    unique_id = uuid4().hex
    base_name = f"video_{unique_id}{ext}"
    work_input_path = os.path.join(BASE_DIR, base_name)

    shutil.copy2(src_path, work_input_path)

    # Only basename is passed to inference_video.py
    input_basename = os.path.basename(work_input_path)
    base_no_ext = os.path.splitext(input_basename)[0]

    # 2) Choose RIFE exp + target FPS (force integer FPS)
    exp = 1 if slow_factor == 2 else 2
    target_fps = 60 if slow_factor == 2 else 120

    cmd_rife = [
        "python3",
        "inference_video.py",
        f"--exp={exp}",
        "--video",
        input_basename,      # relative to BASE_DIR
        "--fps",
        str(target_fps),     # avoid weird timebase like 118.723...
    ]
    print("Running RIFE:", " ".join(cmd_rife))

    # Don't use check=True: even if audio merge crashes, we still try to use the video
    subprocess.run(cmd_rife, cwd=BASE_DIR)

    # 3) Find the interpolated high-FPS video
    # e.g. video_xxx_2X_60fps.mp4 or video_xxx_4X_120fps.mp4
    factor_tag = f"{slow_factor}X_"
    candidates = [
        f
        for f in os.listdir(BASE_DIR)
        if f.startswith(base_no_ext + "_") and factor_tag in f and f.endswith(".mp4")
    ]
    if not candidates:
        raise FileNotFoundError(
            f"Could not find interpolated {slow_factor}x video for base '{base_no_ext}'."
        )

    interp_name = candidates[0]
    interp_path = os.path.join(BASE_DIR, interp_name)
    print("Found interpolated video:", interp_path)

    # 4) Slow down the video by 'slow_factor' (true slow motion), drop audio
    pts_factor = slow_factor
    tmp_slow_path = os.path.join(
        BASE_DIR, f"{base_no_ext}_slow_{slow_factor}x_raw.mp4"
    )
    cmd_ffmpeg_slow = [
        "ffmpeg",
        "-y",
        "-i",
        interp_path,
        "-filter:v",
        f"setpts={pts_factor}*PTS",
        "-an",
        tmp_slow_path,
    ]
    print("Running ffmpeg slowmo:", " ".join(cmd_ffmpeg_slow))
    subprocess.run(cmd_ffmpeg_slow, check=True, cwd=BASE_DIR)

    final_path = tmp_slow_path

    # 5) Optional resolution change
    if resolution == "720p":
        resized_path = os.path.join(
            BASE_DIR, f"{base_no_ext}_slow_{slow_factor}x_720p.mp4"
        )
        cmd_ffmpeg_scale = [
            "ffmpeg",
            "-y",
            "-i",
            final_path,
            "-vf",
            "scale=-2:720",
            resized_path,
        ]
        print("Running ffmpeg scale:", " ".join(cmd_ffmpeg_scale))
        subprocess.run(cmd_ffmpeg_scale, check=True, cwd=BASE_DIR)
        final_path = resized_path
    elif resolution == "original":
        pass
    else:
        raise ValueError("resolution must be 'original' or '720p'")

    # 6) Move final result into OUTPUT_DIR
    final_name = os.path.basename(final_path)
    stored_path = os.path.join(OUTPUT_DIR, final_name)
    shutil.move(final_path, stored_path)

    print("Final slow-mo video stored at:", stored_path)
    return os.path.abspath(stored_path)


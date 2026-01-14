import os, subprocess, uuid, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIFE_DIR = ROOT  # same folder


def run_rife(video_path: str, exp: int) -> str:
    """
    exp = 1 → 2×
    exp = 2 → 4×
    exp = 3 → 8×
    """

    basename = os.path.basename(video_path)
    workdir = RIFE_DIR

    # Copy into RIFE folder
    dst = os.path.join(workdir, basename)
    if os.path.abspath(video_path) != dst:
        shutil.copy2(video_path, dst)

    # Run RIFE
    cmd = [
        "python3", "inference_video.py",
        "--exp", str(exp),
        "--video", basename,
        "--fps", "120"
    ]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, cwd=workdir)

    # Find output e.g. video_xxx_2X_60fps.mp4
    prefix = os.path.splitext(basename)[0]
    candidates = [
        f for f in os.listdir(workdir)
        if f.startswith(prefix + f"_{2**exp}X_") and f.endswith(".mp4")
    ]
    if not candidates:
        raise Exception("RIFE output video not found!")

    final = candidates[0]
    final_path = os.path.join(workdir, final)

    # Move to outputs/
    out_name = prefix + f"_slowmo_{2**exp}x.mp4"
    dest = os.path.join(ROOT, "outputs", out_name)
    shutil.move(final_path, dest)

    return dest


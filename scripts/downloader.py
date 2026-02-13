import os
import urllib.request
import random
from datetime import datetime
import time
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

# ---------------- CONFIG ----------------

TOTAL_FILES = 500
VIDEO_RATIO = 0.25
START_YEAR = 2010
END_YEAR = 2026
MAX_WORKERS = 8

OUTPUT_DIR = "media"
BASE_VIDEO = "base_video.mp4"

IMAGE_URL = "https://picsum.photos/800/600"
BASE_VIDEO_URL = "https://samplelib.com/lib/preview/mp4/sample-20s.mp4"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ----------------------------------------


def random_date():
    year = random.randint(START_YEAR, END_YEAR)
    month = random.randint(1, 12)

    if month in [1, 3, 5, 7, 8, 10, 12]:
        day = random.randint(1, 31)
    elif month in [4, 6, 9, 11]:
        day = random.randint(1, 30)
    else:
        if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
            day = random.randint(1, 29)
        else:
            day = random.randint(1, 28)

    hour = random.randint(0, 23)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)

    return datetime(year, month, day, hour, minute, second)


def ensure_base_video():
    if not os.path.exists(BASE_VIDEO):
        print("Downloading base video...")
        urllib.request.urlretrieve(BASE_VIDEO_URL, BASE_VIDEO)


def create_unique_video(output_path):
    start = random.uniform(0, 10)
    duration = random.uniform(2, 6)
    bitrate = random.randint(600, 1500)

    scale_width = random.choice([640, 720, 800])
    scale_height = int(scale_width * 9 / 16)

    cmd = [
        "ffmpeg",
        "-y",
        "-ss", str(start),
        "-t", str(duration),
        "-i", BASE_VIDEO,
        "-vf", f"scale={scale_width}:{scale_height}",
        "-b:v", f"{bitrate}k",
        "-c:a", "copy",
        output_path
    ]

    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def download_and_stamp(index, dt, media_type):
    if media_type == "image":
        filename = os.path.join(
            OUTPUT_DIR,
            f"IMG_{dt.strftime('%Y%m%d_%H%M%S')}.jpg"
        )
        urllib.request.urlretrieve(IMAGE_URL, filename)

    else:
        filename = os.path.join(
            OUTPUT_DIR,
            f"VID_{dt.strftime('%Y%m%d_%H%M%S')}.mp4"
        )
        create_unique_video(filename)

    timestamp = time.mktime(dt.timetuple())
    os.utime(filename, (timestamp, timestamp))

    return f"{filename} → {dt}"


# ---------------- MAIN ----------------

ensure_base_video()

dates = sorted([random_date() for _ in range(TOTAL_FILES)])

media_types = [
    "video" if random.random() < VIDEO_RATIO else "image"
    for _ in range(TOTAL_FILES)
]

with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
    futures = [
        executor.submit(download_and_stamp, i, dt, media_types[i])
        for i, dt in enumerate(dates)
    ]

    for future in as_completed(futures):
        print(future.result())

print("Done.")

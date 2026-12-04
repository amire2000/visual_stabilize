"""Generate a side-by-side camera-shake motivation video with FFmpeg."""

from pathlib import Path
import shutil
import subprocess


JITTER_X = 25
JITTER_Y = 16
OUTPUT_PATH = Path("docs/modules/00-motivation/images/stabilization-effect.mp4")


def build_filter() -> str:
    """Build the FFmpeg graph for shaky and stable views of one scene."""
    return (
        "color=c=0x263238:s=800x500:r=30:d=8,"
        "drawgrid=w=80:h=80:t=2:c=0x78909C@0.7,"
        "drawbox=x=105:y=95:w=130:h=95:color=0x90CAF9:t=fill,"
        "drawbox=x=515:y=275:w=155:h=115:color=0xA5D6A7:t=fill,"
        "drawbox=x=385:y=225:w=30:h=30:color=0xFF5252:t=fill,"
        "drawbox=x=370:y=210:w=60:h=60:color=white:t=3,split=2[left][right];"
        f"[left]crop=640:360:x='80+{JITTER_X}*sin(2*PI*t*2.3)"
        "+8*sin(2*PI*t*5.1)':y='70+"
        f"{JITTER_Y}*sin(2*PI*t*1.7)',"
        "drawbox=x=318:y=140:w=4:h=60:color=0xFFD54F:t=fill,"
        "drawbox=x=290:y=168:w=60:h=4:color=0xFFD54F:t=fill[shaky];"
        "[right]crop=640:360:x=80:y=70,"
        "drawbox=x=318:y=140:w=4:h=60:color=0xFFD54F:t=fill,"
        "drawbox=x=290:y=168:w=60:h=4:color=0xFFD54F:t=fill[stable];"
        "[shaky][stable]hstack=inputs=2,"
        "drawbox=x=638:y=0:w=4:h=360:color=white:t=fill,"
        "drawtext=text='SHAKY INPUT':x=20:y=20:fontsize=26:fontcolor=white:"
        "box=1:boxcolor=black@0.6:boxborderw=8,"
        "drawtext=text='STABILIZED VIEW':x=660:y=20:fontsize=26:fontcolor=white:"
        "box=1:boxcolor=black@0.6:boxborderw=8,format=yuv420p"
    )


def main() -> None:
    """Generate the lesson MP4 or stop with a useful prerequisite message."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SystemExit("FFmpeg is required. Install it and run this demo again.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            build_filter(),
            "-c:v",
            "libx264",
            "-movflags",
            "+faststart",
            str(OUTPUT_PATH),
        ],
        check=True,
    )
    print(f"Created {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

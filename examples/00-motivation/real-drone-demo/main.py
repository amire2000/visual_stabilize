"""Generate a labeled raw-versus-stabilized comparison from real UAV footage."""

from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import tempfile
from urllib.error import URLError
from urllib.request import urlopen


SOURCE_URL = (
    "https://raw.githubusercontent.com/oruscam/RIVeR/"
    "99f02f98a0e3d1a01512412b3b56f317ae0be7ca/"
    "examples/data/videos/nadir/canuelas.mp4"
)
SOURCE_SHA256 = "af822479957788fbe54f3eaa976d09076e344c9a14ccf97278170bca0a11adda"
OUTPUT_PATH = Path("docs/modules/00-motivation/images/real-drone-stabilization.mp4")


def download_source(destination: Path) -> None:
    """Download the pinned CC BY 4.0 RIVeR sample video."""
    try:
        with urlopen(SOURCE_URL, timeout=30) as response:
            with destination.open("wb") as output:
                shutil.copyfileobj(response, output)
    except URLError as error:
        raise SystemExit(f"Could not download the RIVeR sample: {error}") from error


def digest(path: Path) -> str:
    """Return a file's SHA-256 digest without loading it all into memory."""
    checksum = sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def comparison_filter() -> str:
    """Build the labeled side-by-side raw and stabilized video filter."""
    return (
        "[0:v]scale=640:360,"
        "drawbox=x=258:y=100:w=4:h=60:color=yellow:t=fill,"
        "drawbox=x=230:y=128:w=60:h=4:color=yellow:t=fill,"
        "drawtext=text='RAW DRONE VIDEO':x=18:y=18:fontsize=24:fontcolor=white:"
        "box=1:boxcolor=black@0.65:boxborderw=7,"
        "drawtext=text='CAMERA SHAKE - WATCH BANK MOVE UNDER MARKER':"
        "x=18:y=315:fontsize=16:fontcolor=yellow:"
        "box=1:boxcolor=black@0.65:boxborderw=6[left];"
        "[1:v]scale=640:360,"
        "drawbox=x=258:y=100:w=4:h=60:color=yellow:t=fill,"
        "drawbox=x=230:y=128:w=60:h=4:color=yellow:t=fill,"
        "drawtext=text='STABILIZED VIEW':x=18:y=18:fontsize=24:fontcolor=white:"
        "box=1:boxcolor=black@0.65:boxborderw=7[right];"
        "[left][right]hstack=inputs=2,"
        "drawbox=x=638:y=0:w=4:h=360:color=white:t=fill,format=yuv420p"
    )


def main() -> None:
    """Download, verify, stabilize, label, and save the real UAV comparison."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise SystemExit("FFmpeg is required. Install it and run this demo again.")

    filters = subprocess.run(
        [ffmpeg, "-hide_banner", "-filters"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    if "vidstabdetect" not in filters or "vidstabtransform" not in filters:
        raise SystemExit("FFmpeg must include vidstabdetect and vidstabtransform.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary_directory:
        temporary = Path(temporary_directory)
        source = temporary / "canuelas.mp4"
        transforms = temporary / "transforms.trf"
        stabilized = temporary / "stabilized.mp4"

        download_source(source)
        if digest(source) != SOURCE_SHA256:
            raise SystemExit("Downloaded RIVeR sample failed its SHA-256 check.")

        subprocess.run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(source),
                "-vf",
                "vidstabdetect=shakiness=10:accuracy=15:stepsize=6:"
                f"mincontrast=0.15:result={transforms}",
                "-f",
                "null",
                "-",
            ],
            check=True,
        )
        subprocess.run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(source),
                "-vf",
                f"vidstabtransform=input={transforms}:smoothing=15:"
                "optzoom=2:zoom=2:interpol=bicubic",
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                str(stabilized),
            ],
            check=True,
        )
        subprocess.run(
            [
                ffmpeg,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(source),
                "-i",
                str(stabilized),
                "-filter_complex",
                comparison_filter(),
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "21",
                "-movflags",
                "+faststart",
                str(OUTPUT_PATH),
            ],
            check=True,
        )

    print(f"Created {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

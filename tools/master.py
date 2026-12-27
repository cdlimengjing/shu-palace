"""Read the archive without loading Blender or a cloud SDK. Python 3.11+."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_bytes())


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify_manifest():
    shots = read("records/takes.json")
    feature = read("evidence/全片核验.json")
    audit = read("evidence/动作检查.json")
    report = read("evidence/交付核验.json")
    masters = [v for k, v in report.items() if k.endswith(".mp4") and v["streams"][0]["nb_frames"] == "4320"]
    check(len(masters) == 1, "Missing or ambiguous final cut")
    check(len(shots) == len({row[0] for row in shots}) == 30, "Shot keys")
    frames = reused = 0
    for (key, name, size, *_), shot in zip(shots, feature["shots"], strict=True):
        check((name, size) == (shot["name"], shot["frames"]), key)
        frames += size
        if shot["source"] == "原片无损帧":
            reused += size
    check(frames == 3600 and reused == 2004, "Source coverage")
    check(audit["total"] == sum(audit["contact"].values()) == 2448 and not audit["exceptions"], "Contact audit")
    check(len(audit["street_4s_5s"]) == 81 and min(audit["street_4s_5s"].values()) >= .43, "Street audit")
    return masters[0]


def verify_media(path, seconds):
    info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]))
    v, a = info["streams"]
    check((v["codec_name"], v["width"], v["height"], v["r_frame_rate"], int(v["nb_frames"])) ==
          ("h264", 1920, 1080, "24/1", seconds * 24), "Video format or frame count")
    check(a["codec_name"] == "aac" and int(a["sample_rate"]) == 48000 and a["channels"] == 2, "Audio format")
    for s in (v, a):
        check(float(s["start_time"]) == 0 and abs(float(s["duration"]) - seconds) < .001, "Timestamp mismatch")
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"], check=True)


def extract(path, which, target):
    # Video is cut on IDRs. Re-encode AAC to account for padding and apply the end fade.
    start, seconds = {"intro": (0, 30), "feature": (30, 150)}[which]
    check(not target.exists() and target.suffix.lower() == ".mp4", "Choose a new .mp4 path")
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    with TemporaryDirectory(dir=target.parent) as tmp:
        video = str(Path(tmp) / "picture.mp4")
        clip = Path(tmp) / "clip.mp4"
        sp.run(ff + ["-ss", str(start), "-i", str(path), "-an", "-frames:v", str(24 * seconds),
                     "-c:v", "copy", video], check=True)
        filters = f"atrim=duration={seconds},asetpts=PTS-STARTPTS"
        if which == "intro":
            filters += ",afade=t=out:st=29.25:d=0.75"
        sp.run(ff + ["-i", video, "-ss", str(start), "-i", str(path), "-map", "0:v:0", "-map", "1:a:0",
                     "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-af", filters,
                     "-movflags", "+faststart", str(clip)], check=True)
        verify_media(clip, seconds)
        with clip.open("rb") as source, target.open("xb") as dest:
            import shutil
            shutil.copyfileobj(source, dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path, nargs="?")
    parser.add_argument("--extract", choices=["intro", "feature"])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if bool(args.out) != bool(args.extract) or (args.extract and not args.movie):
        parser.error("--extract requires a movie and --out")
    manifest = verify_manifest()
    print("Archive OK / 30 shots / 3600 feature frames / 2448 contact checks")
    if args.movie:
        with args.movie.open("rb") as f:
            check(hashlib.file_digest(f, "sha256").hexdigest() == manifest["sha256"], "Unexpected master")
        verify_media(args.movie, 180)
        print("Master OK / SHA-256 / complete decode / 4320 frames")
        if args.extract:
            extract(args.movie, args.extract, args.out)
            print("Extract OK", args.out)

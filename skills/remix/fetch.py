#!/usr/bin/env python3
"""
fetch.py - turn a short video (URL or local file) into the raw material for a
breakdown: metadata, a word-timed transcript, the spoken hook, the cut points
and a handful of keyframes to read the on-screen text from.

Nothing here writes a script. It gathers evidence so the remix skill can name
the formula the video used and write the user's own version of that shape.

Usage
  python3 fetch.py URL --out DIR                      # download + analyse
  python3 fetch.py video.mp4 --out DIR                # a file you already have
  python3 fetch.py URL --out DIR --apify-json item.json
        # yt-dlp could not get it (Instagram usually needs a login); merge an
        # Apify dataset item instead, and download its video URL if it has one
  python3 fetch.py median items.json                  # median views of a list
        # items: an Apify dataset export or `yt-dlp --flat-playlist -J` output

Transcription (--stt), in the order "auto" tries them:
  subs           the platform's own captions, if yt-dlp found any (free)
  faster-whisper local, if the Python package is installed (free)
  whisper        local openai-whisper CLI, if installed (free)
  elevenlabs     ElevenLabs Scribe, only if ELEVENLABS_API_KEY is set (paid,
                 uploads the audio)
  apify          use the transcript inside --apify-json, if it has one
  none           skip

Needs: yt-dlp and ffmpeg on PATH. Standard library only otherwise.
"""

import argparse
import glob
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import urllib.request
import uuid

HOOK_SECONDS = 3.0
PAUSE_SPLIT = 0.45          # a silence this long ends a beat
MAX_FRAMES = 12


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def platform_of(url):
    u = url.lower()
    for key, name in (("instagram.com", "instagram"), ("tiktok.com", "tiktok"),
                      ("facebook.com", "facebook"), ("fb.watch", "facebook"),
                      ("youtube.com", "youtube"), ("youtu.be", "youtube")):
        if key in u:
            return name
    return "file" if os.path.exists(url) else "other"


# ---------------------------------------------------------------- download

def ytdlp_fetch(url, out):
    """Returns (info, error). Keeps the metadata even when the video itself
    will not download, and retries once with a plain single-file format,
    which gets past most 403s on the merged-stream formats."""
    if not shutil.which("yt-dlp"):
        return None, "yt-dlp is not installed"
    tmpl = os.path.join(out, "video.%(ext)s")
    base = ["yt-dlp", "--no-playlist", "--no-warnings", "--write-info-json",
            "--write-subs", "--write-auto-subs", "--sub-langs", "en.*,en",
            "--sub-format", "json3/vtt", "-o", tmpl]
    err = None
    for fmt in ("bv*[height<=1280][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "18/b"):
        r = run(base + ["-f", fmt, "--merge-output-format", "mp4", url], timeout=600)
        if r.returncode == 0:
            err = None
            break
        err = ((r.stderr or r.stdout).strip().splitlines()[-1:] or ["unknown error"])[0]
    info_path = os.path.join(out, "video.info.json")
    if not os.path.exists(info_path):
        return None, err
    with open(info_path, encoding="utf-8") as fh:
        return json.load(fh), (f"metadata only, video download failed: {err}" if err else None)


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as fh:
        shutil.copyfileobj(resp, fh)


# ---------------------------------------------------------------- metadata

def first(d, *paths):
    """First non-empty value among dotted paths into a nested dict."""
    for path in paths:
        cur = d
        for part in path.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                cur = None
                break
        if cur not in (None, "", []):
            return cur
    return None


def meta_from_ytdlp(info, url):
    return {
        "url": url,
        "platform": platform_of(url),
        # YouTube's uploader_id is "@handle"; Instagram's is a number, and its
        # readable handle is in "channel".
        "account": (info.get("uploader_id") if str(info.get("uploader_id") or "").startswith("@")
                    else info.get("channel") or info.get("uploader_id") or info.get("uploader")),
        "account_name": info.get("uploader") or info.get("channel"),
        "followers": info.get("channel_follower_count"),
        "views": info.get("view_count"),
        "likes": info.get("like_count"),
        "comments": info.get("comment_count"),
        "duration": info.get("duration"),
        "posted": info.get("upload_date"),
        "title": info.get("title"),
        "caption": info.get("description"),
        "source": "yt-dlp",
    }


def meta_from_apify(item, url):
    return {
        "url": url or first(item, "url", "webVideoUrl", "inputUrl"),
        "platform": platform_of(url or first(item, "url", "webVideoUrl") or ""),
        "account": first(item, "ownerUsername", "authorMeta.name", "pageName",
                         "user.name", "channelName", "author"),
        "account_name": first(item, "ownerFullName", "authorMeta.nickName", "pageName"),
        "followers": first(item, "authorMeta.fans", "ownerFollowersCount",
                           "followersCount", "user.followers"),
        "views": first(item, "videoPlayCount", "playCount", "videoViewCount",
                       "viewsCount", "views", "plays"),
        "likes": first(item, "likesCount", "diggCount", "likes", "reactionsCount"),
        "comments": first(item, "commentsCount", "commentCount", "comments"),
        "duration": first(item, "videoDuration", "videoMeta.duration", "duration",
                          "lengthSeconds"),
        "posted": first(item, "timestamp", "createTimeISO", "date", "time"),
        "title": first(item, "title"),
        "caption": first(item, "caption", "text", "description"),
        "video_url": first(item, "videoUrl", "videoMeta.downloadAddr",
                           "mediaUrls.0", "playable_url", "videoUrlHd"),
        "source": "apify",
    }


# ---------------------------------------------------------------- transcript

def words_from_json3(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    words = []
    for ev in data.get("events", []):
        base = ev.get("tStartMs", 0) / 1000
        for seg in ev.get("segs", []) or []:
            w = seg.get("utf8", "").strip()
            if not w or w == "\n":
                continue
            start = base + seg.get("tOffsetMs", 0) / 1000
            words.append({"w": w, "start": round(start, 2), "end": None})
    for i, w in enumerate(words):
        w["end"] = words[i + 1]["start"] if i + 1 < len(words) else round(w["start"] + 0.4, 2)
    return words


def ts(s):
    h, m, rest = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest)


def words_from_vtt(path):
    """VTT cues -> evenly spread word times inside each cue. Rough, but it
    gets the hook window right, which is what matters."""
    words, seen = [], set()
    text = open(path, encoding="utf-8").read()
    for block in text.split("\n\n"):
        m = re.search(r"(\d+:\d+:\d+[.,]\d+)\s+-->\s+(\d+:\d+:\d+[.,]\d+)", block)
        if not m:
            continue
        start, end = ts(m.group(1)), ts(m.group(2))
        body = re.sub(r"<[^>]+>", "", block[m.end():]).strip()
        body = " ".join(l for l in body.splitlines() if l.strip())
        if not body or body in seen:          # auto-subs repeat rolling lines
            continue
        seen.add(body)
        toks = body.split()
        step = (end - start) / max(len(toks), 1)
        for i, t in enumerate(toks):
            words.append({"w": t, "start": round(start + i * step, 2),
                          "end": round(start + (i + 1) * step, 2)})
    return words


def extract_audio(video, out):
    wav = os.path.join(out, "audio.wav")
    if not os.path.exists(wav):
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vn",
             "-ac", "1", "-ar", "16000", wav])
    return wav if os.path.exists(wav) else None


def stt_faster_whisper(video, out):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    import wave
    import numpy as np                       # a faster-whisper dependency
    # Hand it samples, not a path: its own decoder goes through PyAV, and
    # newer PyAV releases reject the arguments faster-whisper passes.
    with wave.open(extract_audio(video, out), "rb") as wf:
        pcm = wf.readframes(wf.getnframes())
    audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    model = WhisperModel(os.environ.get("CK_WHISPER_MODEL", "small"),
                         device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, word_timestamps=True)
    return [{"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)}
            for s in segs for w in (s.words or [])]


def stt_whisper_cli(video, out):
    if not shutil.which("whisper"):
        return None
    run(["whisper", extract_audio(video, out), "--model",
         os.environ.get("CK_WHISPER_MODEL", "small"), "--word_timestamps", "True",
         "--output_format", "json", "--output_dir", out], timeout=1800)
    path = os.path.join(out, "audio.json")
    if not os.path.exists(path):
        return None
    data = json.load(open(path, encoding="utf-8"))
    return [{"w": w["word"].strip(), "start": round(w["start"], 2), "end": round(w["end"], 2)}
            for s in data.get("segments", []) for w in s.get("words", [])]


def stt_elevenlabs(video, out):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        return None
    wav = extract_audio(video, out)
    boundary = uuid.uuid4().hex
    fields = {"model_id": os.environ.get("CK_SCRIBE_MODEL", "scribe_v1"),
              "timestamps_granularity": "word", "tag_audio_events": "false"}
    body = b""
    for k, v in fields.items():
        body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n"
                 f"{v}\r\n").encode()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
             f"filename=\"audio.wav\"\r\nContent-Type: audio/wav\r\n\r\n").encode()
    body += open(wav, "rb").read() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/speech-to-text", data=body, method="POST",
        headers={"xi-api-key": key,
                 "Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.load(resp)
    return [{"w": w["text"].strip(), "start": round(w["start"], 2), "end": round(w["end"], 2)}
            for w in data.get("words", []) if w.get("type") == "word"]


def words_from_apify(item):
    t = first(item, "transcript", "transcription", "transcriptText", "subtitles")
    if isinstance(t, str) and t.strip():
        # No timings: spread at 2.75 words/second (165 wpm) so the hook window
        # is approximately right. Flagged as approximate in the output.
        toks = t.split()
        return [{"w": w, "start": round(i / 2.75, 2), "end": round((i + 1) / 2.75, 2)}
                for i, w in enumerate(toks)], True
    if isinstance(t, list) and t and isinstance(t[0], dict):
        words = []
        for seg in t:
            text = seg.get("text", "")
            s, e = float(seg.get("start", 0)), float(seg.get("end", seg.get("start", 0)))
            toks = text.split()
            step = (e - s) / max(len(toks), 1)
            words += [{"w": w, "start": round(s + i * step, 2), "end": round(s + (i + 1) * step, 2)}
                      for i, w in enumerate(toks)]
        return words, False
    return None, False


def transcribe(mode, video, out, item=None):
    subs = sorted(glob.glob(os.path.join(out, "video*.json3"))) + \
        sorted(glob.glob(os.path.join(out, "video*.vtt")))
    order = ["subs", "apify", "faster-whisper", "whisper", "elevenlabs"] if mode == "auto" else [mode]
    for m in order:
        try:
            if m == "subs" and subs:
                p = subs[0]
                words = words_from_json3(p) if p.endswith(".json3") else words_from_vtt(p)
                if words:
                    return words, "platform captions", False
            elif m == "apify" and item:
                words, approx = words_from_apify(item)
                if words:
                    return words, "apify transcript", approx
            elif m == "faster-whisper" and video:
                words = stt_faster_whisper(video, out)
                if words:
                    return words, "faster-whisper (local)", False
            elif m == "whisper" and video:
                words = stt_whisper_cli(video, out)
                if words:
                    return words, "whisper (local)", False
            elif m == "elevenlabs" and video:
                words = stt_elevenlabs(video, out)
                if words:
                    return words, "elevenlabs scribe", False
        except Exception as exc:                       # try the next one
            print(f"  stt {m} failed: {exc}", file=sys.stderr)
    return [], None, False


NOISE_RE = re.compile(r"^[\[(].*[\])]$")


def clean(words):
    """Drop [music], (applause) and similar tags; keep real words only."""
    out = []
    for w in words:
        t = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", w["w"]).strip()
        if t and not NOISE_RE.match(t):
            out.append(dict(w, w=t))
    return out


def beats_from_words(words):
    """Split on pauses and sentence ends: one line per beat, the format
    script/beats.py reads."""
    lines, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt and w["end"] is not None else 0
        if not nxt or gap >= PAUSE_SPLIT or re.search(r"[.!?]$", w["w"]):
            lines.append({"start": cur[0]["start"], "end": cur[-1]["end"],
                          "text": " ".join(x["w"] for x in cur)})
            cur = []
    return lines


# ---------------------------------------------------------------- picture

def scene_cuts(video, threshold=0.3):
    r = run(["ffmpeg", "-hide_banner", "-i", video, "-vf",
             f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"])
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def video_duration(video):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", video])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def grab_frames(video, out, cuts, duration):
    fdir = os.path.join(out, "frames")
    os.makedirs(fdir, exist_ok=True)
    times = [0.3, 1.2, 2.5]
    edges = [0.0] + cuts + [duration or (cuts[-1] + 2 if cuts else 10)]
    times += [round((a + b) / 2, 2) for a, b in zip(edges, edges[1:]) if b - a > 0.6]
    times = sorted({t for t in times if not duration or t < duration})
    if len(times) > MAX_FRAMES:                       # keep the hook frames + spread
        rest = times[3:]
        step = len(rest) / (MAX_FRAMES - 3)
        times = times[:3] + [rest[int(i * step)] for i in range(MAX_FRAMES - 3)]
    saved = []
    for i, t in enumerate(times):
        path = os.path.join(fdir, f"{i:02d}_{t:06.2f}s.jpg")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", video,
             "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", path])
        if os.path.exists(path):
            saved.append(path)
    return saved


# ---------------------------------------------------------------- commands

def cmd_fetch(args):
    out = os.path.abspath(os.path.expanduser(args.out))
    os.makedirs(out, exist_ok=True)
    src = args.source
    item, meta, video, notes = None, None, None, []

    if args.apify_json:
        with open(args.apify_json, encoding="utf-8") as fh:
            data = json.load(fh)
        item = data[0] if isinstance(data, list) else data
        meta = meta_from_apify(item, None if os.path.exists(src) else src)

    if os.path.exists(src):
        video = os.path.abspath(src)
        meta = meta or {"url": None, "platform": "file", "source": "local file"}
    elif not item:
        info, err = ytdlp_fetch(src, out)
        if err:
            notes.append(f"yt-dlp: {err}")
        if info is None:
            meta = {"url": src, "platform": platform_of(src), "source": None}
        else:
            meta = meta_from_ytdlp(info, src)
    if not video:
        found = [p for p in glob.glob(os.path.join(out, "video.*"))
                 if p.endswith((".mp4", ".webm", ".mkv", ".mov"))]
        if found:
            video = found[0]
        elif item and meta.get("video_url"):
            try:
                video = os.path.join(out, "video.mp4")
                download(meta["video_url"], video)
            except Exception as exc:
                video = None
                notes.append(f"could not download the Apify video URL: {exc}")

    words, stt_src, approx = transcribe(args.stt, video, out, item) if args.stt != "none" else ([], None, False)
    words = clean(words)
    beats = beats_from_words(words)
    hook_words = [w["w"] for w in words if w["start"] < HOOK_SECONDS]
    duration = (video and video_duration(video)) or meta.get("duration")
    duration = round(duration, 1) if isinstance(duration, (int, float)) else duration
    cuts = scene_cuts(video) if video else []
    frames = grab_frames(video, out, cuts, duration) if video else []

    result = {
        "meta": meta,
        "video": video,
        "duration": duration,
        "transcript_source": stt_src,
        "transcript_approximate_timing": approx,
        "words": len(words),
        "wpm": round(len(words) / (duration / 60), 1) if words and duration else None,
        "hook_spoken": " ".join(hook_words),
        "beats": beats,
        "cuts": cuts,
        "seconds_per_shot": round(duration / (len(cuts) + 1), 2) if duration else None,
        "frames": frames,
        "notes": notes,
    }
    with open(os.path.join(out, "breakdown.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(b["text"] for b in beats) + ("\n" if beats else ""))
    # The original script as said, timed, for the side-by-side in the output.
    def mmss(t):
        return f"{int(t // 60)}:{t % 60:04.1f}"
    with open(os.path.join(out, "original_script.txt"), "w", encoding="utf-8") as fh:
        who = meta.get("account") or meta.get("account_name") or "unknown"
        fh.write(f"# original script, as said, by {who} ({meta.get('url') or 'local file'})\n")
        fh.write("# for study only: never reuse these lines\n")
        for b in beats:
            fh.write(f"{mmss(b['start'])}  {b['text']}\n")

    print(f"\nFETCHED  ·  {meta.get('platform')}  ·  {meta.get('account') or '?'}  ·  "
          f"{meta.get('views') if meta.get('views') is not None else '?'} views")
    print("=" * 72)
    print(f"  duration      {duration or '?'}s   cuts {len(cuts)}   "
          f"seconds/shot {result['seconds_per_shot'] or '?'}")
    print(f"  transcript    {stt_src or 'NONE'}" + ("  (timing approximate)" if approx else "")
          + (f"   {result['wpm']} wpm" if result['wpm'] else ""))
    print(f"  hook (<3s)    {result['hook_spoken'] or '(nothing spoken: read the frames)'}")
    print(f"  frames        {len(frames)} in {os.path.join(out, 'frames')}")
    for n in notes:
        print(f"  NOTE          {n}")
    if not video and not item:
        print("  NOTE          no video file, so no cuts or frames.")
        print("  NEXT          run the platform's Apify actor (see SKILL.md), save the item"
              " as JSON and re-run with --apify-json")
    elif not words:
        print("  NEXT          no transcript. Install faster-whisper, set ELEVENLABS_API_KEY,"
              " or use the Apify transcript add-on")
    print(f"\n  wrote {os.path.join(out, 'breakdown.json')}, transcript.txt and original_script.txt\n")


def views_of(it):
    return first(it, "view_count", "videoPlayCount", "playCount", "videoViewCount",
                 "viewsCount", "views", "plays")


def cmd_median(args):
    with open(args.items, encoding="utf-8") as fh:
        data = json.load(fh)
    items = data.get("entries", data) if isinstance(data, dict) else data
    views = [v for v in (views_of(i) for i in items) if isinstance(v, (int, float))]
    if not views:
        sys.exit("no view counts found in that file")
    print(json.dumps({"n": len(views), "median": statistics.median(views),
                      "min": min(views), "max": max(views)}))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "median":
        ap = argparse.ArgumentParser(prog="fetch.py median")
        ap.add_argument("cmd")
        ap.add_argument("items")
        return cmd_median(ap.parse_args())
    ap = argparse.ArgumentParser(description="Fetch and break down one short video.")
    ap.add_argument("source", help="video URL or local file")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--stt", default="auto",
                    choices=["auto", "subs", "apify", "faster-whisper", "whisper",
                             "elevenlabs", "none"])
    ap.add_argument("--apify-json", help="an Apify dataset item (or list) for this video")
    cmd_fetch(ap.parse_args())


if __name__ == "__main__":
    main()

---
name: remix
description: >-
  Take a reel or short the user sends (Instagram, TikTok, Facebook, YouTube
  Shorts link, or a video file) and break down why it works - the hook as
  said and as shown, the formula, the structure, cut pace, length, the ask, and
  how far it beat its own account - then write the user's own version in the
  same shape with their story and numbers. Use when the user pastes a video
  link, says "make me a script like this", "remix this", "why did this go
  viral", "break this video down", "steal the format", or drops several links
  and wants scripts from them.
---

# remix

The user hands you a video that worked. You hand back two things: an honest
breakdown of why it worked, and a script for **their** version of that shape.
Never their copy of that video.

**Copy the formula, never the video.** Keep the hook shape, the structure, the
length, how often the shot changes. Do not keep their script, their jokes, their
voice or their edit. A remix that a viewer could put side by side with the
original and call a copy has failed, and it is also how creators get reported.

## Tools

```bash
python3 fetch.py URL --out ~/.claude/reels-shorts/remix/{slug}
python3 fetch.py video.mp4 --out ~/.claude/reels-shorts/remix/{slug}
python3 fetch.py URL --out DIR --apify-json item.json    # when yt-dlp is blocked
python3 fetch.py median items.json                       # account baseline
```

`fetch.py` downloads the video with yt-dlp, gets a word-timed transcript, pulls
out the spoken hook (everything said before 3.0 seconds), splits the transcript
into beats, finds every cut with ffmpeg scene detection, and saves up to 12
keyframes. It writes `breakdown.json`, `transcript.txt` (one beat per line,
the format `../script/beats.py` reads) and `original_script.txt` (the same
beats with timestamps, for the side-by-side output).

Needs `yt-dlp` and `ffmpeg`. Keep yt-dlp current (`yt-dlp -U`,
`pip install -U yt-dlp` or `uv tool upgrade yt-dlp`): an old one gets 403s
from YouTube. For transcripts it tries, in order: the platform's own captions,
an Apify transcript, local faster-whisper, local whisper, and ElevenLabs Scribe
if `ELEVENLABS_API_KEY` is set. Force one with `--stt`.

## Step 1: get the video

Use one slug per video (`{account}-{short-id}`), so a re-run reuses the files.

**Try yt-dlp first.** It is free and works for YouTube Shorts and most public
TikToks, and sometimes Facebook. Instagram usually needs a login, so expect
that one to fail.

**If yt-dlp fails, use Apify** through the Apify MCP tools (`call-actor`, then
`get-dataset-items`). Say the rough cost before running and cap it with
`maxTotalChargeUsd`. One video is about one to ten cents.

| platform | actor | input for one video | add-ons worth turning on |
| --- | --- | --- | --- |
| Instagram | `apify/instagram-reel-scraper` | `username: ["<reel URL>"]` | `includeDownloadedVideo` (so you get cuts and frames), `includeTranscript` if there is no local STT |
| TikTok | `clockworks/tiktok-scraper` | `postURLs: ["<url>"]` | `shouldDownloadVideos`; transcript add-on if needed |
| Facebook | `apify/facebook-reels-scraper` | `startUrls: [{"url": "<reel URL>"}]` | none; download the `videoUrl` it returns |
| YouTube | none needed | use yt-dlp | |

Save the dataset item to `{dir}/apify.json` and run
`fetch.py URL --out {dir} --apify-json {dir}/apify.json`. It reads the views,
account, caption and transcript out of the item and downloads the video URL if
the item has one.

**Never log into anything on the user's behalf** and never ask for a password.
If a video is private, ask the user for the file.

## Step 2: get the baseline

Raw views are not evidence. 400,000 views on a 2M-follower account is a quiet
Tuesday. 400,000 on a 4,000-follower account found something.

So compute the **outlier multiple**: this video's views divided by the
account's median over its last 12 videos.

- YouTube: `yt-dlp --flat-playlist --playlist-end 12 -J "https://www.youtube.com/@HANDLE/shorts" > recent.json` (free)
- Instagram: `apify/instagram-reel-scraper` with `username: ["HANDLE"]`, `resultsLimit: 12`, `skipPinnedPosts: true`
- TikTok: `clockworks/tiktok-scraper` with `profiles: ["HANDLE"]`, `resultsPerPage: 12`, `excludePinnedPosts: true`
- Facebook: `apify/facebook-reels-scraper` with the page URL and `resultsLimit: 12`

Then `python3 fetch.py median recent.json`. Above 3x is a signal. Below 1.5x is
that account's normal day: say so, because the video then teaches the format,
not a breakout.

If the user only wants the script and not the research, skip this step and
say the breakdown has no baseline.

## Step 3: read it like an editor

Read `breakdown.json`, `transcript.txt`, and **look at the frames**. The first
three frames are the hook as shown. Read the on-screen text off them.

Report, briefly:

```
BREAKDOWN  ·  @account  ·  TikTok  ·  412,000 views  ·  38.4x its median

hook said     "nobody tells you your first 30 videos are supposed to flop"
hook shown    "YOUR FIRST 30 WILL FLOP"  (frame 0, top third, white on black)
formula       #3 Nobody Tells You   (hookscore 87 STRONG)
first frame   motion: walking to camera, mid-sentence
length        31s   ·   14 cuts, a new shot every 2.2s   ·   198 wpm
structure     hook > stake (0:03) > 3 reasons, one per shot > payoff > loop
ask           "follow for part 2", one ask, last 2s
why it works  the claim contradicts what beginners believe; the number is
              specific; the payoff lands on the same word as the hook
```

Score the original hook with `../script/hookscore.py --hook "..."` and name the
formula from `../script/hooks.json`. If none fits, say "unclassified" and
describe the shape. Run `../script/beats.py transcript.txt --wpm {wpm}` (the
`wpm` from breakdown.json, so the timing matches how fast they actually talk) to
see its pacing against the flags. A video that breaks a rule and still worked is worth
pointing out.

## Step 4: get the user's true thing

Ask **one** question before writing: what is your version? The thing that
happened to you, with a number, that fits this shape. Read
`~/.claude/reels-shorts/voice.md` first. Its "Proof I can use" list often already
has the answer, so offer two candidates from it instead of an open question.

If there is no true thing, there is no script. Do not invent one.

## Step 5: write it

Hand off to the `script` skill with the formula already chosen, the target
length set from the original (trimmed to the platform's sweet spot), and the
cut pace as the shot-change target. That skill writes three hooks, scores
them, times the script, humanizes it, and prints the block. At least one of the
three hooks uses the original's formula; the other two must be different
formulas, so the user can see whether the shape or the topic was doing the
work.

Then run `caption` for each platform the user posts on.

## Batch: several links

If the user drops five links, fetch and break down all five first, then print
one comparison table (formula, outlier multiple, length, seconds per shot,
ask). Point out what the winners share. Then ask which one to write. Do not
write five scripts at once: they come out sounding the same and the user films
none of them.

## Output

Always in this order, one after another, so the user can study the original
and then read their version against it:

**1. The breakdown block** (Step 3).

**2. ORIGINAL SCRIPT**: what the creator actually said, timed, from
`original_script.txt`, with the on-screen card for each beat read off the
frames where there is one. Fix obvious transcription errors (brand names,
numbers) and mark the beats: HOOK, STAKE, BODY, PAYOFF, CTA.

```
ORIGINAL SCRIPT  ·  @account  ·  46s  ·  for study only, never reuse these lines

0:00  HOOK    "If you want to build full games with Claude Code, here are five
               plugins..."                          card: BUILD FULL GAMES
0:06  BODY 1  "The first is Claude Code Game Studios, a pack of 49 AI agents..."
...
0:42  CTA     "Comment game down below and I'll send you the link."
```

**3. SUGGESTED SCRIPT**: the user's version from `script`, in the same beat
layout (time, role, line, on-screen card), so the two read side by side. Then
its shot list or scene list.

**4. THE MAP**: a few lines on what carried over and what changed. For
example: "kept: numbered list, one tool per beat, proof on screen, keyword
ask. Changed: hook formula #10 to #4, new device (each tool replaces a job),
keyword GAME to STACK." This is what proves it is a remix and not a copy.

**5. Captions** per platform, from `caption`.

If the user asked for several scripts, repeat 2 to 4 for each, original first
every time.

Append to `~/.claude/reels-shorts/log.md` on "yes", with the source URL, so
`audit` can later tell which remixed formulas worked for this account.

## Never

- Never re-upload, re-post or re-cut someone else's video. The download exists
  to be read, and it stays in the remix folder.
- Never put the original creator's lines in the user's script. Paraphrasing
  them line by line does not count as different.
- Never present the outlier multiple as proof from one video. One video is an
  example; the `viral` skill is where patterns come from.

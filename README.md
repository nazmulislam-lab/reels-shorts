<img src=".claude-plugin/icon.png" alt="reels-shorts icon" width="120" align="right">

# reels-shorts

Fourteen Claude Code skills for short-form video on **Instagram, TikTok,
Facebook and YouTube Shorts**.

Send it a video that worked and it tells you why: the hook as said and as
shown, the formula, the cut pace, and how far the video beat its own account.
Then it writes **your** version of that shape, with your story and your numbers.
It scores the hook before you film, times the script before you record, lints
the caption for each platform, and strips the AI tells out of everything.

**Nothing gets posted.** These skills write. You film and you post.

## Install

```
/plugin marketplace add nazmulislam-lab/reels-shorts
/plugin install reels-shorts@reels-shorts
```

Then the commands are `/reels-shorts:remix`, `/reels-shorts:script` and so on.
You can also just ask ("make me a script like this <link>") and the right skill
loads.

Local copy instead: `git clone` this repo, then
`/plugin marketplace add /path/to/reels-shorts`.

**Then spend ten minutes on your voice file.** Copy `templates/voice.md` to
`~/.claude/reels-shorts/voice.md` and fill it in, or send Claude three of your
own videos and say "write my voice.md from these". Every skill reads it. It
says which platforms you post on, whether you film yourself or do voiceover,
how you talk, and the real numbers you are happy to use. The skills never
invent a number, so an empty proof section means every draft comes back with
`{{your number}}` in it.

### What it needs

| | for | required? |
| --- | --- | --- |
| Python 3.9+ | all tools (standard library only) | yes |
| `ffmpeg` | cut detection and keyframes in `remix` | for remix |
| `yt-dlp` (keep it current: `yt-dlp -U`) | fetching YouTube, TikTok and public videos | for remix and viral |
| [Apify MCP](https://mcp.apify.com) | Instagram and Facebook videos, account baselines, niche research | optional, paid per result |
| a transcriber | `faster-whisper` or `whisper` locally, or `ELEVENLABS_API_KEY` for Scribe | optional; platform captions are tried first |
| your own humanizer skill | `human` hands the rewrite to it if one is installed | optional |

## The fourteen

| skill | what it does |
| --- | --- |
| `remix` | **Paste a link or a file.** Downloads it, transcribes it, finds every cut, pulls the hook and keyframes, ranks it against the account's median, names the formula, then writes your version through `script`. |
| `script` | One idea into a short. Three hooks from [26 formulas](skills/script/hooks.json), scored, then the script, the on-screen text, a timed beat sheet, and a camera shot list or a voiceover scene list. |
| `viral` | Finds what is working in your niche and ranks it by how far each video beat its own account. Writes the swipe file the other skills read. |
| `caption` | The caption per platform, linted: the visible window before "... more", hashtag caps, search terms, one ask. Shorts get a title check. |
| `carousel` | Instagram carousels, TikTok photo mode, Facebook multi-photo. Cover, slide copy, files. |
| `story` | The daily story sequence and which sticker does which job, with honest notes on where stories matter (Instagram) and where they do not (TikTok, Shorts). |
| `profile` | Scores a profile out of 100 on a 12-part rubric, mapped to each platform's fields, then rewrites in fix-first order. |
| `plan` | The week across platforms: what to post, where, cross-posting rules, and the 10 accounts to engage with. |
| `human` | The humanizer. Two scripts that run: a cleaner and a five-check scorer. |
| `comment` | Comments on other people's posts. Nine types, picked by what the post is. |
| `reply` | The thread under your own post, sorted by value, with "reply with a video" flagged. |
| `dm` | Keyword delivery, the first message, the collab pitch, two follow-ups. |
| `repurpose` | One long video, podcast or newsletter into a week of shorts and carousels. |
| `audit` | Post-mortem on what you posted. Ranks by outlier multiple and sends per reach, not views. |

## The tools that actually run

All local, standard-library Python.

```bash
python3 skills/remix/fetch.py URL --out DIR       # video -> transcript, hook, cuts, frames
python3 skills/remix/fetch.py median items.json   # an account's median views
python3 skills/script/hookscore.py hooks.txt      # rank hook options
python3 skills/script/beats.py script.txt --target 30
python3 skills/caption/caption.py caption.txt --platform tiktok --keywords "a,b"
python3 skills/viral/swipe.py captured.tsv
python3 skills/human/humanize.py draft.txt --report
python3 skills/human/detect.py before.txt after.txt
```

`fetch.py` on a YouTube Short:

```
FETCHED  ·  youtube  ·  @veritasium  ·  297607 views
========================================================================
  duration      75.9s   cuts 31   seconds/shot 2.37
  transcript    platform captions   203.3 wpm
  hook (<3s)    The shimmer that you get inside this tiger's eye rock is
  frames        12 in .../frames
```

## Platform numbers live in one file

Caption limits, the "... more" cut, hashtag caps, safe zones, video lengths
and carousel sizes for all four platforms are in
[`platforms/platforms.json`](platforms/platforms.json). `caption.py` and every
skill read it. Platforms change these. When one does, change that file, not
the skills. Last checked: December 2026.

## Where it keeps things

`~/.claude/reels-shorts/`: `voice.md`, `swipe.md` (from `viral`), `plan.md`,
`log.md` (every script you approved, with its formula, for `audit`), and
`remix/<slug>/` (downloaded videos, transcripts, frames).

## Lines it holds

- **Copy the formula, never the video.** `remix` keeps the shape and drops
  the words. Downloads are for reading and stay in the remix folder.
- **Never fabricates** a number, client or result under your name.
- **Never posts, likes, follows, comments or DMs** on your behalf, and never
  logs into your accounts.
- **Research is small and on purpose.** Automated collection is against the
  terms of Instagram, TikTok and Facebook even for public data. Apify does not
  use your account, but the skills tell you so once and keep batches small.

## Credits

Built on [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill)
by Jake Schincariol (MIT): the 26 hook formulas, `hookscore.py`, `beats.py`,
`swipe.py`, `caption.py`, the humanizer and the original Instagram skill texts.
reels-shorts makes them work on four platforms, adds `remix` and `fetch.py`,
and adds Apify and transcription paths. Both copyrights are in
[LICENSE](LICENSE).

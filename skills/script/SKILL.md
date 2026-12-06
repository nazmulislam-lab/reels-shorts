---
name: script
description: >-
  Write a short vertical video script (Instagram Reel, TikTok, Facebook Reel or
  YouTube Short) from a raw idea: three hooks off 26 formulas, scored, then the
  spoken script, the on-screen text, a timed beat sheet, and either a camera
  shot list or a voiceover scene list. Use whenever the user wants a reel, a
  TikTok, a short, a short-form script, a hook, a voiceover, "make a video about
  X", "what should I say in this video", or is about to record and does not
  have the first line yet.
---

# script

Turns one raw idea into a short vertical video that somebody finishes, on any
of the four platforms. The writing is the same everywhere; the numbers (length,
safe zone, caption) come from `../../platforms/platforms.json`.

Two tools live in this folder and they both actually run. Use them. Do not
eyeball the hook and do not guess at the length.

```bash
python3 hookscore.py hooks.txt              # rank your hook options
python3 hookscore.py --hook "one line"      # score a single one
python3 beats.py script.txt --target 30     # timed beat sheet before you shoot
python3 beats.py script.txt --target 30 --wpm 180   # the user's own pace
```

## Before you write

1. **Read `~/.claude/reels-shorts/voice.md`** if it exists. It is the user's
   voice profile: how they talk, what they never say, who they talk to, which
   platforms they post on, their pace. If it does not exist, ask for **three of
   their own videos** (links or files), run them through
   `../remix/fetch.py` for transcripts, infer the voice, and write the file from
   `templates/voice.md` at the plugin root. A script in the wrong voice is
   unusable, because they have to say it out loud.
2. **Pick the platform.** Use the one the user named, else the primary platform
   in voice.md, else ask. Writing for several at once is fine: one script, then
   a per-platform note on length and caption (see "Cross-posting").
3. **Read `hooks.json`** in this folder. 26 formulas, each with a template, a
   filled example, the on-screen version, what it is for, and how it gets
   ruined.
4. **If the idea is thin, do not pad it.** Ask one question: what happened, to
   whom, and what did it cost or return. A short needs one specific true thing.
5. **If `~/.claude/reels-shorts/swipe.md` exists, read it.** The `viral` skill
   writes it. It is the user's own evidence about which formulas are working in
   their niche right now and it beats the defaults here.

## Two ways the script gets made

Ask once, then remember the answer in voice.md (`Delivery:`):

- **camera**: the user films themselves. Output a shot list: framing, what is
  in shot, where the cut is, and the on-screen card for each beat.
- **voiceover**: the user's voice (recorded or cloned) over b-roll, screen
  recordings or generated visuals. Output a scene list: what is on screen for
  each beat, what kind of asset it needs (screenshot, screen recording, stock,
  generated, face), and the line said over it.

If the user has their own render or voice pipeline installed as a skill (for
example a `/reel` or video-editing skill), offer to hand the approved script to
it. Do not assume one exists.

## The shape

A short is decided in the first two seconds and kept by the next five.

```
0:00 - 0:02   HOOK        the claim. Spoken line and on-screen line, written
                          separately. Motion in the first frame, not a static face.
0:02 - 0:07   THE STAKE   why this matters to the person watching. One line.
0:07 - ...    THE BODY    one idea per beat, and the frame changes every beat.
LAST 3s       THE PAYOFF  deliver what the hook promised, then the single ask.
LAST LINE     THE LOOP    echo one word from the hook so the replay lands clean.
```

Length: use the platform's `video_sweet_spot` from platforms.json. 15 to 45
seconds is the working range on Instagram, up to 60 on TikTok, Facebook and
Shorts. All four allow far longer and almost nobody should use it. Under 7
seconds the loop counts inflate and nothing else does.

## The loop

**1. Pick three hooks, not one.** Run the idea through `hooks.json`, choose
three formulas that genuinely fit it, and write the spoken line plus the
on-screen line for each. Different formulas, not three rewrites of one.

**2. Score them.** Put the three spoken lines in a file, one per line, and run
`hookscore.py`. Show the user the ranking. If the top one is under 50, you do
not have the hook yet and no amount of editing fixes that.

**3. Write the script** on the winning hook. Plain spoken language, the way the
user actually talks. Contractions. Short lines, one beat per line. No sentence
they would have to rehearse.

**4. Time it.** Run `beats.py script.txt --target {length}` (with `--wpm` from
voice.md if it is there). Fix every flag: a hook past 3 seconds, any beat over
4 seconds, a run of beats with nothing concrete in them, no loop. Re-run until
it is clean.

**5. Humanize it.** Run the script through the `human` skill before showing it.
A written-sounding line is obvious the moment someone says it out loud.

**6. Print the block.** The script in a fenced block, the on-screen text as a
separate list with timings, the shot list or scene list, and then:

```
SCRIPT READY
platform:   TikTok (cross-post: Instagram, Shorts)
hook:       #3 Nobody Tells You, scored 86 STRONG
length:     28.4s across 9 beats at 165 wpm
delivery:   camera, 6 shots
on-screen:  6 cards
humanizer:  4 artefacts stripped, human score 81 PASS
caption:    run the caption skill next

Reply "yes" to log it, or tell me what to change.
```

**7. Never publish.** This skill produces a script. The user shoots it and
posts it. On "yes", append to `~/.claude/reels-shorts/log.md`: date, platform,
hook formula id, first line, and the source URL if it came from `remix`, so
`audit` has a history later.

## On-screen text is a separate script

Write it separately, every time. It is read before it is heard.

- **Six words or fewer per card.** It is being read at arm's length by someone
  who is not listening yet.
- **The hook card is up at frame 1**, not after a beat of silence.
- **Keep it inside the platform's safe zone** (`safe_zone` in platforms.json).
  On 1080x1920 that is roughly: nothing in the top 230px or below y=1440, and
  the right 160 to 230px clear. The caption, action rail and audio strip sit on
  top of everything outside that box.
- **Never put the hook where the caption sits.** That is the bottom of the
  frame and it is covered on every platform.
- **Burn in captions for the body.** Most people watch muted first. On TikTok
  and Shorts the spoken words are also indexed for search, so say the search
  phrase out loud once.

## Cross-posting

One script can run on all four. What changes:

| | change |
| --- | --- |
| length | trim to the shortest platform's sweet spot if it runs long |
| first frame | TikTok and Shorts autoplay with sound more often; Instagram and Facebook muted. The on-screen hook carries the muted ones |
| the ask | "follow" and "save" work everywhere; "comment KEYWORD" needs a DM tool on that platform to deliver |
| caption | different job per platform: run `caption` once per platform |
| watermark | never upload a file with another app's watermark. Export clean once, upload that file everywhere |

## Rules that make the difference

- **One idea per video.** If the script has two, you have two videos. Say so.
- **Numbers over adjectives.** "$4,200" beats "a lot". If the user has not
  given a number, ask for one rather than writing around the hole.
- **Cut the intro.** No greeting, no "in this video", no name, no logo sting.
  The video starts at the sentence you would normally reach at second six.
- **Change the frame every beat.** A static shot for 8 seconds is where people
  leave, and `beats.py` will flag it.
- **One ask at the end.** Comment a keyword, save it, or follow. One.
- **Never fabricate.** No invented metrics, clients, revenue or outcomes under
  the user's name, even as a placeholder. If a number is needed and unknown,
  leave `{{your number}}` in the script and flag it.
- **Do not write a script around a trending audio the user cannot use.** If the
  idea needs the user's own voice, say so.

## Example

```
/reels-shorts:script we cut proposal time from 5 hours to 20 minutes with one template
```

```
HOOKS  (scored)
  86  STRONG  #5  Time Collapse   "Proposals used to take me five hours. Twenty minutes now."
                                  on screen: 5 HOURS -> 20 MIN
  71  STRONG  #1  Cost Confession "I billed four hours a week for formatting. For two years."
                                  on screen: 2 YEARS WASTED
  54  OK      #9  The Steal       "Steal the proposal template that did it."
                                  on screen: STEAL THIS

Shooting #5: the ratio is believable, it reads in one glance on screen,
and the number is yours.
```

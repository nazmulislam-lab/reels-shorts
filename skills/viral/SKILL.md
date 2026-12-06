---
name: viral
description: >-
  Find the short videos that are actually working right now in the user's niche
  on Instagram, TikTok, Facebook or YouTube Shorts, rank them by how far each
  beat its own account, name the hook formula each one used, and turn that into
  a swipe file they can shoot from. Use when the user says "find viral videos",
  "what's working right now", "what are people posting in my niche", "reverse
  engineer this account", "build me a swipe file", "why is this doing numbers",
  or asks what to make next and has no evidence to answer with.
---

# viral

The research skill. Everything else in this kit writes; this one goes and
looks. Run it monthly, not daily. Formulas last a season.

One tool lives in this folder and it runs:

```bash
python3 swipe.py captured.tsv --out ~/.claude/reels-shorts/swipe.md
```

## The one idea that makes this worth doing

**Raw views are not evidence.** An account with two million followers doing
400,000 views had a quiet Tuesday. An account with four thousand followers
doing 400,000 views found something, and that something is copyable.

So everything here ranks on the **outlier multiple**: views divided by that
account's own recent median. Anything above 3x is a signal. Anything below 1.5x
is that account's normal day and it teaches you nothing, no matter how big the
number looks.

Collect accounts **within about 10x of the user's own size**. A formula that
works at 2M followers often works because it is at 2M followers.

## Step 1: pick the accounts

Ask the user for 6 to 12 accounts, or propose them and get approval:

- **4 direct**: same niche, same offer, slightly ahead.
- **4 adjacent**: different niche, same audience. This is where formats get
  borrowed from before anybody in the niche has them.
- **2 to 4 outsized**: much bigger accounts, for format only, never for
  cadence or tone.

The platform matters less than people think: the same hook grammar runs on all
four. Research where the data is cheapest and write for where the user posts.

Also ask them to open their own **saved collection** and paste ten links. It is
the fastest and most relevant corpus that exists and it is already filtered by
their taste. Those links go through `remix`'s `fetch.py`.

## Step 2: collect

Pick the cheapest route that works:

**YouTube Shorts, free, no login.** View counts and transcripts are public:

```bash
yt-dlp --flat-playlist --playlist-end 40 -J "https://www.youtube.com/@HANDLE/shorts" > channel.json
yt-dlp --skip-download --write-auto-subs --sub-langs "en.*" --sub-format json3 \
  -o hook "https://www.youtube.com/watch?v=VIDEO_ID"
```

Take every caption word with a timestamp under 3.0 seconds. That is the hook,
as said, not as written.

**Instagram, TikTok, Facebook: Apify**, through the Apify MCP tools. One run
per platform, for all accounts at once, last 12 to 20 videos each:

| platform | per-account actor | niche search instead of accounts |
| --- | --- | --- |
| Instagram | `apify/instagram-reel-scraper` (`username`, `resultsLimit`, `skipPinnedPosts`) | `apify/instagram-hashtag-scraper` |
| TikTok | `clockworks/tiktok-scraper` (`profiles`, `resultsPerPage`, `excludePinnedPosts`) | same actor, `hashtags` or `searchQueries` |
| Facebook | `apify/facebook-reels-scraper` (`startUrls` = page URLs, `resultsLimit`) | `apify/facebook-video-search-scraper` |

Before running: say how many videos it will pull and the rough cost (a few
tenths of a cent per video without add-ons) and set `maxTotalChargeUsd`. Do
not turn on transcript or video-download add-ons for the whole batch. Pull the
spoken hook only for the top third (Step 3), through `remix`'s `fetch.py`.

**Rules:**

- **Small and on purpose.** Ten accounts, a dozen or two videos each, once a
  month. Not a crawler, not a background loop, not every account in a hashtag.
- **Public data only.** Never log in on the user's behalf, never ask for a
  password, never touch private accounts.
- **Know the trade-off.** Automated collection is against the terms of use of
  Instagram, TikTok and Facebook, even for public data. Apify does not use the
  user's account, so their account is not what gets flagged, but tell the user
  once and let them decide. The browser route (the user scrolls, you read the
  page they have open) is the fully manual alternative.
- **Copy the formula, never the video.** Attribute every row in the swipe file
  to the account it came from.

**What to capture per video**, in the creator's own words:

| field | notes |
| --- | --- |
| account | handle |
| platform | instagram / tiktok / facebook / youtube |
| followers | from the profile or the actor output |
| median | the middle view count of that account's last 12 videos |
| views | this video |
| hook | the first line, spoken or on screen, verbatim including bad grammar |
| on-screen | the first text card, if different |
| length | seconds |
| cta | what they asked for at the end |

Median is the important one. Without it you are back to ranking by follower
count, which is the thing this skill exists to stop. `remix`'s
`fetch.py median items.json` computes it from an actor's output.

For the actor output, the hook is not in the data, only the caption. So: rank
by outlier multiple first, then run `fetch.py` on the top third to get the
spoken hook. The caption's first line is a fallback, marked as such.

## Step 3: rank it

Fill a tab-separated file with a header row and run the script:

```
account	followers	median	views	hook
@someone	48000	11000	412000	nobody tells you your first 30 videos are supposed to flop
```

```bash
python3 swipe.py captured.tsv --out ~/.claude/reels-shorts/swipe.md
```

It computes the outlier multiple, names the hook formula using the same 26
formulas `script` writes from, scores each hook with `hookscore.py`, and
prints what separates the top third from the bottom third.

## Step 4: say what it means, carefully

Report three things and no more:

1. **Which formulas over-index** in the top third, with counts. Two formulas
   appearing four times each across six accounts is a finding. One appearing
   twice is not.
2. **What the top third have in common structurally** that the bottom third do
   not: hook length, whether the payoff is visual, whether the first frame
   moves, where the ask is, seconds per shot.
3. **The unclassified rows.** Every hook the classifier could not name is
   either noise or a formula that is not in `hooks.json` yet. Read them by
   hand. This is the most valuable column in the output.

Then state the sample size and the confidence in plain words. Forty videos
across six accounts supports a claim. Twelve does not, and saying so is the
difference between research and horoscopes.

## Step 5: turn it into something to shoot

For the top three formulas, write **the user's version**: their own story,
their own number, in the shape that is working. Hand each one to `script` with
the formula id already chosen, or the best single video to `remix`.

Never hand back "make a video like this one". Hand back a hook line they could
say tomorrow.

## Output

```
SWIPE  ·  38 videos  ·  7 accounts  ·  TikTok + Instagram  ·  baseline: account median

OUTLIERS (above 3x)
  38.4x  hook 86  #3  Nobody Tells You   @acct_a  tiktok    412,000  (median 10,700)
  11.2x  hook 79  #9  The Steal          @acct_c  insta     180,000  (median 16,100)
  ...

WHAT IS OVER-INDEXING
  #3 Nobody Tells You   x5 in the top third, 0 in the bottom
  #2 Negative Command   x4
  median hook length    8 words up top, 19 at the bottom

UNCLASSIFIED (6)
  Two of these are the same shape and it is not in hooks.json: a hook that
  opens on someone else's comment read out loud. Worth adding.

YOUR VERSION
  #3  "Nobody tells you the first 20 proposals are supposed to lose."
```

Write the swipe file to `~/.claude/reels-shorts/swipe.md`. `script`, `remix`
and `plan` all read it, which is the point: after this runs once, the rest of
the kit works from the user's own evidence instead of from defaults.

Nothing is posted, followed, liked or messaged by this skill. It reads.

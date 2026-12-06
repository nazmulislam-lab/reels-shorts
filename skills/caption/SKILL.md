---
name: caption
description: >-
  Write the caption for a short video or post on Instagram, TikTok, Facebook or
  YouTube Shorts (title + description for Shorts) - the line that survives the
  "... more" cut, the body, the single ask, the search terms and the hashtags -
  and lint it against that platform's limits before it goes out. Use when the
  user says "write the caption", "caption this", "what do I put in the
  description", "title for my short", has a video or carousel ready and needs
  the text, or asks about hashtags.
---

# caption

One tool lives in this folder and it runs:

```bash
python3 caption.py caption.txt --platform instagram
python3 caption.py caption.txt --platform tiktok --keywords "client proposals,agency pricing"
python3 caption.py caption.txt --platform youtube     # line 1 is linted as the title
```

It prints the caption the way the feed prints it: the visible window in a box,
everything else behind the tap. Read that box before you read anything else
you wrote. Limits come from `../../platforms/platforms.json`.

Cross-posting one video? Write **one caption per platform**. They do different
jobs, and the linter will tell you where they differ.

## First, decide which job this caption has

This is the decision that ruins captions when it is skipped.

**Job A: the video already hooked them.** A short carries its own hook in the
first two seconds, spoken and on screen. The caption is not a second hook and
competing with the video is how you lose both. Its job is the ask, the context
that makes the ask make sense, and the words people search.

**Job B: the caption is the content.** A photo, a single image, a carousel
cover that opens a loop. Here line one is the hook and it works exactly like a
video hook: concrete, short, and cut off at a cliff rather than mid-clause.

Ask which one you are writing. If the user has a video with a strong hook,
write A and say why.

## The shape

```
Line 1      the visible window (about 125 characters on Instagram and Facebook,
            about 100 on TikTok, the title on Shorts). Job A: the ask, plainly.
            Job B: the hook. Never a greeting, never a hashtag, never an emoji
            as the first character.
Body        short paragraphs, one line of white space between each. Two to six
            of them. This is where the search terms live.
The ask     one. Comment a keyword, save it, follow, or DM. One.
Hashtags    the platform's recommended number, on their own line at the bottom.
```

Almost nothing needs the full limit. A caption that earns the tap and then
delivers 600 characters beats one that delivers 1,800.

## Per platform

**Instagram.** Hard cap of **five hashtags** per post since 18 December 2025;
Instagram itself says fewer, targeted tags perform better, and has said tags
are labels, not a reach lever. Search reads the caption text and the name
field.

**TikTok.** The caption is a **search box**. TikTok search reads the caption,
the on-screen text and the spoken words. Put the exact phrase people type in
line one or two, as words in a sentence. No published hashtag cap; three to
five specific tags. The visible window is short and sits over the video, so
line one has to make sense on its own.

**Facebook Reels.** Similar window to Instagram. No hard hashtag cap; two or
three. The audience skews older and reads more, so a plain first sentence
beats a clever one. Links in Reel captions are not reliably clickable.

**YouTube Shorts.** Line one of the file is the **title** (100 characters, about
60 visible over the video). The rest is the description. The first three
hashtags show above the title; more than 60 and YouTube ignores all of them.
The title is the search target: write the phrase people type. Description links
on Shorts are not clickable.

## Hashtags, honestly

Hashtags are labels, not reach. Specific beats generic on every platform.
`#viral`, `#fyp`, `#foryou`, `#explorepage`, `#shorts` describe nothing and the
linter flags them. If the user has a block of twenty saved in their notes app,
that block is now dead weight.

## Search terms matter more than hashtags now

Every one of these platforms searches the caption text. So the phrase the user
wants to be found for goes in the caption as a phrase a human would type, in a
sentence that reads normally. "Client proposals" as words in line three, not
"#clientproposals" in a block at the bottom.

Ask for two or three of those terms, then pass them to the linter with
`--keywords`.

## Rules

- **No link in the caption.** On short video it is dead text. Bio, pinned
  comment where the platform supports it, or DM.
- **One ask.** Two asks is the same as none. `caption.py` counts them.
- **The keyword ask needs a keyword people can type.** One word, no spaces, no
  emoji, and say it out loud in the video too. `Comment CONTRACT` works.
  `Comment "the contract guide"` does not. It also needs a way to deliver:
  check the user has a DM tool on that platform.
- **Write the first comment separately** if there is a link. Say so in the
  receipt.
- **Emoji as punctuation, not decoration.** The linter flags anything over
  4 per 100 characters.
- **Alt text is worth 20 seconds** on photos and carousels.

## The loop

1. Decide Job A or Job B and say which.
2. Draft it, per platform.
3. Run the `human` skill on it. Captions are short, so slop is louder here than
   anywhere else in the kit.
4. Run `caption.py --platform X` with the user's search terms. Fix every FAIL.
   Decide on every WARN out loud rather than silently.
5. Print the copy-ready block per platform, then the receipt:

```
CAPTION READY  ·  TikTok
job:        A - the video carries the hook
visible:    94 of ~100 characters before the cut
ask:        one, comment CONTRACT
hashtags:   4
search:     "client proposals" in line 1, "agency pricing" in line 3
linter:     READY
```

Nothing is posted. The user pastes it.

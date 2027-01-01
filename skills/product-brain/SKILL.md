---
name: product-brain
description: Set up and run the brain for every product test. Each product gets one brain folder that every chat reads, plus a "feed the brain" checklist. The reference loop turns reel links the user sends with notes into what Claude learned: it downloads each reel, pulls frames, audio and a transcript, watches the frames and saves notes. One main-brain chat then picks the concepts and briefs one sub-agent per video. Use at the start of every product test, before any video is made. Also use when the user says "brain", "feed the brain", "reference loop", "main agent", "sub-agents" or "brief the videos", or sends a batch of reference links with notes. The videos themselves are made with a-to-z-content-creation, and published with create-and-post.
---

# Product brain

This is the "AI organic dropshipping workflow" from James Cutajar's reel of 2026-12-30, built on top of the user's
A-to-Z method. It has three parts:

- one brain folder per product;
- a reference loop that teaches the brain what good looks like;
- one main brain that plans the videos and gives each one to its own sub-agent.

**Nothing is generated until the brain is fed.** The A-to-Z rules (credits stated first, one take per shot, nothing
of the competitor's in our videos, no made-up claims) apply everywhere, in every sub-agent too.

## Setup, once per computer

- `yt-dlp` (`pip install yt-dlp` or `winget install yt-dlp`), `ffmpeg`/`ffprobe` (already used by A-to-Z),
  `faster-whisper` (`pip install faster-whisper`) for transcripts.
- Optional: open `G:\Claude Work` as an Obsidian vault. The brain is plain Markdown linked with `[[...]]`.

## The brain folder

There is one brain folder per product, inside the folder A-to-Z already uses. The main brain and every sub-agent read
it. Only the main brain edits `brain.md`.

```
G:\Claude Work\<product>\
  brand\  product\  videos\     A-to-Z, unchanged
  brain\
    brain.md      the page every chat reads first (template below)
    refs.md       the reference loop log, one entry per link
    refs\<id>\    video.mp4  info.json  audio.wav  transcript.txt  frames\  sheet.jpg
    winners.md    best-performing videos, the competitors' and the user's, with numbers
    niche.md      pages and accounts that do well in the niche, and what they repeat
    look\         realism references: settings, light, skin, hands (Pinterest and similar)
```

If `G:` can't be reached (a cloud session), keep the Markdown files in the Drive Content Hub, under
`1 Brand Assets\<product>\brain\`.

## 1. Feed the brain (before any video)

Go through the list below and ask for everything missing in one message.

| Item | Goes in | From |
|---|---|---|
| Reference reel links, each with the user's note on what they like (realism, movement, style, hook). Aim for 50 | `refs.md` | the user, plus niche research |
| Brand: name, logo, colours, tone, product photos | `brand\`, `product\` | A-to-Z Part 1 |
| Access to the finished videos | Content Hub `2 Videos` | Google Drive |
| Competitor accounts and their best reels (link, date, views, likes, comments) | `winners.md` | the user, then Claude |
| The user's own best videos in this niche, with numbers | `winners.md` | Windsor (`get_connectors`, then `show_data_report`), Composio `INSTAGRAM_GET_IG_MEDIA`, or screenshots |
| Pages that do well in the niche | `niche.md` | niche research |
| Realistic look references | `look\` | Pinterest |

To start the main brain, the brand and product kits must exist, at least 10 refs must be analysed, and at least 3
competitors must be in `winners.md`. Until then, say what is missing and keep feeding.

Photos in `look\` are a style guide for light, setting and realism, described in words in the prompts. Never use a
real person's photo as an avatar reference, and never put any of these photos in a video.

## 2. The reference loop (teach it what good looks like)

The loop runs for every link the user sends. Links Claude finds during niche research are shown to the user first, so
they can add their note.

1. **Download.** `yt-dlp --write-info-json -o "brain/refs/<id>/video.%(ext)s" <link>`, where `<id>` is the reel's
   code (the part after `/reel/`). Run it on a machine Instagram answers:
   - the user's PC, adding `--cookies-from-browser chrome` if Instagram asks for a login or returns 429;
   - otherwise the Higgsfield sandbox (`sandbox_exec`, which already has ffmpeg and faster-whisper).

   Instagram blocks downloads from cloud Claude Code containers.
2. **Frames and audio.**
   - On the PC, use A-to-Z `scripts/shots.ps1` for the shot frames and the contact sheet.
   - Anywhere else, ffmpeg: one frame every 0.5 s, tiled 5 across into `sheet.jpg`.
   - Audio: `ffmpeg -i video.mp4 -ar 16000 -ac 1 audio.wav`.
3. **Transcript.** Run faster-whisper `small` on `audio.wav` and write `transcript.txt` with timestamps. Skip this
   when there is only music.
4. **Watch.** Claude can't open a link, so it watches the frames: look at the sheet and the key frames, then run the
   A-to-Z beat map.
5. **Log it** in `refs.md`:

   ```
   ## <id> · @<account> · <date> · <views> views / <likes> likes / <comments> comments
   Link: <url>
   User's note: <word for word>
   Structure: S<1-4> (A-to-Z)   Format: <formats.md id>   Length: <s>   Shots: <n>, avg <s>
   Hook: <text on screen> + <first shot, first 2 s>
   Look: <light, grade, setting, person, how real it looks>
   Sound: <music or voice, BPM, where the drop lands>
   Steal: <structure, pacing, angles: what we copy>
   Never copy: <their footage, audio, logo, text, person>
   TASTE: <x>/24
   ```
6. **Every 10 refs**, rewrite "What good looks like" in `brain.md` with the patterns that repeat in 3 or more refs.
   Patterns that hold across products also go into A-to-Z `references/breakdowns.md`, which is the library shared by
   all products. The brain is for one product only.

The downloads are for study only. They stay in `refs\` and never appear in one of our videos.

## 3. The main brain: plan and brief

The main brain is one chat. It plans and briefs; it never generates.

1. Read `brain.md`, `refs.md`, `winners.md`, `niche.md` and the brand and product kits.
2. **Find the winning concepts.** Look for what got views and comments, in competitors' reels and in the user's own.
   Rank each concept by its evidence and cite the refs behind it.
3. **Pick the batch.**
   - First test: A-to-Z's first 12 videos (2 original concepts, 2 niche remakes, 2 from the niche research, 6 hook
     tests).
   - After that, the user's testing strategy: 5 versions of each winner, theirs or ours.
4. **Write one brief per video** in `videos\<run-id>\brief.md`:

   ```
   Run: <run-id>   Concept: <one line>   Why: <evidence: refs / winners>
   Reference: brain\refs\<id>\   Structure: S<n>   Format: <id>   Length: <s>
   Hook: <text> + <first shot>   Alternates: <2>
   Swaps: product -> product kit, box -> box, person -> <avatar>, setting -> <background>
   Look: <from "What good looks like" and look\>
   Sound: <3 from sounds.md>   CTA keyword: <WORD>
   Mode: AUTO | GUIDED   Budget: <credits>
   ```
5. **STOP.** Show the batch table (video, concept, reference, hook, structure, estimated credits) and the total.
   Nothing starts before "go".

## 4. Sub-agents: one per video

- **Claude Code:** start one sub-agent (the Agent tool) per brief, at most 4 at a time. Tell each one to:
  - read `brain\brain.md`, the kits and its own brief;
  - make the video with a-to-z-content-creation Part 3, in the mode the brief gives;
  - stay inside the brief's budget;
  - return its file paths, TASTE score, credits spent, and anything that needs the user.
- **claude.ai or the app (no sub-agents):** the main brain prints each brief as a block to paste into a new chat, one
  chat per video.
- **A-to-Z's stops still apply**: the plan and price, then the frames next to the source frames. Each sub-agent
  returns at a stop. The main brain shows the whole batch at that stop and asks the user once. Then it tells each
  sub-agent to go on (with SendMessage, in Claude Code).
- A shot that comes out wrong goes back to the main brain with the price of the fix. No re-roll on a sub-agent's own
  call.
- Sub-agents don't edit `brain.md`. Each one writes `videos\<run-id>\final\notes.md`, and the main brain folds those
  notes into `brain.md`.

## 5. Close the loop

- Publish with create-and-post, which needs one explicit yes per post.
- 24–48 h after posting, add each video's views, likes and comments to `winners.md`, in the user's section.
- Go back to step 3 with the new numbers. Update the "Winning concepts" and "Batches" sections of `brain.md`.

## brain.md template

```
# <Product> brain
Niche: ...   Audience: ...   Price: ...   Status: feeding | testing | scaling | dropped
Product: <description_for_prompts from product_kit.json>
Brand: <name, colours, tone>   Kits: brand\brand_kit.json, product\product_kit.json

## What good looks like (from the reference loop)
- ...

## Winning concepts
| Concept | Evidence (refs / winners) | Tested in | Result |
|---|---|---|---|

## Rules for this product (the user's notes)
- ...

## Batches
| Batch | Date | Videos | Best | Next |
|---|---|---|---|---|

[[refs]] · [[winners]] · [[niche]]
```

---
name: create-and-post
description: Create a short-form video in this session and publish it to Instagram Reels and/or a Facebook Page through Composio (Meta's API), Windsor or Blotato, using the brand assets and captions in the user's Google Drive Content Hub. Use for "make a video and post it", "create a reel and publish it", "post this video to IG / Facebook / Meta", or right after a video has been generated and the user wants it live or scheduled.
---

# Create and post

Idea or finished clip in, live or scheduled post out. Reuse the other skills; don't redo their work.

## Content Hub (Google Drive)

Everything lasting lives here, because session files get wiped:
- Search the user's Drive by title for the folder `Content Hub`, then list what is inside it. If there is none, offer to create it with the items below.
- `1 Brand Assets`: one folder per brand or product with logo, product images, box, avatars, and `brand-brief.md`.
- `2 Videos`: finished clips.
- `Posting Sheet`: one row per video, with captions, status and post links.

Read the product's assets and its sheet row before starting. Use those assets in the video. Save new assets and captions back. Status is Idea, Ready, or Posted. "Ready" in the sheet is not approval to publish.

## 1. Get the inputs

Look in the conversation first, then ask for everything missing in one message: the clip, or the idea / reference + product; Instagram, Facebook or both; now or a time (with time zone). Read `brand-brief.md` if it exists.

## 2. Make the video (skip if a clip exists)

The user's standing rule: most videos must be super high quality and extremely realistic, passing for real phone footage. Read `references/realism-bar.md` before writing any prompt: add its prompt locks to every prompt and run its ship check on every clip.

- Reference clip to recreate: use `ai-video-automation-workflow`.
- Full product launch: use `video-creation`.
- Otherwise: Higgsfield, vertical 9:16, the most realistic current model (check `models_explore`; never a flash, lite or fast variant). Generate at 720p, then upscale the final to 1080p. Show the credit estimate, upscale included, and get a yes before generating.

One take per shot. A clip that fails the ship check goes back to the user with what failed and the price of one re-roll. Show the finished clip, and keep its direct HTTPS file URL: the publishing APIs fetch the video from it. A share page or a local path won't work.

## 3. Write the caption

Use `post-writer` (and `viral-hooks` for the opening line). Instagram: promise in the first 125 characters, 3-5 hashtags at the end. Facebook: no hashtags. Never invent results, reviews or statistics.

## 4. Pick the route

Use the first one that is connected:

1. **Composio** (default, the user's choice): `COMPOSIO_MANAGE_CONNECTIONS` with action `list` must show the account as active.
2. **Windsor** (backup, on a free trial): `get_connectors` lists `instagram` and `facebook_organic` accounts.
3. **Blotato**: `blotato_list_accounts`. Needs a paid plan. The only route here that schedules Instagram.

A listed account can still be signed out: before relying on it, read the profile once (`INSTAGRAM_GET_USER_INFO`, `FACEBOOK_LIST_MANAGED_PAGES`).

Not connected: create a link with `COMPOSIO_MANAGE_CONNECTIONS` action `add` (it expires in 10 minutes). Instagram must be a Business or Creator account; Facebook must be a Page.

## 5. Get one explicit yes

Show the clip, each caption exactly as it will appear, each account by name, and the time. Publish only after a yes to exactly that. If anything changes, ask again.

## 6. Publish

**Windsor:** `execute_action` with the account id from `get_connectors`. Both need a direct, public video URL (a Higgsfield result URL works; a Drive link does not).
- Instagram: connector `instagram`, action `create_video_post`, params `video_url`, `caption`, `share_to_feed: true`, and `is_ai_generated: true` for AI-made video. Add `trial_params` only if the user asks for a trial reel. Publishes immediately.
- Facebook: connector `facebook_organic`, action `create_reel`, params `video_url`, `description`. 9:16, 3-90 seconds, publishes immediately. Longer, or scheduled: `create_video_post` with `scheduled_publish_time` (UTC ISO 8601, 10 minutes to 29 days ahead).

**Blotato:** follow `post-scheduler`. Facebook also needs `pageId`.

**Instagram via Composio**
1. `INSTAGRAM_GET_USER_INFO` for the `ig_user_id`.
2. `INSTAGRAM_POST_IG_USER_MEDIA` with `ig_user_id`, `video_url`, `caption`, `media_type: "REELS"`, `share_to_feed: true`, and `is_ai_generated: true` for AI-made video. Keep the returned container id.
3. `INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH` with `ig_user_id`, `creation_id`, `max_wait_seconds: 300`.
4. `INSTAGRAM_GET_IG_MEDIA` with the published id, for the permalink.

**Facebook via Composio**
1. `FACEBOOK_LIST_MANAGED_PAGES` for the `page_id`. Never print its access tokens. Ask if there are several Pages.
2. `FACEBOOK_CREATE_VIDEO_POST` with `page_id`, `file_url`, `description`. To schedule: `published: false` and `scheduled_publish_time` (Unix UTC, at least 10 minutes ahead).

**Failures:** a container in ERROR needs a new container. If a publish call timed out, check the account's recent posts before retrying, so nothing goes out twice.

## 7. Record and report

Update the video's row in the Posting Sheet: status, date, links.

Per platform: account, live or scheduled time, link or post ID. Report failures separately with the reason. Never say "posted" without an ID.

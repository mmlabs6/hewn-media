# Hewn daily posts: run playbook

Ryan approved this setup on 2026-12-22. Posts go out with no approval step because every word on the card
comes from content Ryan already approved in the Hewn app. Do not write or change any card text.

## Accounts and tools
- App database: Lovable project `6574a5bd-fa89-49da-ae6b-79e7dc36c382` (tool: Lovable `query_database`). Read only. Never write.
- Media hosting: this repo, `mmlabs6/hewn-media`, served at `https://raw.githubusercontent.com/mmlabs6/hewn-media/main/<path>`.
- Facebook Page `1512345151952866` (Windsor Social Media, connector `facebook_organic`, action `create_photo_post`).
- Instagram `17841461103105131` (Windsor Social Media, connector `instagram`, action `create_image_post`).

## Steps for one run (slot = am or pm, date = today in America/Chicago)
1. `git clone https://github.com/mmlabs6/hewn-media.git` (or `git pull` if present), then `cd hewn-media`.
   `pip install pillow --break-system-packages` if Pillow is missing.
2. If `social/log/<date>-<slot>.json` already exists, stop: this slot was already posted.
3. `python3 social/make_post.py plan --slot <slot> --date <date>` gives the post type and a list of SQL queries.
4. Run each SQL query with Lovable `query_database` on the app project. Put all returned rows together in one file:
   `{"rows": [...]}` at `/tmp/content.json`. Copy the rows exactly as returned. (No queries: use `{"rows": []}`.)
5. `python3 social/make_post.py build --slot <slot> --date <date> --content /tmp/content.json --out social/out`.
   If it exits with `"ok": false`, do not post. Report the error (see Failures).
6. Look at the PNG (Read tool) to confirm the text is legible and nothing overlaps. If it is broken, do not post; report it.
7. `git add social/out/<date>-<slot>.png && git commit -m "Daily post <date> <slot>" && git push`.
   Wait 30 seconds, then confirm the raw URL returns HTTP 200 (`curl -sI`). Retry up to 3 times, 30 s apart.
8. Call Windsor `list_actions` for each connector first to confirm the exact parameter names. Post the image with the caption from `social/out/<date>-<slot>.txt`, exactly as written:
   - Facebook: `create_photo_post` with the image URL and the caption as the message.
   - Instagram: `create_image_post` with `image_url`, `caption`, and `alt_text` = the card's main text in one sentence.
   If one platform fails, retry it once; never post the same slot twice to a platform that succeeded.
9. Write `social/log/<date>-<slot>.json` with type, image URL, and the Facebook post id / Instagram media id
   (or the error), then commit and push it.

## Agree or disagree (Saturday evenings)
Statements live in social/agree.json. Ryan approves each one himself; only entries with approved_by set are used.
After posting one, set its posted_on to the date and commit. If none is waiting, skip the post and tell Ryan
that next Saturday needs a statement approved. Never write or approve a statement in a scheduled run.

## Failures
Skip the post (never guess, never write substitute text) when: the day's content is missing or not approved,
a house-rule check fails, the card is broken, or the image will not load. Then send Ryan a short note saying which
slot was skipped and why (the run's final message is sent to him as a notification).

## House rules (enforced in make_post.py; also check by eye)
At most 5 hashtags. Never "chores" (say tasks), never "Xmas", no teen journals, no mention of how long devotions take,
no real people or meme photos, no competitor names.

## Schedule
8:30 AM and 5:15 PM Central, every day. Rotation: `AM` and `PM` lists in make_post.py (two weeks, repeating from 2026-12-21).

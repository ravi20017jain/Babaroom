# LocalTuneUp daily Instagram Reel — runbook (branch reel-pipeline)

Goal: ONE Reel per day, fully automatic, indefinitely: topic → Hindi script → ElevenLabs voice → video (engine.py) → research-based caption/hashtags → post at the best time via vidIQ.
Everything is in this branch. State = state.json. Facts = product_facts.md (ONLY these). Spec format = SPEC_GUIDE.md. Topics = topics.json.
Hard rules: no prices/offers/competitor names/made-up stats; Roman-Hindi on screen, Hindi voice; never regenerate speech unless the text changed; never post twice for the same day; if anything below says STOP, stop and send a push notification + SendUserMessage (Hinglish, 1-2 lines) saying exactly what is missing.

## 0. Setup (each run)
`mcp__claude-code-remote__add_repo` ravi20017jain/babaroom (push), then `git clone --depth 1 --branch reel-pipeline https://github.com/ravi20017jain/babaroom rp` and work inside rp (run `find . -maxdepth 1 -name '*:*'` before cloning, per the tool). Needs: python3 PIL numpy soundfile, ffmpeg, Inter font at /usr/share/fonts/opentype/inter/ (if missing: pip/apt not guaranteed -> STOP and report).

## 1. Preconditions (check FIRST, in this order; any failure = STOP, do not spend ElevenLabs credits)
a) Instagram: `vidiq_social_account_list` platform INSTAGRAM -> an account with canPublish true. Save its platformAccountId in state.json ("ig_account_id"). None -> STOP: "Instagram vidIQ me connect nahi hai".
b) ElevenLabs credits: `account_get_usage`; need character_limit - character_count >= 900. Else STOP: credits khatam (do NOT create accounts).
c) state.json next_day and today's date. If pending_posts is non-empty, SKIP sections 2-5 and go to 6 with the first pending post (these are already-made videos; one post per run).

## 2. Topic (new video)
Take the first id in topic_queue not in used_topics -> topics.json. If the queue is empty or the last 10 topics are all cat=pain: do research instead: `vidiq_instagram_tiktok_outlier_search` (query = Hindi/Hinglish local-business Google Maps / reviews / GMB / local SEO topic, audienceQuery "Culture/Region: India; Global: false; Demographics: small business owners 25-50, restaurants salons clinics gyms", platforms instagram, sort outlier_score) and `vidiq_keyword_research` (country IN) to pick a NEW topic that is not in used_topics, fits product_facts.md (ICP + a real feature), and append it to topics.json with a new id. Never repeat a topic or its angle within 60 days. Rotate ICP (restaurant, salon, clinic, gym, hotel, multi-location, agency, repair, ...).

## 3. Script + spec (you write it; follow SPEC_GUIDE.md and product_facts.md exactly)
Write specs/day<N>.json (N = next_day). Check: every fact in product_facts.md; no forbidden words; CTA last with "whatsapp".

## 4. Voice
See SPEC_GUIDE.md "Voice". One call only. Save specs/day<N>.mp3. ffprobe duration must be 25-55 s, else shorten/lengthen the script text (costs a new generation only if the text changes; allowed ONCE).

## 5. Render + QA
QA steps in SPEC_GUIDE.md (previews -> contact sheet -> LOOK; full render `python3 engine.py specs/dayN.json specs/dayN.mp3 media/Day0N.mp4`; ffprobe; volumedetect). Fix issues and re-render before continuing. Then write caption + hashtags (below), append to state.json pending_posts: {"day":N,"file":"media/Day0N.mp4","topic":title,"icp":...,"caption":"..."} and add the topic id/key to used_topics, next_day += 1. Commit + push to branch reel-pipeline (git -c push.negotiate=true push). Delete media/ files of posts older than 3 days (keep repo small).

## 6. Caption + hashtags (research based)
Caption (Hinglish/Roman, ≤ 900 chars): line 1 = hook (same idea as the video hook), 2-3 short lines of value, CTA "WhatsApp par message kijiye: +91 88896 52586" , then hashtags. 8-12 hashtags: core + ICP list from hashtags.json plus 3-5 from the outlier-search results that actually appear in high-performing posts of that niche (only if relevant). No price/offer words. Add `isAiGenerated` NOT needed (voice is TTS: set isAiGenerated true to be transparent? -> default: false for voice-over, true never required).

## 7. Post
Best time: once a week (or if state.json has no post_time_ist change in 7 days) call `vidiq_instagram_my_account_analytics` with metrics ["online_followers"] timeframe last_30_days to find the busiest 1-hour window (IST = UTC+5:30); store as post_time_ist and, if it differs from the current scheduled-task time by >= 1 hour, update the scheduled task (update_trigger) so this task fires at post_time_ist. If analytics are unavailable, keep 19:00 IST.
Publish (the task fires AT the best time, so publish immediately):
1. Public URL: https://raw.githubusercontent.com/ravi20017jain/Babaroom/reel-pipeline/<file> (push first). `vidiq_video_upload` url=<that URL> title="LocalTuneUp Day N" -> videoUrl (poll vidiq_job_poll if needed).
2. `vidiq_instagram_publish_reel` platformAccountId=state ig id, videoUrl, caption. Follow its continuation protocol (containerId / mcpJobId, wait ~5 s on IN_PROGRESS) until PUBLISHED. On ANY error STOP, do not retry or create a replacement; report. Never publish the same file twice (check state.posted).
3. Move the item from pending_posts to posted with permalink + date. Commit + push state.json.
4. SendUserMessage (Hinglish, 1-2 lines): Day N posted + permalink + topics left in queue + ElevenLabs characters left.

## 8. Weekly (every Monday run): 
`vidiq_instagram_my_account_analytics` last_7_days + post stats for the last posts (vidiq_instagram_my_post_analytics); note best/worst topics (cat/icp) in state.json "learnings" and bias topic choice toward what performed (views/reach/saves). One line in the user message.

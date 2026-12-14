# Flight Support daily Delta aircraft video - runbook

Channel: Flight Support (Zapier YouTubeV4CLIAPI). One video per run. Public on upload.
Repo branch: flight-pipeline (this). state.json = {done:[...], queue:[...]}. Next = first queue item not in done.

## Aircraft page URLs (delta.com, use WebFetch; only use numbers explicitly written on the page)
717 /us/en/aircraft/boeing/717 | 757-300 /boeing/757-300 | A320 /airbus/a320 | A319 /airbus/a319 | A321 /airbus/a321
CRJ900 /bombardier/crj-900 | CRJ700 /bombardier/crj-700 | CRJ550 /bombardier/crj-550 | E175 /embraer/erj-175 | E170 /embraer/erj-170
A220-100 /airbus/a220-100 | A220-300 /airbus/a220-300 | 737-900ER /boeing/737-900er | 767-300ER /boeing/767-300er
A330-200 /airbus/a330-200 | A330-300 /airbus/a330-300 | A330-900neo /airbus/a330-900 | A350-900 /airbus/a350
(all under https://www.delta.com/us/en/aircraft/...). Already done earlier (do not redo): A321neo, 767-400ER, 757-200, 737-800, 717.

## Steps
1. Facts: WebFetch the page. Need total seats, seats+width+pitch per cabin. If the page lacks them, skip this aircraft (note it in state.json "skipped"), take the next one. Cabin names differ per aircraft (widebodies have Delta One / Premium Select; regional jets have First / Comfort / Main). Adapt scenes. Never invent layout (2-2 etc.) if not on the page.
2. Images (shell curl works for news.delta.com): fetch https://news.delta.com/mediakit/<aircraft-slug> or /tags/<slug> (slug like boeing-717, airbus-a220, bombardier-crj-900 - search /tags and the page links), take hrefs /sites/default/files/<yyyy-mm>/<name>.jpg (original, NOT the styles/ webp). Need >=3 distinct Delta-livery aircraft photos wider than 2000 px. Build a contact sheet and LOOK at it (Read) to check they show the right aircraft and Delta livery. Save as img/<key>.jpg. Same image may repeat in non-adjacent scenes.
3. Voiceover text: one line per scene (8 content lines + final "Call the number on screen."), numbers spelled out ("seven seventeen", "nineteen point six inches"), "U S B", lines joined with ` <break time="0.8s" /> `. Style: calm, plain, no hype. Compare with spec_717.json and the 717 script: intro question, seat count + cabins, First seats, First width/pitch, Comfort, Main, on-board amenities (only if page lists), Basic Economy = no upgrade / Main can upgrade with cash or SkyMiles, call line.
4. ElevenLabs: first mcp__ElevenLabs__account_get_usage. If remaining credits (character_limit - character_count) < text length + 50: STOP and tell the user ElevenLabs credits are used up (do NOT create accounts). Else creative_generate_speech with voice_id iLODXmmvhNvcXUUOnMgO (Archel), model_id eleven_multilingual_v2, generations_count 1 (never call twice). Wait ~10 s, then creative_get_generations -> preview_url, curl to vo.mp3 (domain elevenlabsusercontent.com is allowed).
5. Spec: copy spec_717.json to spec_<name>.json, edit name/scenes/thumb/phone_img (scene = [img_key, CHIP, HEADLINE, sub, null, "L"/"R"], panning alternates). Number 897-297-0699, brand DialAirfares (already in the spec; last PHONE scene is added automatically).
6. Build: `python3 flightvid.py cuts spec.json vo.mp3` (must print 8 cuts; min scene >= 2.5 s, otherwise regenerate nothing - tell user) then `python3 flightvid.py build spec.json vo.mp3`. Output <name>.mp4 + <name minus _Review>_Thumbnail.jpg. LOOK at 3 stills (ffmpeg -ss) and the thumbnail before upload: text must fit and be readable.
7. Host: copy mp4+jpg into media/, commit+push to flight-pipeline, then raw URLs https://raw.githubusercontent.com/ravi20017jain/Babaroom/flight-pipeline/media/<file>.
8. Upload: Zapier youtube_upload_video (selected_api YouTubeV4CLIAPI, action upload_video): title, video, thumbnail, description, tags, category_id "19", privacy_status "private", made_for_kids "false", notify_subscribers "false", default_language/default_audio_language "en". Then youtube_make_api_mutating_request PUT https://www.googleapis.com/youtube/v3/videos querystring part=status body {"id":ID,"status":{"privacyStatus":"public","selfDeclaredMadeForKids":false,"embeddable":true,"license":"youtube","publicStatsViewable":true}}. Upload ONCE only; never retry an upload that may have succeeded.
   Title: "Delta <Aircraft> Review: First Class vs Comfort vs Main Cabin (Seats, Legroom & Upgrades)" (<=100 chars; adapt cabin names).
   Description: copy the format of the 717 video (see description_717.txt) - intro line, "In this video:" check-list with the exact numbers, "Need help booking the right seat or fare? Call 897-297-0699.", the DialAirfares disclosure, "Images: Delta Air Lines News Hub (news.delta.com).", hashtags. Tags: ~10 aircraft-specific (delta <type>, delta <type> first class, review, seat map, comfort plus, main cabin, delta basic economy upgrade...).
9. Finish: git rm the media files of previous videos (keep repo small), add the aircraft to state.json "done", commit+push. SendUserMessage (Hinglish, 1-2 lines): aircraft, YouTube URL, how many left in queue, ElevenLabs credits left.

## Rules
Only facts from Delta's own pages. Channel = Flight Support ONLY (never the Mark Smith channel, no pest/wildlife content). No claims of being Delta. Do not bypass network blocks; if a host is blocked, stop and report which host.

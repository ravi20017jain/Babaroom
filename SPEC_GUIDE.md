# Writing a reel spec (what you, Claude, produce each day)

Output files per day: specs/dayN.json (+ voice text) → voice mp3 → `python3 engine.py specs/dayN.json specs/dayN.mp3 out/DayN.mp4`.
See specs/day4.json (approved example). Target length 32–48 s of voice, 8–10 sentences, ~420–560 Devanagari characters.

## Script structure (Hinglish, "aap", warm)
1. Hook question/pain (sentence 0, becomes the 2-second red hook text too) 2. why it hurts / insight (2–4 sentences)
3. "Yahin Local Tuneup aapki madad karta hai." (its own sentence) 4. 1–2 sentences of benefit using ONLY product_facts.md
5. CTA sentence: "..., aaj hi Local Tuneup se WhatsApp par contact kijiye." (always last; the word "whatsapp" must be in it)
Every sentence = one object {"hi": Devanagari for the voice (English brand words like Local Tuneup, Google, WhatsApp in Latin letters), "rom": Roman-Hindi caption}.
"rom" words must match what is spoken, same order. Punctuation commas in "rom" create phrase breaks.

## Voice
ElevenLabs creative_generate_speech: voice_id sTuFDs5r9KT8f6JSiJbq (Monika Sogam Persuasive Outbound Sales, Hindi female), model eleven_v4 (the user's own setting; NOT multilingual_v2 which was too fast), generations_count 1 (never twice). Prompt = the "hi" sentences joined by a BLANK LINE (\n\n), no break tags. Engine finds sentence boundaries from the pauses; verify with align.align that the 8 windows look right. Then creative_get_generations(flow_id, [generation_id]) → preview_url → curl -sL -o specs/dayN.mp3 "<preview_url>".

## Spec JSON
{"day":N,"hook":"2-line red hook\nsecond line","sents":[...],"end_at":"s7:aaj","whatsapp_at":"s7:whatsapp","scenes":[ ... ]}
- Anchors: "s3" = start of sentence 3; "s3:word" = time of that spoken word (lowercase letters/digits only, as in "rom"); "s3:word#1" = 2nd occurrence. Engine raises KeyError if the word is not in that sentence.
- end_at = anchor where the end card (logo + WhatsApp button) begins: the word "aaj" of the CTA sentence. whatsapp_at = "sK:whatsapp".
- scenes: 3 scenes (first:0, then the sentence index where the problem explanation starts, then the sentence with "Yahin Local Tuneup"). Each scene: {"first":sentenceIndex,"head":"2-line\nRoman Hindi headline","beats":[...],"pills":[...]}.
- beats: {"vis":"ill:<template>" or "img:<name>","args":{...},"at":"sK[:word]"}; first beat of a scene has no "at". 2–4 beats per scene. Change the visual roughly every 3–6 s, at the word it is about.
- pills (labels ≤ 22 chars, Roman Hindi): {"label","state":"good|bad|pending","at":"sK:word"}; max 6 per scene (≤4 is best; 5–6 use smaller 3-column layout).
## Visual rules (user's standing rules)
- Opening scene = illustration only (never Google/Maps screenshots for a "your shop is good" opening). Screenshots only after the tension visual.
- When "Local Tuneup" is first spoken: first beat of that scene is img:site_home, then result images: bb/header, bb/info, bb/photos, bb/about, bb/post (Babaroom complete profile), reviewsE (replies dashboard), gm_reviews (rating summary), geogrid (rank map), content39, posts.
- Not only screenshots: mix illustrations and screenshots.
- Never show personal data: only use the provided assets (already cropped).
## Illustration templates (ill:<name>, args)
search{query,cap} | mapq{label} | profile{mode:bad|good,name,fields[],cap} | chat{title,msgs[[who(them|us),text]]} | stat{value,suffix,label,sub,col} | checklist{title,items[],good} | compare{lt,li[],rt,ri[]} | bars{title,labels[],values[]} | calendar{title,posted[]} | person{mood:sad|happy,bubbles[],cap} | stars{rating,text,reply} (reply "" = "Koi reply nahi") | phone{items[[head,text]]}
Keep all text short (≤ 28 chars per line) and Roman Hindi.
## Image presets (img:<name>)
gym, gym_list, rest, rest_list, bb/header, bb/info, bb/photos, bb/about, bb/post, reviewsE, gm_reviews, site_home, geogrid, content39, posts, contentE, google/restaurants_search_aura_mall, google/salon_search_bhopal, google/skin_clinic_search_bhopal, google/gym_search_bhopal, google/hotels_search_bhopal, google/multi_location_chain_map_naveens, google/profile_overview_naveens, google/review_with_photos, google/hotel_lemon_tree_profile. Match the topic's ICP (salon topic → salon_search frame).
## QA before publishing (mandatory)
1) `python3 engine.py spec mp3 out/x.mp4 preview 1 5 12 20 28 33` (must not raise). 2) Build contact sheet of those PNGs (out/pv_*.png), LOOK at it: text fits, pills not overlapping subtitles, right images. 3) After full render: ffprobe duration 25–55 s, volumedetect max ≤ -0.1 dB. 4) Fix and re-render (renders are free; voice is NOT — never regenerate speech unless the text changed).

## VISUAL POLICY (user decision, Dec 15): NO external/AI images, no paid image tools. Everything is drawn in code.
- Never repeat the same template set two days in a row. Pick by ICP: ill:storefront{icp,mode:empty|busy,name,cap}, ill:street{icp,left,right} (empty vs busy competitor), ill:phone_rank{query,you,start,end} (rank climbs), ill:map_grow{label,pins}, ill:owner{icp,mood:worried|happy|angry,say}, ill:trend{title,labels,up}. icp in restaurant|cafe|salon|clinic|gym|hotel|shop|repair|jeweller.
- Opening scene should use a NEW-looking illustration (storefront/street/owner), then problem scene (phone_rank/search/stars), then the LocalTuneUp scene (site_home + product screenshots). Mix at least 3 different templates per video.
- 'gen:<name>' (assets/gen/*.png) still works for already-made images (Day 5 only); do not generate new ones.

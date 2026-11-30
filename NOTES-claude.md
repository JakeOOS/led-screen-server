# NOTES-claude.md — VOXEL

Running log for Claude Code sessions. Newest entry at the bottom.

## 2026-08-19 — Inventory + secret scan (pre-GitHub audit)

- Git repo, 76 commits, remote **public**: github.com/JakeOOS/led-screen-server. Dirty tree: 13 modified + 6 untracked (WeatherAnimations/, Play listing, etc). No README/CLAUDE.md.
- gitleaks git history: only hits are the **Supabase anon JWT** in `control.html` (4 commits since 2026-06-20, still in HEAD + app/www/index.html). Anon keys are public-by-design *if* Supabase RLS is enforced — verify RLS; otherwise rotate in Supabase dashboard.
- Previously-leaked WiFi password + DEVICE_SECRET: confirmed purged from all history on origin/main (placeholders only). Rotation steps in CREDENTIAL-ROTATION.md still need doing by Jack if not done.
- `backups/device_main_as_flashed_2026-07-08.py:31` still holds the WiFi password — gitignored, untracked → safe locally, but rotate per the doc.
- `app/android/voxel-upload.jks` is ignored via app/.gitignore (*.jks). `server.py` reads all keys from env. Good.
- Readiness: **Already on GitHub (public)**. Decide: keep public, or flip to private for remote sessions. Commit/park the dirty work first.

**Left off:** awaiting Jack's go-ahead on remediation / push. Nothing pushed, no history rewritten.

## 2026-09-11 — Hardware check (Cowork)

- Jack asked what hardware VOXEL uses (context: comparing to a Reddit post about a Claude-designed RP2350 + e-ink PCB).
- From `device_app.py`: **Pimoroni Interstate 75 W** (Wi-Fi HUB75 driver board, MicroPython, `interstate75` + `network` modules) driving a **64×32 RGB LED matrix (HUB75)**, panel type **FM6126A** (falls back to default driver if unsupported).
- Code doesn't pin down which chip variant of the I75 W (RP2040 Pico W vs newer RP2350). No buttons/sensors used in firmware.
- No changes made to code.

## 2026-10-04 — Standalone rewrite (branch `standalone`, nothing committed or pushed)

- Jack's call: not releasing to anyone else, so drop the server, accounts, pairing and the Android app. Keep trains, weather, the laptop-made animation and Claude news. Live design preview and the phone message screen are dropped.
- `device_app.py` (fw 33) now fetches trains (RDM) and weather (OWM) itself, streaming the JSON one array element at a time to stay inside RAM. Clock is NTP + on-device UK DST. Schedule, boards, brightness and `anim_url` come from `config.json` in the repo (cached on flash).
- News: a scheduled Claude cloud routine ("VOXEL screen news", trig_01F9CcJh7HGfW9L3jwV4guAu, hourly 05-22 UTC, no connectors attached) runs `tools/news.py brief`, judges against a high bar (most hours NONE), then `tools/news.py publish`, which force-pushes `news.json` to the `data` branch. Stories expire after `news_hours` (config.json). No Anthropic API key or GitHub Action involved. Manage at https://claude.ai/code/routines
- OTA: `ota_bootloader.py` reads `"firmware"` from `config.json` and pulls `device_app.py` from raw GitHub. To ship: bump `FW_VERSION` in device_app.py and `"firmware"` in config.json together. Bad versions are rolled back and remembered in `bad_version.txt`. Bootloader now imports `app` rather than exec-ing its source (saves ~50KB RAM).
- `device_config.py` on the device now needs: WIFI_SSID, WIFI_PASSWORD, OWM_API_KEY, RDM_API_KEY.
- Flashed to the screen over USB the same day (old files backed up in `backups/device_2026-10-04/`). Board is an **Interstate 75 W RP2350**, MicroPython 1.25 preview, ~440KB free RAM, so memory is not a concern. Boot, wifi, NTP, HTTPS and the animation download all work on hardware. Trains/weather return 401 until the API keys are added to `device_config.py`; the streaming parser is still unproven against real API data.
- Device flash is 2MB and `/lib/pygame` (1.6MB, an accidental desktop install) fills most of it: ~53KB free. OTA needs ~55KB spare per update, so pygame should be removed from the device (awaiting Jack's OK).
- `config.json` schedule was seeded from the old DEFAULT_SCHEDULE, not from the live Supabase schedule.
- Old server files (`server.py`, `control.html`, `app/`, privacy pages, `tools/preview_watcher.py`) are untouched; remove once the screen is confirmed working, then retire Render + Supabase.

- API keys added to `device_config.py` (local, gitignored) and the device; trains and weather confirmed on real data. `/lib/pygame` removed from the device (1.7MB flash free). Standalone work merged to main and pushed. Uncommitted server/app work parked on local branch `archive/server-app-wip`; full zip + git bundle in `backups/`.

**Left off:** Jack to sanity-check the schedule in `config.json`. Then: delete old server/app files from main, retire Render + Supabase.

## 2026-10-31 — Halloween party mode
- New clips in tools/build_event_anims.py: `halloween_peek` (orange/black stripes, ghosts + zombies peek out from behind the bars), `halloween_spooky` (moonlit graveyard, fog, lightning, zombies shambling across), `halloween_party` (dancing skeletons; not in use).
- Also `halloween_spiders` and `halloween_eye`. Playlist = peek, spooky (graveyard + face in sky on lightning), spiders, eye. anim_url also set to halloween_peek.bin as fallback for fw 35.
- Eye clip dropped from the playlist (Jack: didn't work); replaced by `halloween_blood` (dripping HALLOWEEN in blood).
- Final party playlist: halloween_peek, halloween_spooky, halloween (original pumpkin/ghost clip), 15 min each.
- Firmware 36: config.json `anim_playlist` [{url, minutes}] cycles clips on the wall clock (device re-downloads anim.bin when the clip changes). Falls back to `anim_url` when absent.
- Firmware 37: prefetches the next playlist clip into anim_next.bin a few KB per frame while the current one plays, then swaps instantly (falls back to the old GETTING ANIM download if flash has no room for both).
- Firmware 38: in playlist mode, a fallback download blanks the screen instead of showing GETTING ANIM.
- config.json schedule temporarily set to ANIM-only for the party (1 min per clip as a test; Jack wants 15 min). To restore normal screens, revert the schedule from the commit before this one (TRAINS/WEATHER/NEWS/CLOCK bands, 19:00 brightness 0.2).
- Earlier: news stuck 3 days because the "VOXEL screen news" scheduled task was auto-disabled 29 Oct (GitHub access lost); Jack re-enabled it.
- 2026-11-01: party over — config.json schedule/anim_url restored to the pre-Halloween version (TRAINS/WEATHER/NEWS/CLOCK, no anim_playlist). Firmware stays 38 (playlist support is dormant without anim_playlist). Halloween clips remain in anims/ for next year.

## 2026-11-30 — Christmas countdown (drafts, awaiting Jack's sign-off)
- Jack wants Christmas animations over December "like an advent calendar". His choices: a few clips on rotation with a daily countdown (not 25 different clips); added to the normal rotation (trains/weather/news/clock carry on); Claude builds them, Jack has creative sign-off.
- Drafts: `tools/build_xmas_anims.py` → xmas_fire (4 s), xmas_sleigh (8 s), xmas_snowman (6 s), xmas_baubles (6 s). Each keeps rows 25–31 black for a caption the firmware will draw live: "N SLEEPS TO GO" (number red, rest gold), "1 SLEEP TO GO", "MERRY CHRISTMAS" on the 25th. Preview GIFs bake in a sample caption ("24 SLEEPS TO GO").
- Nothing built into anims/, no firmware or config.json change yet. Previews sent to Jack in chat (copies in ~/Downloads/voxel_xmas_previews). Next after sign-off: build .bin clips, firmware 39 (caption over ANIM when config has an xmas flag; days = 25 Dec minus today), add ANIM to the schedule bands with anim_playlist, push.
- 2026-11-30 10:30: Jack on the scene drafts: "more of a big bold colour and big number in the middle". Round two in the same script (`BOLD` set, now the default build): xmas_red (snow), xmas_green (crawling candy-cane frame), xmas_gold (twinkling stars), xmas_blue (diagonal bands + snow). Flat colour backgrounds; the firmware will draw the number with the script's `DIGITS` font (6×9 cells at 2× = 12×18, 2 px drop shadow, y=3), "SLEEPS TO GO" in FONT_3X5 at y=24, and "MERRY / XMAS" in FONT_BOLD_5X5 at 2× on the 25th. Per-clip colours are in `BOLD`. Scene clips (fire, sleigh, snowman, baubles) kept in the script, not in use. Awaiting sign-off; still nothing in anims/, firmware or config.
- 2026-11-30 (later): Jack signed off the four bold clips: "each day is assigned one and it keeps to that colour". Built as **fw 39** (not pushed yet — waiting for Jack's go-ahead, repo is public):
  - `anims/xmas_red.bin`, `xmas_green.bin`, `xmas_gold.bin`, `xmas_blue.bin` (+ previews) built from `tools/build_xmas_anims.py`.
  - `config.json` has a new `"xmas"` block: `start_days` (24 = starts 1 Dec) and `clips` [{url, num, shadow, label}]. `"firmware": "39"`.
  - `device_app.py`: `xmas_update(tm)` sets `XMAS["days"]`/`XMAS["clip"]` from the UK date (clip = clips[days % 4], so one colour all day: 1 Dec red, 2 Dec blue, 3 Dec gold, 4 Dec green, …, 25 Dec red). While active, ANIM is appended to every schedule band (no schedule edit needed; the rest of the rotation carries on), `playlist_url` returns the day's clip, the hourly re-download is skipped, and `draw_xmas_overlay()` draws the number (`XMAS_DIGITS`, 2×, shadow) + "SLEEPS TO GO", or "MERRY / XMAS" on the 25th. From the 26th it switches itself off and ANIM leaves the rotation. Delete the `"xmas"` block to turn it off early.
  - Checked by rendering 1–5, 16, 24, 25 Dec through the real renderer with sim/fakehw.
  - NOTE: the Mac folder's git is behind GitHub (local HEAD fw 35 + uncommitted work; GitHub main is fw 38). GitHub is the source of truth; fw 39 was made from a fresh clone of main and the changed files copied back to the Mac folder. Mac-side git also errors on `._pack` AppleDouble files in .git.
  - To go live: commit + push device_app.py, config.json, anims/xmas_*.bin, tools/build_xmas_anims.py, NOTES-claude.md to main. The screen picks up fw 39 by OTA.
- 2026-11-30 11:30: Jack sent his December diary and asked for a graphic per event, shown in rotation alongside the countdown, always showing the soonest upcoming one. Added to **fw 39** (still not pushed; clips are drafts awaiting his sign-off):
  - `tools/build_calendar_anims.py` → `anims/cal_*.bin` (20 frames, ~40 KB each): drinks (3 Dec, Telegraph Christmas drinks), walk (4th, Christmas lights walk with his fiancé), tate (5th), hockey (6th, "Twins Birthday" = ice hockey with friends), mary (9th, Oh, Mary!), penguins (10th), va (15th, V&A tour — "???" in his calendar, so tentative), rent (18th), surprise (19th, Jack's Surprise), nye (30 Dec–1 Jan, Airbnb with friends). Flat bold colour, icon left, title right, rows 24–31 left as a darker strip. Titles use a local N glyph because the screen's bold N reads as K.
  - `config.json` `"events"`: [{date, end (optional), url}].
  - `device_app.py`: `event_update(tm)` picks the soonest event not yet over; an `EVENT` screen is appended to every schedule band while there is one; clip downloads to `event.bin` (WANIM slot "E", url remembered in `event_meta.txt`); `draw_event` writes TODAY / TOMORROW / IN N DAYS on the strip. After 1 Jan the screen drops out by itself.
  - Checked through the real renderer for dates from 30 Nov to 2 Jan. Not checked: free flash on the device with anim.bin + event.bin both present (if it's full the EVENT screen is simply skipped).
- 2026-11-30 11:20: Jack on the diary drafts: "more atmospheric, less clipart", and he doesn't like the type on the bar at the bottom — "fine to remove the text of when they happen". Round two: `tools/build_calendar_anims.py` rewritten as full-frame lit scenes (bar with bokeh, street under light strings, Tate chimney at dusk, rink under floodlights, theatre, penguins under aurora, V&A gallery light shafts, Rent candle + skyline, glowing present, fireworks over rooftops), 30 frames / 64 colours / ~60 KB each, title baked along the bottom (y=25). No countdown line: `draw_event` now only plays the clip. Titles: XMAS DRINKS, XMAS LIGHTS, TATE, ICE HOCKEY, OH, MARY!, PENGUINS, V&A TOUR, RENT, JACK'S SURPRISE, NYE. Still awaiting sign-off; still not pushed.
- 2026-11-30 11:25: Jack signed off round two ("Yea I like it") and asked for it to go live with the dates. **Pushed to GitHub main (f267c84..199eb50): fw 39 is live**, the screen updates itself by OTA. Dates in config.json `events`: 3 Dec drinks, 4 walk, 5 tate, 6 hockey, 9 mary, 10 penguins, 15 va, 18 rent, 19 surprise, 30 Dec–1 Jan nye. Countdown starts 1 Dec. Not yet confirmed on the physical screen. To change a date or add an event: edit `events` in config.json and push (no firmware bump needed).

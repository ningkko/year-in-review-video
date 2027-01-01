---
name: year-in-review-video
description: Research a person's whole year (personal website, news, citations, who uses their work, past conversations, calendar, files), sort it into categories with sources, and turn it into a 40-60 second year-in-review video with their own clip and photo, minimalist animated pages and original music cut to the beat, plus a paste-ready post to go with it. Use whenever someone asks for a year recap, annual wrap-up, "my 2026" video, yearly highlights reel, personal Wrapped, wants a "my 2026 wrapped" post, or wants to share their achievements of the year, even if they only say "make my year-end post".
---

# Year-in-review video

The person gets a short film of their own year that a stranger can follow with the sound off, and that they would still want to watch in five years. The work is three quarters research and choosing, one quarter drawing. Do the whole search first, organise it second, and only then make pages: starting from whatever is easy to remember gives a film that misses the best things.

This is for the person asking, about themself. If they want one about someone else, make it only from what that person gave or from a public figure's public record, and do not build a file on a private individual.

## 1. Collect everything first

Read `references/research.md` and work through it. In short, by default and without being asked:

1. **Their own pages**: personal website (every page, including news, publications, talks, press), CV, lab or company pages, LinkedIn or other profiles they name.
2. **Impact research** (a deep search, not one query): news coverage, citations, who uses or tests with their work, policy and government documents, invited talks, awards.
3. **The year's conversations**: past chats with you, month by month from January to December, plus memory.
4. **Connected apps, if any**: calendar, mail, files, meeting notes, code.

Write each finding to `facts.csv` as you go: `month, category, what happened, number, who (I / we / my organisation), source, public?`. A fact with no source does not go in the film.

Tell them in one line what you are searching. If you do not know their website or exact name, ask for that one thing; everything else you look up.

## 2. Classify

Sort `facts.csv` before designing anything. Categories that usually work: made, published, cited or used by, covered by, taught or spoke, founded or led, people, passed or won, places, next year. Then:

- **Count inside each category and split the count into topics** ("11 publications: 5 on reefs, 4 on warming water, ..."). Topics are what a stranger understands; single titles are not. Name a single work only when it is the famous one.
- **Only this year.** Start with January. All-time totals (citations, users, followers) get one page near the end, not a preamble: it delays the story and nobody waits.
- **Put one thing in every month.** When a month looks empty, search that month again (calendar, sent mail, chats, commit history) before accepting it.
- **Pick the two or three big moments.** They get more seconds, a `big_moment` flag and more weight in the music.
- Rank by "would a stranger be impressed, and understand why within two seconds?" Drop what fails, however much work it was.

## 3. Show the list, then the pages

Send the person the sorted list with the picks marked and what you left out, in the chat, and go on to draft pages without waiting unless something could embarrass them. Then write `story.json` (format in `references/story-format.md`, working example with invented facts in `assets/example/story.json`) and send the sheet from:

```bash
python scripts/yearfilm.py stills story.json
```

Changing a word on a still costs seconds; changing it after a render costs minutes, and people see what they want only once they see pages.

**Make it look like this person.** Two people who use this skill should not end up with the same film, so choose both of these on purpose:

- *Look.* Run `python scripts/yearfilm.py looks story.json` and send the sheet with your pick and one reason (their field, their website's colours, the colours in their clip, the mood of the year). Then adjust it: put their own brand or clip colours in `palette`, and change one or two of lettering, layout, movement, month marker or ending. When you send the sheet, tell them in one line that they can ask for any other color template: another look, their own colours, colours from a website or photo, or a mix of two looks.
- *Story.* By month is one option. Others are a countdown of their best numbers, chapters (made, met, moved), one big thing told in full with the rest on one page, or questions and answers. Choose the one their facts are best at; see "Ways to tell it" in `references/story-format.md`.

Ask once for **a short clip of them moving** (a jump, a turn, a walk; 2-4 s) for the opening and **one photo** for the ending. Both make the film theirs. Without them use `"type": "title"` and an ending with no photo.

## 4. Render

```bash
pip install --break-system-packages pillow numpy scipy opencv-python-headless rembg onnxruntime   # once; rembg only for a clip or photo opening
python scripts/yearfilm.py render story.json -o name-2026.mp4
```

It lints, writes the music, draws, joins, and verifies (length, loudness, every page landing on a hit, first frame not empty). It also writes `-silent.mp4` and `-cover.png`. Look at the sheet and the finished frames yourself before sending. Cutting the person out of a clip takes about 2 s per frame the first time (3-4 minutes for 3 s), is cached, and resumes if interrupted; run it in the background.

Send the film, the cover, the silent copy and the post. In the message: length, what changed, anything they must decide. Nothing else.

## What makes it good

These rules come from many rounds of feedback on real drafts.

**Words**
- Say the thing, then stop. No hedges ("helped", "not affiliated", "just"), no disclaimers on the page, no thank-you essays. If work was shared and "I built" would be unfair, drop the verb: "9 maps, across three countries" is true and strong.
- "We" or "our nonprofit" when it was the group. Getting this wrong costs the person friends.
- Spell out abbreviations. A number needs its noun: "60 countries" alone means nothing.
- Big-name logos lose force when repeated. Put them together on one page.

**Pace**
- Move from the first frame: no frozen title, no introduction.
- Every page glides up the same way. Mixing hard cuts with slides feels broken; only a run of names may cut.
- Mix fast and slow. Runs of names at 0.5 s each, ordinary months 1.25-1.5 s, big moments 2.5 s, full lists 3-4.5 s. Even timing is what feels boring.
- The first page after the opening has the background colour `main`, so the year grows until its colour is that page. Only the numerals grow: a person suddenly getting bigger is unpleasant to watch. Never fade through white.
- No pulsing of the whole picture, no decoration. A picture on a page must count or show the thing it is about.

**Their own footage**
- Crop only. Do not colour-grade, retouch, slow down or speed up. If the opening drags, shorten what comes after the movement, not the movement.
- Open on the frame where the movement has just begun: legs apart, arms up. This is also the thumbnail, and feeds usually autoplay without sound, so it has to work as a still.
- End on a clear photo with name, one line and two links. Crop other people out, or ask whether they agreed.

**Music**
- Each look has its own default mood; change it if the person names a taste. `techno`: tech house at 125 beats a minute, dry kick, rolling bass, an acid line that slowly opens. `house` is warmer with long chords, `calm` is felt piano, `noir` and `club` are heavier. Whatever the mood, the groove runs steadily and the pages fall on it; drops, risers and a hit on every cut make a personal film feel like an advert.
- All are written by the script, not taken from anyone.
- If they ask for a famous song, say you cannot put it in or imitate it, and that the silent copy lets them add it in an app that has the licence. A file they have rights to goes in `music.file`.

**Leave out** unless they ask: private life, health, money, rejections, other people's names, unpublished results, contact details.

## 5. Write the post

Always deliver a post with the film, without being asked: paste-ready, in a code block so nothing is lost when it is copied, in the person's own casual voice. Read `references/post.md` for the shape and the rules. Same facts and same numbers as the film.

## When they reply

Feedback is usually short ("too fast", "ugly", "a bit weird"). Look at the frames, name what is wrong, fix it, send. Change only what they pointed at and keep everything they already accepted. Keep the last accepted `story.json` so "the previous one" is one step away. If two readings are possible and both are cheap, make stills of both, numbered, with your pick.

<p align="center"><img src="media/hero.gif" alt="The same invented year in six looks, playing side by side" width="100%"></p>

<h1 align="center">Year-in-review video</h1>

<p align="center">A skill for Claude. It researches your year, then makes a video and a post about it.</p>

<p align="center">
<a href="https://github.com/ningkko/year-in-review-video/raw/main/year-in-review-video.skill"><b>Download the skill</b></a> &nbsp;·&nbsp;
<a href="#six-looks">Watch the examples</a> &nbsp;·&nbsp;
<a href="DESIGN-BOOK.md">Design book</a> &nbsp;·&nbsp;
<a href="#the-harness">Harness</a> &nbsp;·&nbsp;
<a href="#only-want-the-post">Prompt for the post</a>
</p>

<p align="center"><sub>The person, the places she worked with and all numbers in the examples are invented.</sub></p>

## Use it

1. [Download the skill](https://github.com/ningkko/year-in-review-video/raw/main/year-in-review-video.skill) and add it where you manage skills in Claude.
2. Start a new chat and say:

   ```
   Make my 2026 year-in-review video. My website is ...
   ```
3. If you have them, attach a 2-4 second clip of yourself moving and one photo. It works without them.

Claude reads your website, searches for press, citations and people who use your work, goes through your past chats month by month, and looks in the apps you have connected. It shows you the facts and the pages before it renders anything. All of it runs in your own account.

## What you get

| You get | |
|---|---|
| **The video** | 40-60 seconds, 1080x1350, music written for it and timed to the pages |
| **The silent copy** | for adding a song you have the rights to |
| **The cover** | the first frame, which is also what people see before it plays |
| **The post** | ready to paste |

## Six looks

The same year in each look, with sound. Click one to watch.

<table><tr>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/ningkko/year-in-review-video@main/media/films/studio.mp4"><img src="media/films/studio.jpg" width="130" alt="studio"><br><b>studio</b></a></td>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/ningkko/year-in-review-video@main/media/films/poster.mp4"><img src="media/films/poster.jpg" width="130" alt="poster"><br><b>poster</b></a></td>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/ningkko/year-in-review-video@main/media/films/letters.mp4"><img src="media/films/letters.jpg" width="130" alt="letters"><br><b>letters</b></a></td>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/ningkko/year-in-review-video@main/media/films/night.mp4"><img src="media/films/night.jpg" width="130" alt="night"><br><b>night</b></a></td>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/ningkko/year-in-review-video@main/media/films/candy.mp4"><img src="media/films/candy.jpg" width="130" alt="candy"><br><b>candy</b></a></td>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/ningkko/year-in-review-video@main/media/films/field.mp4"><img src="media/films/field.jpg" width="130" alt="field"><br><b>field</b></a></td>
</tr></table>

![Six looks, one per row: opening, three pages, the publications page and the ending](media/looks.png)

Claude suggests one that suits you. You can also ask for any color template you like, before or after you see the pages:

```
Use the candy look.
Use studio, but in dark green and cream.
Take the colors from my website: [link]
Make a new color template from this photo.
```

Each look has its own lettering, layout, page turns, ending and music, and you can mix them. The reasons behind them are in the [design book](DESIGN-BOOK.md).

## Only want the post?

No install needed. Paste this into a new chat:

```
Write my "my 2026 wrapped" post.

First research my year. My website is [link]. Read every page of it, search for press, citations and who uses my work, and go through our past chats month by month from January to December. Keep a source for each fact. Leave out private life, health, money, rejections, and anything not public yet.

Then show me the list, and write the post:
- "my 2026 wrapped", then 6-8 short lines starting with ">"
- "so far:", 3-4 lines of all-time results
- "what's coming up in 2027:", 3-5 lines, only plans I have announced
- one line of thanks and one link

One line for all papers, one for all events, one for all talks. A stranger should understand every line. Lower case, plain words, no hashtags. Put it in a code block so I can copy it.
```

## The harness

Claude does the research and the choosing. A harness of plain Python does the drawing, the music and the checking, so the result does not depend on Claude getting every detail right.

```
facts.csv  →  story.json  →  looks  →  stills  →  lint  →  render  →  verify
```

**Lint stops the render** when a fact has no source, a breakdown does not add up to its total, a page is off the beat, a file is missing, or an email or phone number would appear on screen.

**Lint warns** about text too long to read in the time it has, empty months, unexplained abbreviations, hedging words, two neighboring pages in the same color, and films that run too long or too short.

**Verify opens the finished film** and checks its length, peak and loudness, that every page changes on the beat, and that the first frame works as a thumbnail.

`lint`, `looks`, `stills` and `render` need no AI. You can write `story.json` by hand, or have another agent write it.

## Run it yourself

You need Python and ffmpeg.

```bash
pip install pillow numpy scipy opencv-python-headless
cd year-in-review-video
python scripts/yearfilm.py looks  assets/example/story.json -o looks.png     # every look, side by side
python scripts/yearfilm.py stills assets/example/story.json -o stills.png    # every page on one sheet
python scripts/yearfilm.py render assets/example/story.json -o year.mp4
```

For a clip or photo with the year behind the person, also install `rembg` and `onnxruntime`.

Everything on screen comes from one file, `story.json`. All fields are in [story-format.md](year-in-review-video/references/story-format.md).

```
year-in-review-video/
├── SKILL.md          what Claude follows, step by step
├── references/       how to research a year, the story format, the post
├── scripts/          drawing, openings, music, checks
└── assets/           fonts and the example
DESIGN-BOOK.md        why it looks and moves the way it does
tools/plates.py       redraws every picture on this page
```

## Fonts

Inter, Sofia Sans, Barlow Condensed, Fraunces, IBM Plex Mono, Nunito and Space Grotesk, all under the SIL Open Font License. The license files are in `assets/fonts`.

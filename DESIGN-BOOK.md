# Design book

How a year becomes 45 seconds, and why it looks the way it does. Every picture here is drawn by the skill's own code. The person in them is invented.

[The idea](#the-idea) · [Opening](#opening) · [Pages](#pages) · [Pictures](#pictures) · [Color and lettering](#color-and-lettering) · [Layout](#layout) · [Movement](#movement) · [Rhythm](#rhythm) · [Sound](#sound) · [Words](#words) · [Ending](#ending) · [Your own look](#make-your-own-look)

## The idea

One fact on a page. One number or one word you can read from across the room. Then the next.

It has to work for a stranger with the sound off, because most people first meet a video that way. And it has to still mean something to you in five years.

## Opening

![The year grows until its color is the next page](media/book/opening.png)

The first frame is the thumbnail, so it has something to say before the video plays. With your own clip, the year stands behind you and you start moving at once.

Then the year grows until its color fills the screen, and the screen is already the next page. Only the year moves. You keep your size, because a person who suddenly gets bigger is unpleasant to watch.

Your clip is cropped and nothing else. No color grading, no retouching, no change of speed.

## Pages

![Six kinds of page](media/book/cards.png)

| Page | For |
|---|---|
| `number` | one fact |
| `flash` | a run of names, one per beat |
| `breakdown` | a total and what it is made of |
| `groups` | people and places behind the work |
| `months` | the whole year on one page |
| `list` | what comes next |
| `statement` | one sentence |

## Pictures

![Every picture in the kit](media/book/pictures.png)

A picture on a page counts the thing or shows the thing. 640 sign-ups are 640 dots, and the 90 who got a place light up. If a picture would only decorate, the page has no picture.

## Color and lettering

![Six palettes](media/book/palettes.png)

Five colors each, with fixed jobs:

- **main** is the year, the first page and the big moments
- **soft** is the light page, and the accent on dark ones
- **second** is the change of mood halfway
- **ink** and **paper** are the dark and the light page, and the text on all the others

Flat color to the edges, no gradients, no shadows. Two pages in a row never share a background, so you always feel the turn.

## Layout

![Three layouts of the same fact](media/book/layouts.png)

The same fact, three ways. `bottom` lets you see the amount first and read the number second. `top` says it first and proves it after. `type` trusts the word alone.

## Movement

![Four page turns](media/book/moves.png)

One film uses one page turn from start to end. Mixing them looks like a mistake. Only a run of names is allowed to cut, one name on each beat.

## Rhythm

![Pages of the example on a timeline, with beats below](media/book/rhythm.png)

Width is time. The marks below are beats. Even timing is what makes a recap boring, so names take half a second, ordinary months a little over one, and the two or three big moments about two and a half. Full pages get three to four, because people need to read them.

Every page turns on a beat or halfway between two.

## Sound

The music is written by code for each film, so you own it and nobody can mute it for a famous song.

| Mood | Sounds like |
|---|---|
| `techno` | dry kick, rolling bass, a line that slowly opens |
| `house` | warm, long chords |
| `calm` | felt piano, one note for each page |
| `noir` | dark, broken beat |
| `club` | louder house |

The groove stays steady and the pages fall on it. A drop and a hit on every page make a personal film feel like an advert.

## Words

- Say it, then stop. No "humbled", no "helped to", no small print.
- Topics, not titles. "5 on mapping reefs" means something to a stranger.
- Spell out abbreviations. Give every number its noun.
- "We" when it was we.
- Every fact has a source, or it is not in the film.
- Leave out private life, health, money and other people's names.

## Ending

![Four endings](media/book/endings.png)

A clear photo, a name, one line, two links. Then it stops.

## Make your own look

In `story.json`, start from a look and change what you like:

```json
"style": {
  "base": "letters",
  "palette": {"main": "7a1f3d", "soft": "f3d9c4"},
  "layout": "type",
  "move": "left",
  "months": "number",
  "ending": "circle",
  "mood": "house"
}
```

To add a whole new one, copy an entry in [`scripts/styles.py`](year-in-review-video/scripts/styles.py), give it five colors and a font, and run `looks` to see it next to the others.

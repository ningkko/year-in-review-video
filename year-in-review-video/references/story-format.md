# story.json

Canvas 1080x1350 (4:5). Times in steps of 0.25 s. Paths are relative to the file. See `assets/example/story.json`.

## Top level
- `year`
- `style` (required): a look by name, or a look with changes: `{"base": "letters", "palette": {"main": "#7a1f3d"}, "move": "left", "ending": "circle"}`

| look | feel | layout | pages move | music |
|---|---|---|---|---|
| `poster` | red, yellow, black; tall condensed letters | words only, huge | sideways | house |
| `letters` | green and plum; soft serif | text above picture | fade | calm |
| `night` | dark, mint; typewriter letters | picture above text | wipe down | noir |
| `candy` | pink, peach, blue; round letters | text above picture | up | house |
| `field` | orange, sky, forest; square letters | text above picture | sideways | noir |
| `studio` | blue and purple; neutral letters | picture above text | up | techno |

  Can be changed: `palette`, `layout` (`bottom`, `top`, `type`; also per card), `move` (`up`, `left`, `wipe`, `fade`), `months` (`letters`, `dots`, `number`, `none`), `ending` (`rounded`, `square`, `circle`, `full`), `ground` (background of title and ending), `mood`. `fonts` and `year` take file names from `assets/fonts`. To add a look, copy an entry in `scripts/styles.py`.
- `palette` (optional, same as inside `style`): `paper`, `ink`, `main`, `soft`, `second` as hex. `main` must be dark or strong enough for white text. Use the person's own brand colours when they have them, but keep `main` the most saturated: it decides the thumbnail.
- `known_abbreviations`: ones strangers know (MIT, NASA).
- `music`: `{"mood": "techno" | "house" | "calm" | "noir" | "club" | "none", "bpm": 125, "key": 0, "seed": 4}` (default: the mood of the look; `techno` runs at 125, keep the others at 120) or `{"file": "song.wav"}` for music they have rights to. Write `secs` in steps of 0.25; above 120 every page is shortened by the same factor so it stays on the beat. Change `seed` or `key` (semitones) for a different take.

## opening
- `{"type": "video", "src": "clip.mov", "start": 0.4, "end": 3.2, "focus": [0.5, 0.5]}`: plays at its own speed from the first frame (`hold` freezes it first, default 0), then the year grows into the first page. Choose `start` by looking at frames. The year stands behind the person (`"person_in_front": false` turns that off). `year_y` moves it (0-1).
- `{"type": "photo", "src": "me.jpg", "hold": 1.2, "crop": [x, y, w, h]}`: crop in fractions.
- `{"type": "title"}`: only the year.

## cards
All have `type`, `bg` (palette name), `secs`, `source`. Optional `month` (1-12 or `[6, 8]`) draws the month bar. `big_moment: true` gives the page more weight in the music; use two or three. Pages slide up. Neighbouring pages need different `bg`. The first card must be `main`.

| type | fields | secs |
|---|---|---|
| `number` | `big` (number or one or two words), `unit`, `caption`, `label` (default: the month), and `picture` or `names` | 1.25-2.5 |
| `flash` | `title`, `items`, `each` (default 0.5; no `secs`, no `bg`) | 0.5 per name |
| `breakdown` | `big`, `unit`, `rows` `[[6, "on mapping reefs"], ...]` (must add up) | 2.5 |
| `list` | `title`, `rows` `[["Feb", "Nairobi", "detail"], ...]` up to 5, `foot` | 2.5-3 |
| `groups` | `title`, `groups` `[{"label", "items"}]` | 2.5-3.5 |
| `months` | `title`, `rows` `[["Jan", "..."], ...]` twelve of them | 3.5-4.5 |
| `statement` | `text`, `sub` | 1.5-2 |

`names`: 4-6 rows of names, separate names in a row with three spaces.

`picture`: `{"kind": "dots", "n": 640, "hit": 90}` · `pages n` · `people n` · `buildings n` · `checks n` · `bars values labels` · `line values` · `links` (many pointing at one) · `book` · `letter text` · `stage`. Use real counts. To add one, write `pic_name(p, a)` in `scripts/draw.py`; it is picked up automatically.

## ending
`photo`, `crop` `[x, y, w, h]` in fractions (square looks best), `name`, `line`, `links` (two), `secs` (3.5-4).

## Ways to tell it
- **By month**: the order below. Best when something happened all year.
- **Countdown**: five to seven `number` cards from small to large, no months, the largest as the big moment.
- **Chapters**: a `statement` opens each of three chapters, two or three cards in each.
- **One big thing**: three or four cards on a single story (a launch, a move, a race), then `months` for the rest.
- **Questions**: a `statement` with a question, a `number` or `flash` as the answer, four or five times.

## An order that works
opening → January, one page per month that deserves it, big moments longer → what was published or made, by topic → one page of all-time totals → people → the year on one page → next year → ending. Use `flash` for who used or covered it this year, next to the month it happened.

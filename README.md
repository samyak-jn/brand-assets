# brand-assets

Images and short videos for my LinkedIn and X posts. Files here are linked from scheduled posts, so they may appear before the post goes live. Replacing a file at the same path updates every post that links to it.

These templates follow the same rules as my site. Everything is black, white and grey, set in IBM Plex Sans at two weights. I show emphasis with size, weight or one solid black block, never with colour. Plex Mono appears only where there is real code, a command or a package name, so when you see it you can type it. There are no kickers in capitals, no accent colour, no rounded corners and no shadows. Photos keep their colour because they are the only thing here that is not a diagram. The aim is that a release card, a status table and a page on the site read as one person writing plainly about specific work.

## Layout

```
posts/<yyyy-mm>/<date>-<topic>-<format>.<png|mp4>
templates/   HTML for each card type, plus tokens.json
tools/       cards.py (the card system) and build.py (every post's content and the renderer)
```

## Colours

| Token | Light | Dark |
|---|---|---|
| Background | #ffffff | #101010 |
| Surface | #f2f2f2 | #1b1b1b |
| Text | #111111 | #f0f0f0 |
| Muted text | #555555 | #b0b0b0 |
| Lines | #dddddd | #2e2e2e |

No accent colour, gradients, shadows or glows.

## Type

IBM Plex Sans for everything, at 400 and 600. Headings are semibold and in sentence case. Numbers use tabular figures. IBM Plex Mono only for real code, commands and package names, such as `tmux`, `createrepo` or `dnf upgrade`. No capitalised labels and no letter-spaced text above headings.

## Cards

Every card is 1080 by 1350 px with square corners, 1px hairlines, a lot of white space and left-aligned text. A card has a muted context line, a semibold headline, its content, and a footer with my name and samyak-jn.com on separate lines.

- Status card: a two-column table. Rows that matter are set in semibold with no fill. The final verdict, such as Go, is the one black block.
- Diagram card: grey boxes with a hairline border, joined by thin arrows. The step the post is about is an inverted box: black fill, white text. Its note is semibold.
- Release card: a vertical release line with black squares. The milestone is a black block. What comes next is a light grey line ending in an outlined square.
- Motion clip: the diagram's boxes draw in grey, the focus box fills black last, then a dark end card.

One inverted block per card at most.

## Writing on cards and in posts

Plain first person, short sentences, specific facts. No "passionate", no hype, no vague lists of three. Items are joined with commas, a colon or a new line, never with a middle dot or a vertical bar. No arrows in text and no emoji as icons. Ranges use an en dash, as in 3–4 hours or 2023–present. Dates are written like Dec 9, 2026.

## Rendering

```
pip install playwright && playwright install chromium
python3 tools/build.py                       # every card
python3 tools/build.py p02-branching-status  # one card
python3 tools/build.py motion                # the post 5 clip, needs ffmpeg
```

Set `PLEX_FONTS` to a folder holding the IBM Plex release packages to render with local fonts. Without it the cards load IBM Plex from Google Fonts. Output goes to `build/out/`. Copy a file into `posts/` under its dated name.

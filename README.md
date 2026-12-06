<img src="docs/hero.jpg" alt="unskippable: an agent skill for pitch decks people read to the end">

An agent skill that makes pitch decks in one strict style. Three acts, one accent colour, huge tight type, real images, and a list of AI-deck tells it refuses to make. It builds HTML into a PDF, an editable PPTX and a contact sheet.

Made while building decks for my own projects.

## Same company, two decks

| What an agent makes by default | What this skill makes |
|---|---|
| <img src="docs/before.jpg" alt="Generic AI deck slide: purple gradient, emoji, cards, centred title"> | <img src="docs/after.jpg" alt="Full-bleed launch photo with one left-aligned line"> |

## Three acts

<img src="docs/acts.jpg" alt="Stop the scroll, set the hook, keep momentum">

- **Stop the scroll.** Slides 1 and 2: one real image, one line. No logo slide, no agenda.
- **Set the hook.** Slides 3 to 5: the story, the surprise, one giant number with a source.
- **Keep momentum.** One idea per slide. Risks as tests you control. Then the ask.

## The slop list

The deck fails if it has any of these:

card grids · eyebrow labels · 01/02/03 numbers · italic accent words · emoji and icons · stock or AI art · centred headings · purple gradients · "revolutionizing", "seamless", "leverage" · text on busy photo areas · straight quotes · orphans · letterboxed images

## Numbers stay honest

Every number gets a source line and a tag: measured, predicted or target. Risk is shown as the tests you control, not as a low-odds headline.

## Install

Clone it into your agent's skills folder.

```
git clone https://github.com/ptlnextdoor/unskippable ~/.claude/skills/unskippable   # Claude Code
git clone https://github.com/ptlnextdoor/unskippable ~/.codex/skills/unskippable    # Codex
```

Then ask your agent for a pitch deck. It reads `SKILL.md` and starts from the demo.

## Build the demo

```
pip install -r requirements.txt && python -m playwright install chromium
python tools/build.py examples/topoff Topoff_Deck
```

<img src="docs/contact.jpg" alt="Contact sheet of the nine-slide demo deck">

[Full demo PDF](examples/topoff/Topoff_Deck.pdf). Topoff is a fictional satellite refuelling company made up for this demo. Its numbers are made up too, and each slide says so.

## Credits

Photos: NASA, public domain ([images.nasa.gov](https://images.nasa.gov)). Fonts: [Inter and Inter Tight](https://github.com/rsms/inter), SIL Open Font License. Code: MIT.

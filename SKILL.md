---
name: unskippable
description: Use for any pitch deck (investor, accelerator, fellowship, grant) or deck-style visual such as a poster, a site hero or a social graphic. Gives a three-act structure, one strict look, a list of banned AI-deck tells, number-sourcing rules, and a build tool that turns HTML into PDF, editable PPTX and a contact sheet.
---

# unskippable

A deck is read in a few seconds per slide, often on a phone, often by someone who sees fifty decks a week. Every rule below exists so the reader does not stop.

Start from `examples/topoff/` (copy the folder, keep the CSS link path right) and change the content.

## Structure: three acts, not the standard slide order

1. **Stop the scroll (slides 1 and 2).** One full-bleed real visual and one line. A render, a test frame, a lab photo, the product in a hand. No specs, no agenda, no logo slide, no "Introducing".
2. **Set the hook (slides 3 to 5).** The story (why you, why now), the surprising insight, the proof image, one giant number.
3. **Keep momentum (the rest).** One idea per slide. A plan. The ask. The goal is that they ask questions, not that you close.

Do not follow the "problem, solution, market, team, ask" template order. Use it as a checklist of what must appear somewhere, not as the sequence.

Risk is never a low-odds headline ("~30% chance"). Frame it as the tests you control ("Three tests stand between the prototype and a first customer"), and put the honest odds in one footnote.

## Look

- Huge, tight sans headlines: Inter Tight, tracking about -0.03 to -0.045 em, line height under 1. Left-aligned. Never centred.
- One accent colour per deck, taken from the subject (the glow in the hero photo, the material, the product). Use it only for the one thing on the slide that matters.
- A dark ground or a cool paper ground. Full-bleed real images. One plain caption line under a thin rule at the foot.
- Giant numbers as display type (`+5 yrs`, `<0.1 mm`, `$2.4M`) with a small source line under them.
- Text over a photo sits on a shaded gradient, never on the busy part of the image.
- Lists are hairline rows, not cards.

## Slop list (the deck fails if any of these are present)

- Card grids, boxes with rounded corners and drop shadows
- Tiny all-caps eyebrow labels over headings ("THE PROBLEM")
- Section numbers like 01 / 02 / 03
- Italic or gradient accent words inside a headline
- Emoji, arrow icons, icon sets, sparkles
- Stock photos, cartoon or 3D-blob illustrations, AI-generated "tech" art
- Centred or tilted headings
- Purple-to-pink gradients and other default "startup" backgrounds
- Buzzword copy: revolutionizing, leveraging, seamless, cutting-edge, unlock, empower
- Text over busy image areas without shading
- Straight quotes (use “ ” and ’), orphans and widows (one word alone on the last line)
- Letterboxed or stretched images

## Numbers and honesty

- Every number has a source line and is marked **measured**, **predicted** or **target**.
- Never invent a figure to make a slide look concrete. If it is a guess, call it a target and say whose.
- Do not put confidential numbers (unfiled IP, private financials, partner terms) in a deck that gets forwarded.
- No em dashes in deck copy. Plain words over impressive ones.

## Photos and people

- Real photos beat renders, renders beat illustrations, and illustrations never appear.
- Use the whole photo or a cut-out of the person. Never crop through a face or split a person across a frame edge.
- Quote real people only with their OK. A photo with a notable person is captioned "met at <event>" or "pitched at <event>". Never imply an advisor or investor link that does not exist.
- Credit every photo you did not take in the caption line.

## Build

```
pip install -r requirements.txt && python -m playwright install chromium
python tools/build.py examples/topoff Topoff_Deck
```

- `src/deck.html`: one `<section class="s">` per 1920x1080 slide. Every element marked `data-t` becomes an editable PowerPoint text box over a text-free slide image.
- `src/assets.py`: `ASSETS = {name: (source_path, crop_box or None, display_w, display_h)}`. Photos are cropped and saved at 2x the display size as quality-85 JPEG, never upscaled. Optional `QR = {name: url}` writes vector QR codes.
- Output: PDF (must be under 10 MB), editable PPTX, `slides/NN.png`, and a contact sheet.

Always open the contact sheet and every changed slide before you ship. Check each slide against the slop list.

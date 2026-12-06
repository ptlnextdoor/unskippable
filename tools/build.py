"""Deck builder: crop photos, render deck.html to PDF + slide PNGs, contact sheet, editable PPTX.

Usage: python tools/build.py <deck_dir> <basename> [--no-assets]
  <deck_dir>/src/assets.py defines ASSETS = {name: (source_path, (l, t, r, b) or None, display_w, display_h)}
  <deck_dir>/src/deck.html holds one <section class="s"> per slide (1920x1080 CSS px).
Every element marked data-t becomes an editable PowerPoint text box over a text-free slide image.
Optional QR = {name: url} in assets.py is written as src/img/<name>.svg (vector, stays sharp in the PDF).
"""
import importlib.util, io, os, sys
import segno
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Pt

DECK, BASE = os.path.abspath(sys.argv[1]), sys.argv[2]
SRC = os.path.join(DECK, 'src')
W, H = 1920, 1080
EMU = 6350  # 13.333 in / 1920 px


def prep_assets():
    spec = importlib.util.spec_from_file_location('assets', os.path.join(SRC, 'assets.py'))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    os.makedirs(os.path.join(SRC, 'img'), exist_ok=True)
    for name, (path, box, dw, dh) in mod.ASSETS.items():
        im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
        if box:
            im = im.crop(box)
        # 2x the display box, never upscaled past the source pixels
        scale = min(2 * dw / im.width, 2 * dh / im.height, 1.0)
        if scale < 1.0:
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        im.save(os.path.join(SRC, 'img', name + '.jpg'), quality=85, optimize=True, progressive=True)
        print(f'{name}: {im.width}x{im.height} for {dw}x{dh} display ({im.width / dw:.2f}x)')
    for name, url in getattr(mod, 'QR', {}).items():  # dark on light with a quiet zone: every phone camera reads it
        segno.make(url, error='m').save(os.path.join(SRC, 'img', name + '.svg'), scale=10, border=2,
                                        dark='#0b0b0c', light='#f2efea')


TEXT_JS = """() => [...document.querySelectorAll('section.s')].map(s => {
  const o = s.getBoundingClientRect();
  return [...s.querySelectorAll('[data-t]')].map(e => {
    const r = e.getBoundingClientRect(), c = getComputedStyle(e);
    return {x: r.left - o.left, y: r.top - o.top, w: r.width, h: r.height, text: e.innerText,
            size: parseFloat(c.fontSize), weight: parseInt(c.fontWeight), color: c.color,
            align: c.textAlign, family: c.fontFamily.split(',')[0].replace(/["']/g, ''),
            lh: parseFloat(c.lineHeight) / parseFloat(c.fontSize) || 1.2,
            ls: parseFloat(c.letterSpacing) || 0,
            lines: Math.round(r.height / (parseFloat(c.lineHeight) || parseFloat(c.fontSize) * 1.2))};
  });
})"""


def rgb(css):
    v = [int(float(x)) for x in css[css.index('(') + 1:css.index(')')].split(',')[:3]]
    return RGBColor(*v)


def render():
    url = 'file://' + os.path.join(SRC, 'deck.html')
    pdf = os.path.join(DECK, BASE + '.pdf')
    shots, bare = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
        pg.goto(url, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        pg.pdf(path=pdf, width=f'{W}px', height=f'{H}px', print_background=True)
        texts = pg.evaluate(TEXT_JS)
        secs = pg.query_selector_all('section.s')
        for s in secs:
            shots.append(Image.open(io.BytesIO(s.screenshot())).convert('RGB'))
        pg.add_style_tag(content='[data-t]{visibility:hidden !important}')
        for s in secs:
            bare.append(Image.open(io.BytesIO(s.screenshot())).convert('RGB'))
        b.close()
    os.makedirs(os.path.join(DECK, 'slides'), exist_ok=True)
    for i, im in enumerate(shots, 1):
        im.resize((W, H), Image.LANCZOS).save(os.path.join(DECK, 'slides', f'{i:02d}.png'))
    return pdf, shots, bare, texts


def build_pptx(bare, texts):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(W * EMU), Emu(H * EMU)
    for im, items in zip(bare, texts):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        buf = io.BytesIO(); im.save(buf, 'JPEG', quality=85, optimize=True, progressive=True); buf.seek(0)
        sl.shapes.add_picture(buf, 0, 0, Emu(W * EMU), Emu(H * EMU))
        notes = []
        for t in items:
            if not t['text'].strip():
                continue
            # PowerPoint metrics differ a little: give one-line text room so it never re-wraps, kept on the slide
            pad = max(8, t['w'] * (0.3 if t['lines'] == 1 else 0.04))
            room = {'right': t['x'], 'center': 2 * min(t['x'], W - t['x'] - t['w'])}.get(t['align'], W - t['x'] - t['w'])
            pad = max(0, min(pad, room))
            x = t['x'] - (pad if t['align'] == 'right' else pad / 2 if t['align'] == 'center' else 0)
            box = sl.shapes.add_textbox(Emu(round(x * EMU)), Emu(round(t['y'] * EMU)),
                                        Emu(round((t['w'] + pad) * EMU)), Emu(round(t['h'] * EMU)))
            tf = box.text_frame
            tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            for k, line in enumerate(t['text'].split('\n')):
                para = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                para.alignment = {'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}.get(t['align'], PP_ALIGN.LEFT)
                para.line_spacing = t['lh']
                run = para.add_run(); run.text = line
                f = run.font
                f.size = Pt(t['size'] * 0.5); f.bold = t['weight'] >= 600
                f.name = t['family']; f.color.rgb = rgb(t['color'])
                if t['ls']:
                    f._element.set('spc', str(round(t['ls'] * 50)))  # px -> 1/100 pt (1 px = 0.5 pt here)
            notes.append(t['text'].replace('\n', ' '))
        sl.notes_slide.notes_text_frame.text = '\n'.join(notes)
    out = os.path.join(DECK, BASE + '.pptx')
    prs.save(out)
    return out


def contact(shots):
    tw, th, cols, g = 640, 360, 4, 16
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * g, rows * th + (rows + 1) * g), (40, 40, 40))
    for i, im in enumerate(shots):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (g + (i % cols) * (tw + g), g + (i // cols) * (th + g)))
    out = os.path.join(DECK, BASE + '_contact.png')
    sheet.save(out)
    return out


if __name__ == '__main__':
    if '--no-assets' not in sys.argv:
        prep_assets()
    pdf, shots, bare, texts = render()
    outs = [pdf, build_pptx(bare, texts), contact(shots)]
    for o in outs:
        print(f'{os.path.getsize(o) / 1e6:6.2f} MB  {o}')
    assert os.path.getsize(pdf) < 10e6, 'PDF over 10 MB'

# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Kitchen subset adapted from Dodoooh/brother_ql_app (CC BY-NC-SA 4.0); see NOTICES.md."""
import subprocess
from tempfile import NamedTemporaryFile

from fastapi import HTTPException
from PIL import Image, ImageDraw, ImageFont

WIDTH = 696
PAD = 10
AREA = WIDTH - 2 * PAD
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def wrap(text, font):
    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split(' '):
            candidate = line + ' ' + word if line else word
            if font.getlength(candidate) <= AREA:
                line = candidate
                continue
            if line:
                yield line
            line = ''
            for char in word:
                if font.getlength(line + char) > AREA:
                    yield line
                    line = ''
                line += char
        yield line


def layout(model):
    # CLI media id, bytes per raster row, minimum feed-axis pixels
    if model in ('PT-P900W', 'PT-P950NW'):
        return 'pt36', 70, 57
    if model.startswith('PT-'):
        return 'pt24', 16, 31
    if model.startswith('QL-1'):
        return '62', 162, 295 if model.startswith('QL-10') else 301
    return '62', 90, 295 if model in ('QL-500', 'QL-550', 'QL-560', 'QL-650TD') else 150


MEDIA = {
    '12': (106, 0), '18': (234, 0), '29': (306, 0), '38': (413, 0),
    '50': (554, 0), '54': (590, 0), '62': (696, 0),
    '17x54': (165, 566), '17x87': (165, 956), '23x23': (202, 202),
    '29x42': (306, 425), '29x90': (306, 991), '39x90': (413, 991),
    '39x48': (425, 495), '52x29': (578, 271), '54x29': (598, 271),
    '60x86': (672, 954), '62x29': (696, 271), '62x100': (696, 1109),
}


def fit_media(text, settings, media, minimum):
    width, height = MEDIA[media]
    lines = text.split('\n')
    for size in range(settings.font_size, 11, -2):
        font = ImageFont.truetype(FONT, size)
        step = sum(font.getmetrics())
        boxes = [font.getbbox(line) for line in lines]
        required = max(r-l for l, _, r, _ in boxes) + PAD*2
        depth = step*len(lines) + PAD*2
        for rotate in (False, True):
            w, h = (height or max(required, minimum), width) if rotate else (width, height or max(depth, minimum))
            if required > w or depth > h or max(w, h) > 3500:
                continue
            image = Image.new('RGB', (w, h), 'white')
            draw = ImageDraw.Draw(image)
            for i, (line, (l, top, r, bottom)) in enumerate(zip(lines, boxes)):
                x = PAD if settings.alignment == 'left' else (w-r+l)//2
                y = (h-step*len(lines))//2 + i*step
                draw.text((x-l, y+(step-bottom-top)//2), line, font=font, fill='black')
            return image.transpose(Image.Transpose.ROTATE_90) if rotate else image
    raise HTTPException(422, 'Слишком длинная этикетка')


def render(job, model='QL-710W', size_id=None):
    text = job.text.rstrip().replace('\r\n', '\n').replace('\r', '\n')
    if not text or '\x00' in text:
        raise HTTPException(422, 'Проверьте текст этикетки')
    if size_id in MEDIA and size_id != '62':
        return fit_media(text, job.settings, size_id, layout(model)[2])
    words = set(text.split())
    for size in range(job.settings.font_size, 7, -2):
        font = ImageFont.truetype(FONT, size)
        if all(font.getlength(word) <= AREA for word in words):
            break
    lines = list(wrap(text, font))
    step = sum(font.getmetrics())
    height = len(lines) * step + PAD * 2
    if height > 3500:
        raise HTTPException(422, 'Слишком длинная этикетка')
    image = Image.new('RGB', (WIDTH, height), 'white')
    draw = ImageDraw.Draw(image)
    for i, line in enumerate(lines):
        left, _, right, _ = draw.textbbox((0, 0), line, font=font)
        x = (WIDTH - (right - left)) // 2 if job.settings.alignment == 'center' else PAD
        draw.text((x, PAD + i * step), line, font=font, fill='black')
    media, _, minimum = layout(model)
    if media.startswith('pt'):
        # Text runs along the cassette, not across the narrow print head.
        width = 128 if media == 'pt24' else 454
        scale = width / height
        if scale * size < 12:
            raise HTTPException(422, 'Слишком длинная этикетка')
        return image.resize((round(WIDTH * scale), width), Image.Resampling.LANCZOS).transpose(Image.Transpose.ROTATE_90)
    if height < minimum and model not in ('QL-710W', 'QL-720NW'):
        padded = Image.new('RGB', (WIDTH, minimum), 'white')
        padded.paste(image, (0, (minimum - height) // 2))
        return padded
    return image


def calibrated(data, height, dx, row_bytes=90, pt=False):
    header = b'G' + row_bytes.to_bytes(2, 'little') if pt else bytes((0x67, 0, row_bytes))
    # Shift after dithering to retain ink beyond the nominal 696-dot area.
    row_size = 3 + row_bytes
    start = len(data) - 1 - height * row_size
    if start <= 0 or data[-1] != 0x1a:
        raise ValueError('Invalid Brother print stream')
    out = bytearray(data)
    for i in range(start, len(data) - 1, row_size):
        if data[i:i+3] != header:
            raise ValueError('Unexpected Brother raster format')
        if dx:
            row = int.from_bytes(data[i+3:i+row_size], 'big')
            shifted = row << dx if dx > 0 else row >> -dx
            out[i+3:i+row_size] = shifted.to_bytes(row_bytes, 'big')
    return bytes(out)


def raster(image, model, options):
    media, row_bytes, _ = layout(model)
    if options.media != 'default':
        media = options.media
    cmd = ['brother_ql_create', '-m', model, '-s', media, '-r', '0',
           '-t', str(options.threshold)]
    if options.dither:
        cmd.append('--dither')
    if not options.hq:
        cmd.append('--lq')
    if not options.cut or model == 'QL-500':
        cmd.append('--no-cut')
    try:
        with NamedTemporaryFile(suffix='.png') as png:
            image.save(png, format='PNG')
            png.flush()
            result = subprocess.run([*cmd, png.name], capture_output=True,
                                    check=True, timeout=8)
        # At 100% without dithering even the head margins become solid black.
        dx = 0 if not options.dither and options.threshold == 100 else round(options.offset * 300 / 25.4)
        pt = media.startswith('pt')
        return calibrated(result.stdout, image.height, 0 if media != '62' else dx, row_bytes, pt)
    except (OSError, subprocess.SubprocessError, ValueError, OverflowError) as exc:
        raise HTTPException(502, 'Ошибка подготовки задания печати') from exc

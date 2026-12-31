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


def render(job, model='QL-710W'):
    text = job.text.rstrip().replace('\r\n', '\n').replace('\r', '\n')
    if not text or '\x00' in text:
        raise HTTPException(422, 'Проверьте текст этикетки')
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
        return calibrated(result.stdout, image.height, 0 if pt else dx, row_bytes, pt)
    except (OSError, subprocess.SubprocessError, ValueError, OverflowError) as exc:
        raise HTTPException(502, 'Ошибка подготовки задания печати') from exc

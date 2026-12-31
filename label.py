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


def render(job):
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
    return image


def calibrated(data, height, dx):
    # Both supported QLs use 720-dot reversed scan lines on uncompressed tape.
    # Shift after dithering to retain ink beyond the nominal 696-dot area.
    row_size = 3 + 90
    start = len(data) - 1 - height * row_size
    if start <= 0 or data[-1] != 0x1a:
        raise ValueError('Invalid Brother print stream')
    out = bytearray(data)
    for i in range(start, len(data) - 1, row_size):
        if data[i:i+3] != b'g\x00\x5a':
            raise ValueError('Unexpected Brother raster format')
        if dx:
            row = int.from_bytes(data[i+3:i+row_size], 'big')
            shifted = row << dx if dx > 0 else row >> -dx
            out[i+3:i+row_size] = shifted.to_bytes(90, 'big')
    return bytes(out)


def raster(image, model, options):
    cmd = ['brother_ql_create', '-m', model, '-s', '62', '-r', '0',
           '-t', str(options.threshold)]
    if options.dither:
        cmd.append('--dither')
    if not options.hq:
        cmd.append('--lq')
    if not options.cut:
        cmd.append('--no-cut')
    try:
        with NamedTemporaryFile(suffix='.png') as png:
            image.save(png, format='PNG')
            png.flush()
            result = subprocess.run([*cmd, png.name], capture_output=True,
                                    check=True, timeout=8)
        # At 100% without dithering even the head margins become solid black.
        dx = 0 if not options.dither and options.threshold == 100 else round(options.offset * 300 / 25.4)
        return calibrated(result.stdout, image.height, dx)
    except (OSError, subprocess.SubprocessError, ValueError, OverflowError) as exc:
        raise HTTPException(502, 'Ошибка подготовки задания печати') from exc

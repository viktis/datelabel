# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Run in a fresh container with --network none. Never transmit a job."""
import asyncio
import subprocess
from typing import get_args
import json
import re
from pathlib import Path
from unittest.mock import patch

import app


def check_ui():
    html = Path('index.html').read_text()
    translations, _ = json.JSONDecoder().raw_decode(html.split('const translations = {en: ')[1])
    markup, script = html.split('<script>')
    ids = re.findall(r' id="([^"]+)"', markup)
    assert len(set(ids)) == len(ids), 'Duplicate element ID'
    strings = re.findall(r'>([^<>]+)<', markup.split('</style>')[-1])
    strings += re.findall(r'(?:aria-label|alt|placeholder|data-text)="([^"]+)"', markup)
    strings += re.findall(r"'([^'\n]*[а-яА-Я][^'\n]*)'", script.split('const language=')[1])
    for path in ('app.py', 'label.py'):
        strings += re.findall(r"HTTPException\(\d+, '([^']+)'", Path(path).read_text())
    for text in strings:
        if re.search('[а-яА-Я]', text) and text.strip() not in ('Русский', 'Українська'):
            assert text in translations or text.strip() in translations, text
    locales, _ = json.JSONDecoder().raw_decode(script.split('Object.assign(translations,')[1])
    assert len(locales) == 8
    for values in locales.values():
        assert values.keys() == translations.keys() and all(values.values())
        assert all(values.get(key) for key in ('Приготовлено', 'Вскрыто', 'Годен до:', 'Формат даты', 'Открыта крышка', 'Ошибка связи с принтером'))
    assert app.app.version in markup


async def check_print():
    assert not app.profile_path.exists() and not app.profile.host, 'Use an empty test container'
    models = get_args(app.PrinterProfile.model_fields['deviceModel'].annotation)
    cli = subprocess.check_output(['brother_ql_info', 'list-models'], text=True)
    assert set(models) == set(cli.split(':', 1)[1].split())
    assert set(models) == set(re.findall(r'<option(?: selected)?>((?:QL|PT)-[^<]+)</option>', Path('index.html').read_text()))
    from PIL import Image
    from io import BytesIO
    saved = app.profile.model_dump()
    for model, size, width in [('PT-P700', 'default', 128), ('PT-P900W', 'default', 454), ('QL-720NW', '29x90', 306)]:
        job = app.PreviewJob(text='Soup', preview_model=model, settings={'label_size': size})
        assert Image.open(BytesIO(app.preview(job).body)).width == width
        assert app.profile.model_dump() == saved
    from usb_sink import write_job
    import os
    from types import SimpleNamespace
    info = SimpleNamespace(st_mode=0o020000, st_rdev=os.makedev(180, 0))
    with patch('os.open', return_value=42), patch('os.fstat', return_value=info), patch('os.close'), patch('os.write', side_effect=[2, 3]) as write:
        write_job(b'12345')
        assert bytes(write.call_args.args[1]) == b'345'
    usb = app.PrinterProfile(transport='usb', deviceModel='QL-720NW')
    await app.save_profile(usb)
    with patch('app.usb_write') as sink, patch('app.socket.create_connection') as tcp:
        await app.print_label(app.Job(text='USB'))
        assert sink.call_args.args[0].endswith(b'\x1a') and not tcp.called
        with patch('app.PREVIEW_ONLY', True):
            try:
                await app.print_label(app.Job(text='USB'))
            except app.HTTPException as e:
                assert e.status_code == 403
            else:
                raise AssertionError('Preview sent to USB')
        sink.assert_called_once()
    for size, (width, height) in app.MEDIA.items():
        options = app.PrinterProfile(media=size)
        img = app.job_image(app.Job(text='Prepared:\n31.12.2026'), options)
        assert img.width == width and (not height or img.height == height)
        print(size, flush=True)
        assert app.raster(img, options.deviceModel, options).endswith(b'\x1a')
    for model in models:
        if model in ('QL-710W', 'QL-720NW'):
            continue
        profile = app.PrinterProfile(deviceModel=model)
        image = app.render(app.Job(text='Prepared:\n31.12.2026\n14:35:12'), model)
        data = app.raster(image, model, profile)
        assert data.endswith(b'\x1a'), model
    for model, text in [('QL-710W', 'Приготовлено'), ('QL-720NW', 'Opened')]:
        profile = app.PrinterProfile(transport='tcp', host='10.0.0.2', deviceModel=model)
        await app.save_profile(profile)
        assert app.PrinterProfile.model_validate_json(app.profile_path.read_text()) == profile
        packet = bytearray(32)
        packet[:3] = bytes.fromhex('80 20 42')
        packet[10:12] = bytes([62, 10])
        with patch('app.socket.create_connection') as connect:
            stream = connect.return_value.__enter__.return_value
            stream.recv.side_effect = [packet[:8], packet[8:]]
            assert await app.printer_status() == {'status': 'ready', 'media': '62', 'width': 62, 'length': 0, 'kind': 10}
            stream.sendall.assert_called_once_with(bytes.fromhex('1b 69 53'))
            async with app.printer:
                assert await app.printer_status() == {'status': 'busy'}
            connect.assert_called_once()
        for pos, value, state in [(9, 16, 'cover_open'), (8, 1, 'no_media'), (10, 29, 'wrong_media'),
                                  (19, 1, 'printing'), (0, 0, 'unknown'), (9, 128, 'error')]:
            changed = packet.copy()
            changed[pos] = value
            assert app.decode_status(changed) == state
        die = packet.copy()
        die[10:12] = bytes([29, 11])
        die[17] = 90
        assert app.decode_status(die, '29x90') == 'ready'
        assert app.decode_status(die) == 'wrong_media'
        assert app.decode_status(packet[:-1]) == 'unknown'
        job = app.Job(text=text + ':\n31.12.2026\n14:35:12')
        assert app.preview(job).body.startswith(b'\x89PNG')
        with patch('app.socket.create_connection') as connect:
            await app.print_label(job)
            connect.return_value.__enter__.return_value.sendall.assert_called_once()


check_ui()
asyncio.run(check_print())
print('OK')

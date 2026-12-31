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
        if re.search('[а-яА-Я]', text) and text.strip() != 'Русский':
            assert text in translations or text.strip() in translations, text
    assert app.app.version in markup


async def check_print():
    assert not app.profile_path.exists() and not app.profile.host, 'Use an empty test container'
    models = get_args(app.PrinterProfile.model_fields['deviceModel'].annotation)
    cli = subprocess.check_output(['brother_ql_info', 'list-models'], text=True)
    assert set(models) == set(cli.split(':', 1)[1].split())
    assert set(models) == set(re.findall(r'<option(?: selected)?>((?:QL|PT)-[^<]+)</option>', Path('index.html').read_text()))
    for model in models:
        if model in ('QL-710W', 'QL-720NW'):
            continue
        profile = app.PrinterProfile(deviceModel=model)
        image = app.render(app.Job(text='Prepared:\n31.12.2026\n14:35:12'), model)
        data = app.raster(image, model, profile)
        assert data.endswith(b'\x1a'), model
    for model, text in [('QL-710W', 'Приготовлено'), ('QL-720NW', 'Opened')]:
        profile = app.PrinterProfile(host='10.0.0.2', deviceModel=model)
        await app.save_profile(profile)
        assert app.PrinterProfile.model_validate_json(app.profile_path.read_text()) == profile
        packet = bytearray(32)
        packet[:3] = bytes.fromhex('80 20 42')
        packet[10:12] = bytes([62, 10])
        with patch('app.socket.create_connection') as connect:
            stream = connect.return_value.__enter__.return_value
            stream.recv.side_effect = [packet[:8], packet[8:]]
            assert await app.printer_status() == {'status': 'ready'}
            stream.sendall.assert_called_once_with(bytes.fromhex('1b 69 53'))
            async with app.printer:
                assert await app.printer_status() == {'status': 'busy'}
            connect.assert_called_once()
        for pos, value, state in [(9, 16, 'cover_open'), (8, 1, 'no_media'), (10, 29, 'wrong_media'),
                                  (19, 1, 'printing'), (0, 0, 'unknown'), (9, 128, 'error')]:
            changed = packet.copy()
            changed[pos] = value
            assert app.decode_status(changed) == state
        assert app.decode_status(packet[:-1]) == 'unknown'
        job = app.Job(text=text + ':\n31.12.2026\n14:35:12')
        assert app.preview(job).body.startswith(b'\x89PNG')
        with patch('app.socket.create_connection') as connect:
            await app.print_label(job)
            connect.return_value.__enter__.return_value.sendall.assert_called_once()


check_ui()
asyncio.run(check_print())
print('OK')

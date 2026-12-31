# SPDX-License-Identifier: CC-BY-NC-SA-4.0
import asyncio
import io
import os
import re
import socket
import subprocess
import sys
import time
from ipaddress import IPv4Address, IPv4Network
from pathlib import Path
from typing import Literal

from label import MEDIA, layout, raster, render
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

PORT = int(os.getenv('PRINTER_PORT', '9100'))
LAN = tuple(map(IPv4Network, ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')))


def printer_ip(host):
    try:
        ip = IPv4Address(host)
    except ValueError:
        if (not host or len(host) > 253 or not re.search('[a-zA-Z]', host)
                or not all(re.fullmatch(r'[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?', part)
                           for part in host.split('.'))):
            raise HTTPException(422, 'Укажите IPv4 или DNS-имя без протокола и порта')
        try:
            ip = IPv4Address(socket.gethostbyname(host))
        except OSError as exc:
            raise HTTPException(422, 'Не удалось найти принтер по этому имени') from exc
    if not any(ip in network for network in LAN):
        raise HTTPException(422, 'Укажите адрес принтера в локальной сети')
    return str(ip)


PREVIEW_ONLY = os.getenv('PREVIEW_ONLY') == '1'
app = FastAPI(title="DateLabel", version="1.2.0-beta.2", docs_url=None, redoc_url=None)
printer = asyncio.Lock()


class Profile(BaseModel, extra='forbid', strict=True):
    offset: float = Field(default=-0.5, ge=-1, le=1)
    cut: bool = True
    hq: bool = True
    dither: bool = True
    threshold: int = Field(default=70, ge=0, le=100)


Model = Literal[
        'QL-500', 'QL-550', 'QL-560', 'QL-570', 'QL-580N',
        'QL-600', 'QL-650TD', 'QL-700', 'QL-710W', 'QL-720NW',
        'QL-800', 'QL-810W', 'QL-820NWB', 'QL-1050', 'QL-1060N',
        'QL-1100', 'QL-1110NWB', 'QL-1115NWB', 'PT-E550W', 'PT-P700',
        'PT-P750W', 'PT-P900W', 'PT-P950NW',
    ]


class PrinterProfile(Profile):
    transport: Literal['tcp', 'usb'] = 'tcp'
    media: str = 'default'
    host: str = ''
    deviceModel: Model = 'QL-710W'


profile_path = Path('data/profile.json')
profile = PrinterProfile.model_validate_json(profile_path.read_text()) if profile_path.exists() else PrinterProfile()
if 'host' not in profile.model_fields_set:
    profile = PrinterProfile(**profile.model_dump(exclude_unset=True, exclude={'deviceModel'}),
                             host=os.getenv('PRINTER_HOST', '').strip(),
                             deviceModel=os.getenv('PRINTER_MODEL') or 'QL-710W')


@app.get('/api/v1/settings')
async def get_profile():
    return {'model': profile.deviceModel, 'configured': profile.transport == 'usb' or bool(profile.host), 'profile': profile, 'defaults': Profile()}


@app.put('/api/v1/settings')
async def save_profile(value: PrinterProfile):
    if PREVIEW_ONLY:
        raise HTTPException(403, 'Preview only')
    global profile
    if 'host' not in value.model_fields_set:
        value.host = profile.host
    if 'deviceModel' not in value.model_fields_set:
        value.deviceModel = profile.deviceModel
    for field in ('transport', 'media'):
        if field not in value.model_fields_set:
            setattr(value, field, getattr(profile, field))
    selected(value)
    value.host = value.host.strip()
    if value.host and value.transport == 'tcp':
        await asyncio.to_thread(printer_ip, value.host)
    try:
        tmp = profile_path.with_suffix('.tmp')
        tmp.write_text(value.model_dump_json())
        tmp.replace(profile_path)
    except OSError as exc:
        raise HTTPException(500, 'Не удалось сохранить профиль принтера') from exc
    profile = value
    return profile


class Settings(BaseModel):
    label_size: str = 'auto'
    alignment: Literal['left', 'center'] = 'center'
    font_size: Literal[30, 50, 70, 90] = 50


class Job(BaseModel):
    text: str = Field(min_length=1, max_length=260)
    settings: Settings = Settings()


class PreviewJob(Job):
    preview_model: Model | None = None


def selected(options, requested='auto'):
    default = layout(options.deviceModel)[0]
    size = options.media if requested == 'auto' else requested
    if size == 'default' or size == default:
        return default
    if default != '62' or size not in MEDIA:
        raise HTTPException(422, 'Размер не соответствует модели принтера')
    return size


def job_image(job, options, preview=False):
    size = selected(options, job.settings.label_size)
    if not preview and selected(options) != size:
        raise HTTPException(422, 'Размер не соответствует модели принтера')
    return render(job, options.deviceModel, size)


def usb_write(data):
    # Bound even a blocking usblp write. No shell, network fallback or automatic retry.
    try:
        subprocess.run([sys.executable, 'usb_sink.py'], input=data, check=True, timeout=12)
    except (OSError, subprocess.SubprocessError) as exc:
        raise HTTPException(502, 'Ошибка связи с принтером') from exc


def send(job, options):
    data = raster(job_image(job, options), options.deviceModel, options)
    if options.transport == 'usb':
        return usb_write(data)
    try:
        with socket.create_connection((printer_ip(options.host), PORT), timeout=5) as connection:
            connection.sendall(data)
    except OSError as exc:
        raise HTTPException(502, 'Ошибка связи с принтером') from exc


def decode_status(packet, size='62'):
    if len(packet) != 32 or packet[:3] != bytes.fromhex('80 20 42'):
        return 'unknown'
    error, extra, width, media = packet[8:12]
    kind, phase = packet[18:20]
    if kind not in (0, 2):
        return 'unknown'
    if extra & 16:
        return 'cover_open'
    if error & 3:
        return 'no_media'
    if error or extra or kind == 2:
        return 'error'
    if phase == 1:
        return 'printing'
    if phase != 0:
        return 'unknown'
    if not media:
        return 'no_media'
    return 'ready' if detected(packet) == size else 'wrong_media'


def detected(packet):
    width, kind, length = packet[10], packet[11], packet[17]
    if kind == 10:
        return str(width)
    if kind == 11:
        key = f'{width}x{length}'
        return {'38x90': '39x90', '60x87': '60x86'}.get(key, key)
    return None


def probe(host, size):
    try:
        with socket.create_connection((printer_ip(host), PORT), timeout=2) as conn:
            conn.sendall(b'\x1biS')  # ESC i S: status only, no print or feed
            deadline = time.monotonic() + 2
            packet = bytearray()
            while len(packet) < 32:
                left = deadline - time.monotonic()
                if left <= 0:
                    return {'status': 'unknown'}
                conn.settimeout(left)
                chunk = conn.recv(32 - len(packet))
                if not chunk:
                    return {'status': 'unknown'}
                packet.extend(chunk)
            state = decode_status(packet, size)
            result = {'status': state}
            if state in ('ready', 'wrong_media'):
                result.update(media=detected(packet), width=packet[10], length=packet[17], kind=packet[11])
            return result
    except (OSError, HTTPException):
        return {'status': 'unknown'}


@app.post('/api/v1/printer/status')
async def printer_status():
    if PREVIEW_ONLY:
        raise HTTPException(403, 'Preview only')
    if profile.transport == 'usb':
        return {'status': 'unknown'}
    host = profile.host
    if not host:
        return {'status': 'unconfigured'}
    if profile.deviceModel.startswith('PT-'):
        return {'status': 'unknown'}
    if printer.locked():
        return {'status': 'busy'}
    async with printer:
        return await asyncio.to_thread(probe, host, selected(profile))


@app.get('/manifest.webmanifest', include_in_schema=False)
def manifest():
    return FileResponse('manifest.webmanifest', media_type='application/manifest+json')


@app.get('/icon-{size}.png', include_in_schema=False)
def icon(size: Literal['180', '192', '512']):
    return FileResponse(f'icon-{size}.png', media_type='image/png')


@app.get('/datelabel.svg', include_in_schema=False)
def brand_icon():
    return FileResponse('datelabel.svg', media_type='image/svg+xml')


@app.get('/')
def index():
    if PREVIEW_ONLY:
        html = Path('index.html').read_text().replace('data-preview-only="0"', 'data-preview-only="1"')
        return Response(html, media_type='text/html', headers={'Cache-Control': 'no-store'})
    return FileResponse('index.html')


@app.post('/api/v1/text/preview')
def preview(job: PreviewJob):
    buffer = io.BytesIO()
    model = getattr(job, 'preview_model', None)
    options = PrinterProfile(deviceModel=model) if model else profile
    job_image(job, options, preview=True).save(buffer, format='PNG')
    return Response(buffer.getvalue(), media_type='image/png')


@app.post('/api/v1/text/print')
async def print_label(job: Job):
    if PREVIEW_ONLY:
        raise HTTPException(403, 'Preview only')
    options = profile
    if options.transport == 'tcp' and not options.host:
        raise HTTPException(503, 'Принтер не настроен')
    try:
        await asyncio.wait_for(printer.acquire(), timeout=12)
    except asyncio.TimeoutError:
        raise HTTPException(503, 'Принтер занят')
    try:
        await asyncio.to_thread(send, job, options)
    finally:
        printer.release()
    return {'status': 'sent'}

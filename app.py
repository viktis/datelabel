# SPDX-License-Identifier: CC-BY-NC-SA-4.0
import asyncio
import io
import os
import re
import socket
from ipaddress import IPv4Address, IPv4Network
from pathlib import Path
from typing import Literal

from label import raster, render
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


app = FastAPI(title="DateLabel", version="1.1.0", docs_url=None, redoc_url=None)
printer = asyncio.Lock()


class Profile(BaseModel, extra='forbid', strict=True):
    offset: float = Field(default=-0.5, ge=-1, le=1)
    cut: bool = True
    hq: bool = True
    dither: bool = True
    threshold: int = Field(default=70, ge=0, le=100)


class PrinterProfile(Profile):
    host: str = ''
    deviceModel: Literal['QL-710W', 'QL-720NW'] = 'QL-710W'


profile_path = Path('data/profile.json')
profile = PrinterProfile.model_validate_json(profile_path.read_text()) if profile_path.exists() else PrinterProfile()
if 'host' not in profile.model_fields_set:
    profile = PrinterProfile(**profile.model_dump(exclude_unset=True, exclude={'deviceModel'}),
                             host=os.getenv('PRINTER_HOST', '').strip(),
                             deviceModel=os.getenv('PRINTER_MODEL') or 'QL-710W')


@app.get('/api/v1/settings')
async def get_profile():
    return {'model': profile.deviceModel, 'configured': bool(profile.host), 'profile': profile, 'defaults': Profile()}


@app.put('/api/v1/settings')
async def save_profile(value: PrinterProfile):
    global profile
    if 'host' not in value.model_fields_set:
        value.host = profile.host
    if 'deviceModel' not in value.model_fields_set:
        value.deviceModel = profile.deviceModel
    value.host = value.host.strip()
    if value.host:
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
    label_size: Literal['62'] = '62'
    alignment: Literal['left', 'center'] = 'center'
    font_size: Literal[30, 50, 70, 90] = 50


class Job(BaseModel):
    text: str = Field(min_length=1, max_length=260)
    settings: Settings = Settings()


def send(job, options):
    data = raster(render(job), options.deviceModel, options)
    try:
        with socket.create_connection((printer_ip(options.host), PORT), timeout=5) as connection:
            connection.sendall(data)
    except OSError as exc:
        raise HTTPException(502, 'Ошибка связи с принтером') from exc


@app.get('/datelabel.svg', include_in_schema=False)
def brand_icon():
    return FileResponse('datelabel.svg', media_type='image/svg+xml')


@app.get('/')
def index():
    return FileResponse('index.html')


@app.post('/api/v1/text/preview')
def preview(job: Job):
    buffer = io.BytesIO()
    render(job).save(buffer, format='PNG')
    return Response(buffer.getvalue(), media_type='image/png')


@app.post('/api/v1/text/print')
async def print_label(job: Job):
    options = profile
    if not options.host:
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

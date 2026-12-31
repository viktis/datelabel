<p align="center"><img src="datelabel.svg" width="96" height="96" alt=""></p>
<h1 align="center">DateLabel</h1>
<p align="center"><strong>Cook it. Open it. Label it.</strong></p>

<p align="center">
  <a href="https://github.com/viktis/datelabel/actions/workflows/checks.yml"><img alt="Checks" src="https://github.com/viktis/datelabel/actions/workflows/checks.yml/badge.svg?branch=main"></a>
  <a href="https://github.com/viktis/datelabel/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/viktis/datelabel?color=7967ad"></a>
  <a href="https://github.com/viktis/datelabel/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/license-CC_BY--NC--SA_4.0-514664"></a>
  <img alt="CI targets: Linux amd64 and arm64" src="https://img.shields.io/badge/CI_targets-linux%2Famd64_%C2%B7_linux%2Farm64-334155">
  <img alt="Print tested: QL-710W" src="https://img.shields.io/badge/print_tested-QL--710W-ffda55">
</p>

[Русский](README.ru.md) · [API](API.md) · [Changes](CHANGELOG.md) · [Notices](NOTICES.md)

Print a kitchen label from your phone with one tap. **Prepared** and **Opened** use your device's date and time. Swipe to the second screen for free text, a PNG preview and five recent custom labels. No cloud account, separate print server or CUPS required.

<!-- mobile:start -->
<p align="center">
  <img src="docs/images/en-quick.png?v=2a3c9d0c11ef" width="42%" alt="One-tap printing">
  <img src="docs/images/en-editor.png?v=93c11ce24690" width="42%" alt="Custom label with preview">
</p>
<!-- mobile:end -->

## From the printer to the fridge

| Brother QL-710W | Prepared | Opened |
|:--:|:--:|:--:|
| ![Yellow date label coming out of the printer](docs/images/printer.jpg) | ![Prepared label on a food container](docs/images/prepared.jpg) | ![Opened label on a box of pasta](docs/images/opened.jpg) |

The same **Prepared** label goes from the printer to the container. The pasta box shows the other shortcut, **Opened**. Both labels were printed on 62 mm continuous yellow film tape.

## What goes on the label

| Prepared | Opened | Custom |
|:--:|:--:|:--:|
| Prepared:<br>31/12/2026<br>14:35:12 | Opened:<br>31/12/2026<br>14:35:12 | Pumpkin soup<br>2 servings |

Quick labels use the moment you tap. Custom labels print only the text you enter.

## Hardware

Experimental in 1.2: all 18 QL and 5 P-touch profiles from brother-ql-inventree 1.3. QL default: 62 mm continuous monochrome tape. PT-E550W/P700/P750W: 24 mm; PT-P900W/P950NW: 36 mm. No PT status or offset adjustment. Experimental QL: 7 continuous widths and 12 die-cut sizes. Check the saved TCP printer to suggest a roll, then confirm and save. Linux USB: see OPERATIONS.md. PT-2430PC is not supported. Only QL-710W was physically tested (1.0.0 and 1.1.0). Please report the model, tape and connection in Issues.

Hold a quick action (or use Shift+1 / Shift+2) to set a local date and time, optional name, shelf life in hours and 1–10 copies. Keep the page open until all copies are sent. The first failure stops the batch without retrying. Settings can request status from the saved printer (experimental). Install from your browser over HTTPS for a standalone window. A connection is still required.

## Start with Docker Compose v2

From the extracted source directory:

```sh
docker compose -f compose.public.yaml up -d --build
```

1. Open [test mode](http://127.0.0.1:8080/?debug=1) on the Docker host. It never submits print jobs or saves the printer profile. Preview text still goes to the backend when available.
2. Open [normal mode](http://127.0.0.1:8080/). In **Settings**, choose a model, enter a private IPv4 address or a DNS name resolvable inside the container, then save. Do not include a scheme or port. Clear the address to disable printing.
3. Check the roll before tapping **Prepared**. Every tap sends another job. The ×N counter counts taps within a series, not pending labels. It resets after four seconds.

### Using a phone

The default binding is loopback only. For a trusted LAN, copy `.env.example` to `.env`, set `BIND_ADDRESS` to the Docker host's LAN IP (not the printer IP), rerun Compose and open `http://HOST_IP:8080/`. Anyone with access can print and change settings. There is **no built-in authentication**. For remote use, put the entire origin, including `/api/`, behind HTTPS and an authenticated reverse proxy. Route to HTTP port 8080, protect direct access and do not forward this port publicly. Use a dedicated hostname, not a path prefix.

## Printing and preferences

Choose the interface and label languages separately: English, Russian, German, French, Spanish, Italian, Portuguese, Dutch, Polish or Ukrainian. The eight new translations fall back to English for some messages. Dates follow the label language unless you select a fixed format (for example, 2026-12-31). Language, theme and recent custom text stay in browser storage. Clear history on shared devices. Hold the theme button for system mode. Open Shortcuts on the second screen for keyboard controls.

The shared profile lives in `/app/data/profile.json` on the `profile` volume. `PRINTER_HOST` and `PRINTER_MODEL` only seed an unsaved profile. `PRINTER_PORT` always sets the transport port. Only RFC 1918 IPv4 destinations are supported. Reset restores print parameters, not the address or model. The preview shows layout, not physical feed, calibration or dithering. Offset defaults to −0.5 mm; adjust in 0.1 mm steps if needed. Disable dithering to set a black threshold.

## Operations and support

[Backup, restore, updates and troubleshooting](OPERATIONS.md#en) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

## Author and distribution

DateLabel by [viktis](https://github.com/viktis).

DateLabel code and documentation, including the `label.py` adaptation, use [CC BY-NC-SA 4.0](LICENSE). Noncommercial use only. When sharing, credit the authors, link to the license, indicate changes and share adaptations under the same terms. Third-party dependencies retain their own licenses. Compatibility with the GPL driver for distribution of the combined application or image remains unresolved. [NOTICES](NOTICES.md)

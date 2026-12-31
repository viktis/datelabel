# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Capture mobile UI against a fresh local test container, never a live instance."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

out = Path('dist/screens')
out.mkdir(parents=True, exist_ok=True)
base = 'http://127.0.0.1:8080'
allowed = {('GET', path) for path in ('/?debug=1', '/manifest.webmanifest', '/icon-192.png', '/icon-512.png', '/icon-180.png', '/datelabel.svg', '/api/v1/settings', '/favicon.ico')}
allowed.add(('POST', '/api/v1/text/preview'))


def guard(route):
    req = route.request
    if req.url.startswith(base + '/') and (req.method, req.url[len(base):]) in allowed:
        route.continue_()
    else:
        route.abort()


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for locale, sample in [('en-GB', 'Pumpkin soup\n31 Dec · 03:49'), ('ru-RU', 'Тыквенный суп\n31 декабря · 03:49')]:
        lang = locale[:2]
        page = browser.new_page(locale=locale, timezone_id='UTC', viewport={'width': 390, 'height': 844},
                                has_touch=True, is_mobile=True, device_scale_factor=2,
                                reduced_motion='reduce', color_scheme='light')
        page.clock.set_fixed_time('2026-12-31T03:49:12Z')
        page.route('**/*', guard)
        with page.expect_response(base + '/api/v1/settings') as settings:
            page.goto(base + '/?debug=1')
        assert settings.value.ok
        expect(page.locator('html')).to_have_attribute('lang', lang)
        expect(page.locator('#down')).to_be_in_viewport()
        warning = page.locator('#warning')
        expect(warning).to_have_text('Test mode: printing disabled' if lang == 'en' else 'Тестовый режим: печать отключена')
        expect(warning).to_be_visible()
        page.screenshot(path=out / f'{lang}-quick.png', animations='disabled',
                        style='#warning { display: none !important }')
        expect(warning).to_be_visible()
        quick = page.locator('.quick').first
        quick.tap()
        quick.tap()
        expect(quick.locator('.pair')).to_have_attribute('data-series', '×2')
        quick.click(delay=650)
        expect(page.locator('#details')).to_be_visible()
        expect(quick.locator('.pair')).to_have_attribute('data-series', '×2')
        page.locator('#dish').fill('Soup')
        page.locator('#days button').last.tap()
        expect(page.locator('#when')).to_have_value('2026-12-29T03:49:12')
        expect(page.locator('#days button').last).to_have_attribute('aria-pressed', 'true')
        page.locator('#when').fill('2026-12-20T12:30')
        expect(page.locator('#days [aria-pressed=true]')).to_have_count(0)
        page.locator('#days button').first.tap()
        expect(page.locator('#days button').first).to_have_attribute('aria-pressed', 'true')
        page.locator('#terms button').nth(2).tap()
        expect(page.locator('#hours')).to_have_value('24')
        expect(page.locator('#minus')).to_be_disabled()
        page.locator('#plus').tap()
        page.locator('#plus').tap()
        expect(page.locator('#proof')).to_be_visible()
        expect(page.locator('#sample')).to_contain_text('Soup')
        expect(page.locator('#sample')).to_contain_text('2027')
        expect(page.locator('#submitBatch')).to_contain_text('×3')
        expect(page.locator('#sample')).not_to_have_attribute('aria-busy', 'true')
        for end in (True, False):
            page.locator('#batchBody').evaluate('(el, end) => el.scrollTop = end ? el.scrollHeight : 0', end)
            for selector in ('#dismiss', '#submitBatch'):
                expect(page.locator(selector)).to_be_in_viewport(ratio=1)
        # Simulate an overlay keyboard without resizing the layout viewport.
        page.locator('#dish').focus()
        page.evaluate("""() => {
            Object.defineProperty(visualViewport, 'height', {value: 390, configurable: true});
            visualViewport.dispatchEvent(new Event('resize'));
        }""")
        for field in ('#dish', '#batchCount', '#hours'):
            page.locator(field).focus()
            page.wait_for_function("""selector => {
                const rect = id => document.querySelector(id).getBoundingClientRect();
                return rect('#dismiss').top >= 0 && rect('#submitBatch').bottom <= 390 &&
                    rect(selector).top >= rect('#batchBody').top &&
                    rect(selector).bottom <= rect('#batchBody').bottom;
            }""", arg=field)
        page.evaluate("""() => {
            delete visualViewport.height;
            visualViewport.dispatchEvent(new Event('resize'));
        }""")
        page.locator('#submitBatch').tap()
        expect(page.locator('#details')).not_to_be_visible()
        page.locator('#down').tap()
        page.locator('#text').fill(sample)
        page.locator('#text').blur()
        page.wait_for_function('document.querySelector("#image").naturalWidth > 0')
        expect(page.locator('#image')).to_be_in_viewport()
        suffix = ' · test' if lang == 'en' else ' · тест'
        button = page.locator('#print')
        expect(button).to_contain_text(suffix)
        # Only the caption changes for the photo. Never change debug or the network guard.
        button.evaluate('(button) => { button.lastChild.data = "" }')
        try:
            page.screenshot(path=out / f'{lang}-editor.png', animations='disabled',
                            style='#warning { visibility: hidden !important }')
        finally:
            button.evaluate('(button, value) => { button.lastChild.data = value }', suffix)
        expect(button).to_contain_text(suffix)
        # Local calendar dates must not change with language or UTC offsets.
        assert page.evaluate("""() => {
            const d = new Date(2026, 11, 31, 0, 10);
            return ['iso','uk','us','dot'].map(code=>{
                document.getElementById('dateFormat').value=code;
                return labelDate(d);
            });
        }""") == ['2026-12-31','31/12/2026','12/31/2026','31.12.2026']
        page.locator('#settings').click()
        for code in ('de','fr','es','it','pt','nl','pl','uk',lang):
            page.locator('#language').select_option(code)
            expect(page.locator('html')).to_have_attribute('lang',code)
            assert page.locator('#config').evaluate('e=>e.scrollWidth<=e.clientWidth+1'), code
        page.locator('#labelLanguage').select_option('de')
        page.locator('#dateFormat').select_option('iso')
        page.locator('#media').select_option('29x90')
        page.locator('#save').click()
        page.wait_for_function('document.querySelector("#image").naturalWidth === 306')
        assert page.evaluate("printed('Приготовлено')") == 'Zubereitet'
        expect(page.locator('html')).to_have_attribute('lang', lang)
        page.close()
    # Capture the repository card separately from the four mobile screens.
    card = browser.new_page(viewport={'width': 1280, 'height': 640})
    template = Path('docs/social-preview.html').read_text()
    card.set_content(template.replace('<!-- logo -->', Path('datelabel.svg').read_text()))
    card.screenshot(path='dist/social-preview.png')
    browser.close()

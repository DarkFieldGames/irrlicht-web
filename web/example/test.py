#!/usr/bin/env python3
"""Check the built example in Chrome: it draws, and a key press turns the cube.

Needs `pip install playwright` and an installed Chrome.
"""
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

BUILD = Path(__file__).resolve().parent / "build"
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(BUILD)))
threading.Thread(target=server.serve_forever, daemon=True).start()

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(f"http://127.0.0.1:{server.server_address[1]}/")
    page.get_by_text("Turn the cube").wait_for(timeout=30000)
    pixels = "() => { const c = document.querySelector('canvas'); return Array.from(c.getContext('2d').getImageData(0, 0, c.width, c.height).data).join(); }"
    before = page.evaluate(pixels)
    assert len(set(before.split(","))) > 10, "the canvas is blank"
    page.wait_for_timeout(500)
    assert page.evaluate(pixels) == before, "the cube moved on its own"
    page.keyboard.press("ArrowRight", delay=100)
    page.wait_for_timeout(500)
    assert page.evaluate(pixels) != before, "the arrow key did nothing"
    assert page.evaluate("() => 'ball.wav' in Module.irrlichtSounds"), "no sound was started"
    page.screenshot(path=str(BUILD / "screenshot.png"))
    assert not errors, errors
    browser.close()
print("The example works.")

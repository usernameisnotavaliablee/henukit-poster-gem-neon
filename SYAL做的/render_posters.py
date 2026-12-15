#!/usr/bin/env python3
"""把 poster.html 里的三张海报导出成 PNG → output/posters/"""
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE / 'output' / 'posters'
OUT.mkdir(parents=True, exist_ok=True)
NAMES = {'p-vertical': '海报_竖版_1080x1920.png', 'p-cover': '公众号封面_2.35比1_1800x766.png', 'p-square': '方形图_1080x1080.png'}

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1900, 'height': 2000})
    pg.goto((HERE / 'poster.html').as_uri())
    pg.wait_for_function('window.POSTER_READY === true')
    for pid, name in NAMES.items():
        pg.locator('#' + pid).screenshot(path=str(OUT / name))
        print(OUT / name)
    b.close()

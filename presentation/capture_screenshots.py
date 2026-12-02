"""Capture the local UI for presentation; requires Playwright and a browser."""
import sys
import threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
from webserver.app import app

def main():
    output=ROOT/'docs'/'screenshots'; output.mkdir(parents=True,exist_ok=True)
    server=make_server('127.0.0.1',0,app); threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            edge=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
            browser=p.chromium.launch(headless=True,**({'executable_path':str(edge)} if edge.exists() else {}))
            page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
            page.goto(f'http://127.0.0.1:{server.server_port}/',wait_until='networkidle')
            page.screenshot(path=str(output/'workshop_desktop.png'))
            page.locator('.catalogue').scroll_into_view_if_needed()
            page.locator('.inline .value').first.click()
            page.screenshot(path=str(output/'workshop_inline_edit.png'))
            page.keyboard.press('Escape')
            page.set_viewport_size({'width':390,'height':844}); page.evaluate('window.scrollTo(0,0)')
            page.screenshot(path=str(output/'workshop_mobile.png'))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            browser.close()
    finally: server.shutdown()
    print('Captured desktop, inline editing and mobile screenshots.')
if __name__ == '__main__': main()

# playtest.py — play Sprout Valley end-to-end in headless Chrome via CDP.
# Run: PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 playtest.py
# Serves repo/game on 127.0.0.1:8323, plays the full loop (buy -> plant ->
# water -> harvest) until the 500-coin win screen, saves 4 JPEG screenshots
# to repo/screenshots/ for the make.fun dossier (<=256 KiB each).
#
# NOTE (v2): the game wilts a dry crop after 16s, and CDP round-trips on
# this VM are slow (~300ms each), so bulk actions go through single
# page.evaluate calls that click the real DOM elements (the game's own
# click handlers still run) — otherwise crops wilt before watering lands.
import sys, time, threading, http.server, functools, subprocess, os
from playwright.sync_api import sync_playwright

ROOT = "/home/hatch/workspace/makefun-bounties/best-gardening-game-20261201-2200/repo"
GAME = f"{ROOT}/game"
OUT = f"{ROOT}/screenshots"
CHROME = "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

os.makedirs(OUT, exist_ok=True)
_handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=GAME)
_srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8323), _handler)
threading.Thread(target=_srv.serve_forever, daemon=True).start()

import urllib.request
_prof = "/tmp/sv-chrome-profile"
subprocess.run(["rm", "-rf", _prof])
_log = open("/tmp/sv-chrome.log", "w")
chrome = subprocess.Popen([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
    "--remote-debugging-port=9223", f"--user-data-dir={_prof}",
    "--window-size=1280,900", "--hide-scrollbars", "--mute-audio", "about:blank"],
    stdout=_log, stderr=subprocess.STDOUT)
for _ in range(40):
    try:
        urllib.request.urlopen("http://127.0.0.1:9223/json/version", timeout=2)
        break
    except Exception:
        time.sleep(0.5)
else:
    print("CHROME CDP NEVER CAME UP"); print(open("/tmp/sv-chrome.log").read()[-2000:])
    raise SystemExit(1)

errors = []
def shot(pg, name):
    pg.screenshot(path=f"{OUT}/{name}", type="jpeg", quality=80)
    print("shot:", name, os.path.getsize(f"{OUT}/{name}"), "bytes")

SNAP = """() => {
  const q = s => document.querySelector(s);
  const plots = [...document.querySelectorAll('#garden-grid .plot')].map(el => ({
    cls: el.className,
    emoji: el.querySelector('.plot-emoji').textContent,
  }));
  return {
    coins: +q('#hud-coins').textContent,
    earned: +q('#hud-total-earned').textContent,
    water: +q('#hud-water').textContent,
    day: +q('#hud-day').textContent,
    winHidden: q('#screen-win').classList.contains('hidden'),
    plots,
  };
}"""

BULK = """(action) => {
  const plots = [...document.querySelectorAll('#garden-grid .plot')];
  const click = el => el.dispatchEvent(new MouseEvent('click', {bubbles: true}));
  if (action === 'clear_weeds') {
    plots.filter(p => p.classList.contains('weeded')).forEach(click);
  } else if (action === 'plant') {
    document.querySelector('#tool-seed').click();
    plots.filter(p => !p.querySelector('.plot-emoji').textContent
      && !p.classList.contains('weeded')).forEach(click);
  } else if (action === 'water') {
    document.querySelector('#btn-refill').click();
    plots.filter(p => p.querySelector('.plot-emoji').textContent
      && !p.classList.contains('ready')).forEach(p => {
        if (+document.querySelector('#hud-water').textContent <= 0)
          document.querySelector('#btn-refill').click();
        click(p);
      });
  } else if (action === 'harvest') {
    plots.filter(p => p.classList.contains('ready')).forEach(click);
  } else if (action === 'buy_carrot') {
    const btn = document.querySelector('.shop-item .btn-buy');
    if (btn && !btn.disabled) btn.click();
  }
  return true;
}"""

try:
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9223")
        ctx = b.contexts[0] if b.contexts else b.new_context(viewport={"width": 1280, "height": 900})
        pg = ctx.pages[0] if ctx.pages else ctx.new_page()
        pg.set_viewport_size({"width": 1280, "height": 900})
        pg.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.goto("http://127.0.0.1:8323/index.html", wait_until="networkidle")
        time.sleep(1)
        assert pg.locator("#btn-start-game").is_visible(), "start button missing"
        shot(pg, "1-start.jpg")
        pg.click("#btn-start-game")
        time.sleep(0.5)
        s = pg.evaluate(SNAP)
        assert len(s["plots"]) == 16, "16 plots expected"
        assert s["coins"] == 50, f"start coins should be 50, got {s['coins']}"

        round_no = 0
        grew_shot = False
        while True:
            s = pg.evaluate(SNAP)
            if s["earned"] >= 500:
                break
            round_no += 1
            assert round_no <= 8, "too many rounds without reaching 500"
            pg.evaluate(BULK, "clear_weeds")
            # buy carrot seeds for every empty plot we can afford
            s = pg.evaluate(SNAP)
            empty = sum(1 for pl in s["plots"] if not pl["emoji"] and "weeded" not in pl["cls"])
            for _ in range(empty):
                s = pg.evaluate(SNAP)
                if s["coins"] < 10: break
                pg.evaluate(BULK, "buy_carrot")
            pg.evaluate(BULK, "plant")
            pg.evaluate(BULK, "water")  # water IMMEDIATELY: dry crops wilt after 16s
            if not grew_shot:
                time.sleep(6)
                shot(pg, "2-growing.jpg")
                grew_shot = True
            # wait until at least one crop is ready (carrot: 16s grow)
            t0 = time.time()
            ready = False
            while time.time() - t0 < 40:
                s = pg.evaluate(SNAP)
                if any("ready" in pl["cls"] for pl in s["plots"]):
                    ready = True; break
                # keep crops watered while waiting (moisture lasts 24s)
                pg.evaluate(BULK, "water")
                time.sleep(1)
            print(f"round {round_no}: ready={ready} earned={s['earned']} coins={s['coins']} day={s['day']}")
            assert ready, "no crop became ready in 40s"
            if round_no == 1:
                shot(pg, "3-ready.jpg")
            pg.evaluate(BULK, "harvest")
            time.sleep(0.5)
            s = pg.evaluate(SNAP)
            print(f"round {round_no}: after harvest earned={s['earned']} coins={s['coins']}")
            assert s["earned"] > 0, "harvest earned nothing"
        s = pg.evaluate(SNAP)
        print("final earned:", s["earned"], "coins:", s["coins"], "day:", s["day"])
        assert s["earned"] >= 500, "did not reach 500 coins"
        time.sleep(0.8)
        s = pg.evaluate(SNAP)
        assert not s["winHidden"], "win screen not shown"
        shot(pg, "4-win.jpg")
        b.close()
finally:
    chrome.terminate()

print("JS errors:", errors if errors else "NONE")
if errors:
    raise SystemExit(1)
print("PLAYTEST PASSED — Sprout Valley wins at 500 coins.")

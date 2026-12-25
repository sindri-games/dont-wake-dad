"""Fits the page that Sindri exports to a phone: python3 tools/page.py <folder>

With the address it is going to have, it also gets a picture for whoever is sent
a link to it, and an icon for the home screen of a phone, where it runs without
a signal: python3 tools/page.py <folder> https://example.com/dont-wake-dad/"""
import json
import pathlib
import shutil
import sys

WEB = pathlib.Path(__file__).resolve().parents[1] / "web"
NAME = "Don't Wake Dad"
NIGHT = "#10123a"
SAYS = "It is almost Christmas and everybody is asleep, except one of you. Tiptoe through a dark house, shake the presents, and be back in bed before anybody knows."

# What is felt as well as heard, where a phone can shake: how long it does, and
# how long it does not, in milliseconds.
FELT = {
    "creak": [32], "squeak": [18, 40, 26], "rattle": [14, 70, 14, 70, 14, 70, 14], "hop": [14],
    "heart": [18, 110, 14], "dad-wakes": [90], "caught": [60, 60, 140], "nan-kiss": [14, 60, 14, 60, 14], "bzzt": [20, 30, 20, 30, 60],
}

HEAD = """  <meta name="description" content="@SAYS@">
  <meta name="theme-color" content="@NIGHT@">
  <meta name="mobile-web-app-capable" content="yes">
  <style>
    /* Which version it is matters to nobody who sneaks. */
    #sindri-build { display: none; }
    /* Nothing in it to scroll, select or pull down. */
    html, body { overflow: hidden; overscroll-behavior: none; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; background: @NIGHT@; }
  </style>
  <script>
    // Everything moves sixty times a second. A screen that is twice as fast would
    // only have every picture drawn twice, and a warm phone to show for it.
    {
      const ask = window.requestAnimationFrame.bind(window), drop = window.cancelAnimationFrame.bind(window), waiting = new Map();
      let shown = -Infinity, count = 0;
      window.requestAnimationFrame = (then) => {
        const id = ++count;
        const go = (now) => {
          if (now !== shown && now - shown < 9.5) return void waiting.set(id, ask(go));
          shown = now;
          waiting.delete(id);
          then(now);
        };
        waiting.set(id, ask(go));
        return id;
      };
      window.cancelAnimationFrame = (id) => { drop(waiting.get(id)); waiting.delete(id); };
    }

    // How many pixels are drawn for each one that a page counts in. A phone has
    // three or four, and nobody sees more than two of this house from where they
    // hold it. Where a frame still takes too long there are fewer.
    {
      const real = Object.getOwnPropertyDescriptor(window, "devicePixelRatio")?.get?.bind(window) ?? (() => 1);
      let most = Math.min(real(), 2, Math.max(1, Math.sqrt(3.2e6 / (innerWidth * innerHeight))));
      Object.defineProperty(window, "devicePixelRatio", { configurable: true, get: () => Math.min(real(), most) });
      // Where the browser counts real pixels by itself, the player asks for those.
      delete window.ResizeObserverEntry?.prototype.devicePixelContentBoxSize;

      let odd = false, times = [], last = 0, from = Infinity, before = 0;
      // The player measures again when its size changes, if only by a hair.
      const draw = (pixels) => {
        const { style } = document.querySelector("#sindri-canvas");
        most = pixels;
        odd = !odd;
        style.height = `${Math.round(parseFloat(style.height) || innerHeight) - (odd ? 0.25 : 0)}px`;
      };
      const watch = (now) => {
        const took = now - last;
        last = now;
        if (document.hidden || document.querySelector("#sindri-loading")) from = now + 4000;
        else if (now > from && took < 400) times.push(took);
        if (times.length >= 90) {
          const pace = times.sort((a, b) => a - b)[45];
          times = [];
          from = now + 1500;
          // It is not the pixels, then: have them back, and leave it at that.
          if (before && pace > before * 0.93) return void draw(most / 0.8);
          before = pace > 21 && most > 1 ? pace : 0;
          if (before) draw(Math.max(1, most * 0.8));
        }
        requestAnimationFrame(watch);
      };
      requestAnimationFrame(watch);
    }

    // The player cannot shake a phone, but it can be heard starting its sounds.
    // All that is left of a file by then is what was in it, so that is what they
    // are told apart by. Whoever turns the sound off wants none of it.
    if (navigator.vibrate) {
      const felt = @FELT@, shakes = new WeakMap();
      const { decodeAudioData } = BaseAudioContext.prototype, { start } = AudioBufferSourceNode.prototype;
      const wanted = () => {
        try { return JSON.parse(localStorage.getItem("sindri.house.save")).values.sound !== false; } catch { return true; }
      };
      BaseAudioContext.prototype.decodeAudioData = function (file, ...rest) {
        const bytes = new Uint8Array(file);
        let sum = bytes.length;
        for (let i = 0; i < bytes.length; i += 61) sum = (Math.imul(sum, 31) + bytes[i]) >>> 0;
        const sound = decodeAudioData.call(this, file, ...rest);
        if (felt[sum]) sound.then((heard) => shakes.set(heard, felt[sum]), () => {});
        return sound;
      };
      AudioBufferSourceNode.prototype.start = function (...when) {
        const shake = shakes.get(this.buffer);
        if (shake && wanted()) navigator.vibrate(shake);
        return start.apply(this, when);
      };
    }
  </script>
"""

OWN = """  <link rel="icon" href="icon-192.png">
  <link rel="apple-touch-icon" href="icon-192.png">
  <link rel="manifest" href="app.json">
  <meta property="og:type" content="website">
  <meta property="og:url" content="@AT@">
  <meta property="og:title" content="@NAME@">
  <meta property="og:description" content="@SAYS@">
  <meta property="og:image" content="@AT@cover.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Dad snores in his chair by the Christmas tree. A small boy with a rubber duck tiptoes past him.">
  <meta name="twitter:card" content="summary_large_image">
  <script>
    // Once everybody is there, all that took is kept: see web/offline.js.
    if ("serviceWorker" in navigator) {
      performance.setResourceTimingBufferSize(2000);
      navigator.serviceWorker.register("offline.js").catch(() => {});
      const look = setInterval(async () => {
        if (document.hidden || document.querySelector("#sindri-loading")) return;
        clearInterval(look);
        const { active, scope } = await navigator.serviceWorker.ready;
        const needed = performance.getEntriesByType("resource").map(({ name }) => name).filter((name) => name.startsWith(scope) && !name.endsWith("/offline.js"));
        active.postMessage([...new Set([...needed, scope])]);
      }, 4000);
    }
  </script>
"""


def felt(folder):
    """How to shake for each sound, by what is in its file: the same sum as in
    the page, which has to come out differently for every one of them."""
    sums = {}
    for file in folder.glob("assets/*/audio/*"):
        data = file.read_bytes()
        total = len(data)
        for byte in data[::61]:
            total = (total * 31 + byte) & 0xFFFFFFFF
        assert total not in sums, (file, sums[total])
        sums[total] = file.stem
    assert set(FELT) <= set(sums.values()), set(FELT) - set(sums.values())
    return {str(total): FELT[name] for total, name in sums.items() if name in FELT}


def app():
    """What a phone wants to know before it takes a page for an app."""
    icons = [{"src": f"icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png", "purpose": use} for size, use in ((192, "any"), (512, "any"), (512, "maskable"))]
    return {"name": NAME, "short_name": NAME, "description": SAYS, "start_url": "./", "scope": "./", "display": "fullscreen",
            "background_color": NIGHT, "theme_color": NIGHT, "categories": ["games"], "icons": icons}


def main():
    folder = pathlib.Path(sys.argv[1])
    at = sys.argv[2] if len(sys.argv) > 2 else None
    head = HEAD
    if at:
        assert at.startswith("https://") and at.endswith("/"), at
        head += OWN.replace("@AT@", at)
        for file in WEB.iterdir():
            shutil.copy(file, folder)
        (folder / "app.json").write_text(json.dumps(app(), indent=2))
    page = folder / "index.html"
    text = page.read_text()
    assert text.count("</head>") == 1 and SAYS not in text
    page.write_text(text.replace("</head>", head.replace("@SAYS@", SAYS).replace("@NAME@", NAME).replace("@NIGHT@", NIGHT).replace("@FELT@", json.dumps(felt(folder))) + "</head>"))


if __name__ == "__main__":
    main()

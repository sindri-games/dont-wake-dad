"""Fits the page that Sindri exports to a phone: python3 tools/page.py <folder>"""
import pathlib
import sys

SAYS = "It is almost Christmas and everybody is asleep, except one of you. Tiptoe through a dark house, shake the presents, and be back in bed before anybody knows."

HEAD = """  <meta name="description" content="@SAYS@">
  <meta name="theme-color" content="#10123a">
  <meta name="mobile-web-app-capable" content="yes">
  <style>
    /* Nothing in it to scroll, select or pull down. */
    html, body { overflow: hidden; overscroll-behavior: none; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; background: #10123a; }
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
  </script>
""".replace("@SAYS@", SAYS)


def main():
    page = pathlib.Path(sys.argv[1]) / "index.html"
    text = page.read_text()
    assert text.count("</head>") == 1 and HEAD not in text
    page.write_text(text.replace("</head>", HEAD + "</head>"))


if __name__ == "__main__":
    main()

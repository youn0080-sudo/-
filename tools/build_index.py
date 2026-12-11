#!/usr/bin/env python3
"""mini-apps/photo-press/index.html 을 GitHub Pages PWA 버전으로 변환한다.

추가하는 것:
- <head>: manifest, theme-color, apple-touch-icon, icon, 앱 메타태그, 설치 배너 CSS
- <body>: 상단 "📲 홈 화면에 앱 설치" 버튼 (beforeinstallprompt)
- 끝: 서비스 워커 등록
"""
import pathlib
import sys

SRC = pathlib.Path("mini-apps/photo-press/index.html")
DST = pathlib.Path("repos/photo-press/index.html")

HEAD_EXTRA = """<meta name="description" content="사진을 찍으면 글씨가 읽히는 선에서 최소 용량으로 줄여 보관하고, 여러 장을 한 번에 카톡으로 보냅니다.">
<meta name="theme-color" content="#0f766e">
<link rel="manifest" href="manifest.json">
<link rel="apple-touch-icon" href="icon-192.png">
<link rel="icon" type="image/png" href="icon-192.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="사진압축">
"""

CSS_EXTRA = """
  .install-bar {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-bottom: 12px;
  }
  .install-bar[hidden] { display: none; }
  .install-btn {
    width: 100%;
    border: 1.5px solid var(--accent);
    background: var(--accent-soft);
    color: var(--accent-soft-ink);
    font-family: inherit;
    font-size: 14px;
    font-weight: 800;
    padding: 12px 14px;
    border-radius: 14px;
    cursor: pointer;
    box-shadow: var(--shadow);
  }
  .install-btn:active { transform: scale(0.99); }
  .install-note {
    margin: 0;
    font-size: 12px;
    color: var(--ink-muted);
    text-align: center;
  }
  .install-note[hidden] { display: none; }
  @media (display-mode: standalone) {
    .install-bar { display: none !important; }
  }
"""

BODY_EXTRA = """  <div class="install-bar" id="installBar" hidden>
    <button type="button" class="install-btn" id="installBtn">📲 홈 화면에 앱 설치</button>
    <p class="install-note" id="installNote" hidden>브라우저 메뉴의 ‘앱 설치’ 또는 ‘홈 화면에 추가’로도 설치할 수 있어요.</p>
  </div>

"""

SCRIPT_EXTRA = """
<script>
/* ── PWA: 홈 화면 설치 + 오프라인 캐시 ───────────────────────────── */
(() => {
  const bar = document.getElementById('installBar');
  const btn = document.getElementById('installBtn');
  const note = document.getElementById('installNote');

  const isStandalone =
    (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) ||
    window.navigator.standalone === true;

  let deferredPrompt = null;

  function hideBar() {
    if (bar) bar.hidden = true;
  }

  if (bar) {
    if (isStandalone) {
      hideBar();
    } else {
      // 설치 프롬프트를 바로 못 받는 환경에서도 안내는 보여준다.
      bar.hidden = false;
      if (note) note.hidden = false;
      if (btn) btn.disabled = true;
      if (btn) btn.textContent = '📲 브라우저 메뉴에서 앱 설치';
    }
  }

  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredPrompt = e;
    if (!bar) return;
    bar.hidden = false;
    if (note) note.hidden = true;
    if (btn) {
      btn.disabled = false;
      btn.textContent = '📲 홈 화면에 앱 설치';
    }
  });

  if (btn) {
    btn.addEventListener('click', async () => {
      if (!deferredPrompt) return;
      btn.disabled = true;
      try {
        deferredPrompt.prompt();
        await deferredPrompt.userChoice;
      } catch (_) {}
      deferredPrompt = null;
      hideBar();
    });
  }

  window.addEventListener('appinstalled', () => {
    deferredPrompt = null;
    hideBar();
  });

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js').catch(() => {});
    });
  }
})();
</script>
"""


def main() -> int:
    html = SRC.read_text(encoding="utf-8")

    anchor_title = "<title>한입 사진 압축기</title>\n"
    if anchor_title not in html:
        print("title anchor not found", file=sys.stderr)
        return 1
    html = html.replace(anchor_title, anchor_title + HEAD_EXTRA, 1)

    if "\n</style>" not in html:
        print("style anchor not found", file=sys.stderr)
        return 1
    html = html.replace("\n</style>", CSS_EXTRA + "</style>", 1)

    if "  </header>\n" not in html:
        print("header anchor not found", file=sys.stderr)
        return 1
    html = html.replace("  </header>\n", "  </header>\n\n" + BODY_EXTRA, 1)

    if "</body>\n</html>" not in html:
        print("body anchor not found", file=sys.stderr)
        return 1
    html = html.replace("</body>\n</html>", SCRIPT_EXTRA.lstrip("\n") + "</body>\n</html>", 1)

    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text(html, encoding="utf-8")

    checks = {
        'manifest': 'rel="manifest" href="manifest.json"' in html,
        'theme-color': 'name="theme-color" content="#0f766e"' in html,
        'apple-touch-icon': 'rel="apple-touch-icon" href="icon-192.png"' in html,
        'icon': 'rel="icon" type="image/png" href="icon-192.png"' in html,
        'install-button': '📲 홈 화면에 앱 설치' in html,
        'sw-register': "serviceWorker.register('./sw.js')" in html,
        'beforeinstallprompt': 'beforeinstallprompt' in html,
    }
    for name, ok in checks.items():
        print(("OK   " if ok else "MISS ") + name)
    print("wrote", DST, len(html), "chars")
    return 0 if all(checks.values()) else 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Package a finished Carbon Arc report page as one self-contained file (an Artifact).

The report formats (Report, Brief, Light) are written as a folder: the page links `fonts.css`, its scripts and
the wordmark. Publishing needs one file. This does the packaging the same way on every run and every model,
instead of each run writing its own inlining code:

  - every `<script src>` on disk is inlined (a `</script>` inside it is escaped);
  - the link to `carbon-arc-report-v2/assets/fonts.css` becomes its faces as base64: Hanken Grotesk and DM Mono,
    plus Doto on a dark Report or Brief, never on a Light page (`<meta name="ca-format" content="light">`).
    A page with no fonts link gets the same faces added, so it never falls back to system sans;
  - every image (`<img src>`, CSS `url()`) on disk becomes a data URI.

Remote references are left alone for `verify_build.py` to report. A watchlist page is refused: its builder
already makes it self-contained. Nothing else on the page changes: no color, font choice or markup.

Usage: package_page.py <page.html> [<out.html>]      (writes over the page when no out file is given)
Then:  verify_build.py <out.html>
Exit 1 if a referenced file is missing.
"""
import base64, re, sys
from pathlib import Path

ASSETS = Path("carbon-arc-report-v2") / "assets"
LIGHT_MARK = re.compile(r"""<meta[^>]+name=['"]ca-format['"][^>]+content=['"]light['"]""", re.I)
MIME = {".woff2": "font/woff2", ".woff": "font/woff", ".svg": "image/svg+xml", ".png": "image/png",
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp"}
REMOTE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", re.I)       # http:, data:, //host, #anchor


def shipped_assets():
    """carbon-arc-report-v2/assets beside ca-core in a plugin, or in shared/ when run from the library."""
    here = Path(__file__).resolve()
    for p in (here.parents[2] / ASSETS, *(q / "shared" / ASSETS for q in here.parents)):
        if (p / "fonts.css").exists():
            return p
    raise FileNotFoundError("carbon-arc-report-v2/assets/fonts.css not found")


def data_uri(path):
    mime = MIME.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def font_style(light):
    assets = shipped_assets()
    rules = re.findall(r"@font-face\s*\{[^}]*\}", (assets / "fonts.css").read_text(encoding="utf-8"))
    keep = [r for r in rules if not (light and '"Doto"' in r)]
    keep = [re.sub(r"""url\((['"]?)([^)'"]+)\1\)""", lambda m: f"url({data_uri(assets / m.group(2))})", r) for r in keep]
    faces = "Hanken Grotesk, DM Mono" + ("" if light else ", Doto")
    return f"<style>/* {faces}: SIL OFL 1.1, carbon-arc-report-v2/assets */\n" + "\n".join(keep) + "\n</style>"


def package(page_path, out_path=None):
    page_path = Path(page_path)
    base = page_path.parent
    html = page_path.read_text(encoding="utf-8")
    if 'id="watchlist-data"' in html:
        raise SystemExit("ERROR  a watchlist page: build_watchlist.py already makes it self-contained; never repackage it")
    light = bool(LIGHT_MARK.search(html))
    missing, done = [], []

    def local(ref):
        p = (base / ref.split("?")[0].split("#")[0]).resolve()
        if not p.exists():
            missing.append(ref)
            return None
        return p

    # fonts: the fonts.css link becomes the format's faces; with no link, the faces are added
    style = font_style(light)
    link = re.compile(r"""<link[^>]+href=(['"])[^'"]*fonts\.css\1[^>]*>""", re.I)
    if link.search(html):
        html = link.sub(lambda m: style, html, count=1)
        html = link.sub("", html)
        done.append("fonts.css -> " + ("2 faces" if light else "3 faces"))
    elif "data:font/" not in html:
        html = html.replace("</head>", style + "\n</head>", 1)
        done.append("fonts added (" + ("2 faces" if light else "3 faces") + ")")

    def inline_script(m):
        ref = m.group(2)
        if REMOTE.match(ref):
            return m.group(0)
        p = local(ref)
        if p is None:
            return m.group(0)
        done.append("script " + ref)
        code = p.read_text(encoding="utf-8").replace("</script", "<\\/script")
        return "<script>\n" + code + "\n</script>"
    html = re.sub(r"""<script\b[^>]*\bsrc=(['"])([^'"]+)\1[^>]*>\s*</script>""", inline_script, html, flags=re.I)

    def inline_src(m):
        ref = m.group(3)
        if REMOTE.match(ref):
            return m.group(0)
        p = local(ref)
        if p is None:
            return m.group(0)
        done.append("image " + ref)
        return f"{m.group(1)}={m.group(2)}{data_uri(p)}{m.group(2)}"
    html = re.sub(r"""(<img\b[^>]*?\bsrc)=(['"])([^'"]+)\2""", inline_src, html, flags=re.I)

    def inline_url(m):
        ref = m.group(2)
        if REMOTE.match(ref):
            return m.group(0)
        p = local(ref)
        if p is None:
            return m.group(0)
        done.append("url " + ref)
        return f"url({data_uri(p)})"
    html = re.sub(r"""url\((['"]?)([^)'"]+\.(?:woff2?|svg|png|jpe?g|gif|webp))\1\)""", inline_url, html, flags=re.I)

    out = Path(out_path) if out_path else page_path
    out.write_text(html, encoding="utf-8")
    return out, done, missing, light


def main(argv):
    if not argv:
        print(__doc__.strip().split("\n\n")[-1])
        return 2
    out, done, missing, light = package(argv[0], argv[1] if len(argv) > 1 else None)
    print(f"{'Light' if light else 'Report/Brief'} page -> {out} ({len(out.read_bytes()) // 1024}KB)")
    for d in done:
        print("  inlined " + d)
    for m in missing:
        print(f"MISSING  {m}: not found next to the page; fix the path and run again")
    print("Next: verify_build.py " + str(out))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

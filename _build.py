#!/usr/bin/env python3
# _src/<언어>/<페이지>.md 를 <언어>/<페이지>.html 로 만든다. 마크다운은 쓰는 것만 처리한다
import html, re, pathlib

ROOT = pathlib.Path(__file__).parent
LANGS = [("ko", "한국어"), ("en", "English"), ("ja", "日本語")]
PAGES = ["privacy", "terms", "support"]
NAMES = {
    "ko": {"privacy": "개인정보 처리방침", "terms": "이용약관", "support": "도움말"},
    "en": {"privacy": "Privacy Policy", "terms": "Terms of Use", "support": "Support"},
    "ja": {"privacy": "プライバシーポリシー", "terms": "利用規約", "support": "サポート"},
}

CSS = """
:root{color-scheme:light dark;--fg:#222;--sub:#666;--line:#e4e4e4;--bg:#fff;--link:#2a7a3b}
@media(prefers-color-scheme:dark){:root{--fg:#eee;--sub:#aaa;--line:#333;--bg:#151515;--link:#7fd28f}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.7 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Hiragino Sans",sans-serif}
main{max-width:720px;margin:0 auto;padding:24px 20px 64px}
nav{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:14px;color:var(--sub);border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:8px}
nav a{color:var(--sub)} nav a[aria-current]{color:var(--fg);font-weight:600;text-decoration:none}
h1{font-size:26px;line-height:1.3;margin:28px 0 8px} h2{font-size:19px;margin:32px 0 8px}
a{color:var(--link);word-break:break-all}
table{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0}
th,td{border:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}
th{background:color-mix(in srgb,var(--line) 40%,transparent)}
ul{padding-left:20px} li{margin:4px 0}
:lang(ko) main{word-break:keep-all;overflow-wrap:anywhere}
"""

def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(https?://[^\s<]+)", r'<a href="\1">\1</a>', s)
    s = re.sub(r"([\w.+-]+@[\w-]+\.[\w.]+)", r'<a href="mailto:\1">\1</a>', s)
    return s

def md(text):
    out, para, lines = [], [], text.strip().split("\n")
    def flush():
        if para: out.append("<p>" + "<br>".join(inline(x) for x in para) + "</p>"); para.clear()
    i = 0
    while i < len(lines):
        l = lines[i].rstrip()
        if not l: flush(); i += 1; continue
        m = re.match(r"(#{1,3}) (.*)", l)
        if m:
            flush(); n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); i += 1; continue
        if l.startswith("- "):
            flush(); items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append("<li>" + inline(lines[i][2:]) + "</li>"); i += 1
            out.append("<ul>" + "".join(items) + "</ul>"); continue
        if l.startswith("|"):
            flush(); rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]
            t = "<tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f"<table>{t}</table>"); continue
        para.append(l); i += 1
    flush()
    return "\n".join(out)

def page(lang, body, title, nav):
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head>
<body><main>{nav}
{body}
</main></body></html>
"""

def nav_for(lang, cur):
    a = [f'<a href="../{lang}/{p}.html"{" aria-current=page" if p == cur else ""}>{NAMES[lang][p]}</a>' for p in PAGES]
    b = [f'<a href="../{l}/{cur}.html"{" aria-current=page" if l == lang else ""}>{n}</a>' for l, n in LANGS]
    return "<nav>" + " ".join(a) + '<span style="flex:1"></span>' + " ".join(b) + "</nav>"

for lang, _ in LANGS:
    (ROOT / lang).mkdir(exist_ok=True)
    for p in PAGES:
        src = (ROOT / "_src" / lang / f"{p}.md").read_text()
        (ROOT / lang / f"{p}.html").write_text(page(lang, md(src), NAMES[lang][p], nav_for(lang, p)))

links = "".join(
    f"<h2>{n}</h2><ul>" + "".join(f'<li><a href="{l}/{p}.html">{NAMES[l][p]}</a></li>' for p in PAGES) + "</ul>"
    for l, n in LANGS)
(ROOT / "index.html").write_text(page("en", links, "Support", ""))
(ROOT / ".nojekyll").write_text("")
print("built")

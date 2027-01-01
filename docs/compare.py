#!/usr/bin/env python3
"""Draw docs/compare.en.png and docs/compare.png (Japanese): v3 beside this version,
same made-up sample. Needs Chromium and the Noto CJK fonts.

  python3 docs/compare.py
"""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NEW = json.loads((ROOT / "palette.json").read_text())
V3 = json.loads(json.dumps(NEW))
V3["gray"].update(dim="#75777a", muted="#969896")
V3["diff"].update(add_strong="#24561a", delete_strong="#762022")
ENGLISH = {
    "v3（前の版）": "v3 (previous)", "新しい版": "This version",
    "状態": "States", "コード": "Code", "差分": "Diff", "補足の文字": "Secondary text",
    "あなたの番": "Your turn", "重大エラー": "Critical error", "進行中": "In progress",
    "待機": "Waiting", "完了": "Done", "：定義なし": ": not defined",
    "注文を3回まで送る": "Send up to 3 times", "回": "times",
    "補足の文字（地の上）": "On the background", "補足の文字（選択中）": "On a selection",
    "端末8番の補足文字": "Terminal color 8",
}
STATES = [  # label, v3 color (None: v3 had no such state), new mark, new state color
    ("あなたの番", "#ff5c62", "●", "amber"),
    ("重大エラー", None, "▲", "red"),
    ("進行中", "#f0c674", "◐", None),
    ("待機", "#b5bd68", "○", None),
    ("Merged", "#b294bb", "◆", None),
    ("完了", "#8abeb7", "✓", None),
]
CODE = """{muted:# 注文を3回まで送る}
{keyword:def} {function:send}({variable:order}: {type:Order}):
  {variable:url} = {string:"/orders"}
  {keyword:for} {variable:i} {keyword:in} {function:range}({number:3}):
    {variable:r} = {function:post}({variable:url})
    {keyword:if} {variable:r}.ok: {keyword:return} {number:True}"""


def mix(a, b, t):
    a, b = ([int(x[i:i + 2], 16) for i in (1, 3, 5)] for x in (a, b))
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(a, b))


def column(p, title, v3):
    g, d = p["gray"], p["diff"]
    colors = {**g, **p["code"]}

    def paint(text):
        return re.sub(r"\{(\w+):([^}]*)\}",
                      lambda m: f'<span style="color:{colors[m[1]]}">{m[2]}</span>', text)

    states = ""
    for label, old, mark, state in STATES:
        color = old if v3 else p["state"].get(state)
        if color:
            sign = "●" if v3 else mark
            fade = ' style="opacity:.15"' if v3 and label == "完了" else ""  # as v3 drew it
            states += (f'<p{fade}><b class=pill style="background:{mix(color, g["ground"], .22)}">'
                       f'<i style="color:{color}">{sign}</i> {label}</b></p>')
        elif v3:
            states += f'<p class=none>{label}：定義なし</p>'
        else:
            states += f'<p style="color:{g["muted"]}"><i>{mark}</i> {label}</p>'
    diff = "".join(f'<div style="background:{bg}">{paint(t)}</div>' for bg, t in (
        ("none", "  {function:send}({variable:order})"),
        (d["delete"], f'- {{variable:n}} = <u style="background:{d["delete_strong"]}">{{number:3}} {{muted:# 回}}</u>'),
        (d["add"], f'+ {{variable:n}} = <u style="background:{d["add_strong"]}">{{number:5}} {{muted:# 回}}</u>')))
    rows = "".join(f'<div style="{s}">{t}</div>' for s, t in (
        ("", f'<span style="color:{g["muted"]}">補足の文字（地の上）</span>'),
        (f'background:{g["selection"]}', f'<span style="color:{g["muted"]}">補足の文字（選択中）</span>'),
        ("", f'<span style="color:{"#4c4c4c" if v3 else g["muted"]}">端末8番の補足文字</span>')))
    return (f'<section style="background:{g["ground"]};color:{g["text"]}"><h1>{title}</h1>'
            f'<h2>状態</h2>{states}<h2>コード</h2><pre>{paint(CODE)}</pre>'
            f'<h2>差分</h2><pre>{diff}</pre><h2>補足の文字</h2><pre>{rows}</pre></section>')


CSS = """*{margin:0;box-sizing:border-box}body{display:flex;gap:8px;background:#000;width:1280px;
font:30px/1.5 'Noto Sans CJK JP',sans-serif}section{flex:1;padding:28px 24px;min-width:0}
h1{font-size:40px;color:#fff}h2{font-size:26px;color:#c5c8c6;margin:26px 0 8px;
border-bottom:2px solid #4e5052}p{margin:8px 0}i{font-style:normal;display:inline-block;width:36px}
.none{color:#c5c8c6;outline:2px dashed #75777a;padding:0 12px;width:max-content}
.pill{color:#fff;border-radius:30px;padding:3px 20px 3px 12px}pre{font:29px/1.5 'Noto Sans Mono CJK JP',
monospace}u{text-decoration:none}pre div{padding:2px 6px}"""
HEIGHT = 1270


def draw(name, translate):
    def say(text):
        for ja in sorted(ENGLISH, key=len, reverse=True) if translate else ():
            text = text.replace(ja, ENGLISH[ja])
        return text

    body = say(column(V3, "v3（前の版）", True) + column(NEW, "新しい版", False))
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp, "compare.html")
        page.write_text(f"<meta charset=utf-8><style>{CSS}</style>{body}", encoding="utf-8")
        browser = next(filter(None, map(shutil.which, (
            "chromium", "google-chrome-stable", "google-chrome"))))
        subprocess.run([browser, "--headless", "--hide-scrollbars",
                        f"--user-data-dir={tmp}/profile", f"--window-size=1280,{HEIGHT}",
                        f"--screenshot={ROOT / 'docs' / name}", page.as_uri()],
                       check=True, stderr=subprocess.DEVNULL)


draw("compare.en.png", True)
draw("compare.png", False)

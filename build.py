#!/usr/bin/env python3
"""Generate every theme from palette.json (standard library only).

  python3 build.py           write the theme files
  python3 build.py --check   check contrast, color rules and drift; write nothing
"""
import itertools
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P = json.loads((ROOT / "palette.json").read_text(encoding="utf-8"))
G, S, PILL, C, D, A = (P[k] for k in ("gray", "state", "pill", "code", "diff", "ansi"))
NOTE = "Generated from palette.json by build.py. Do not edit."


# --- color math -------------------------------------------------------------
def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def linear(h):
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
            for c in (v / 255 for v in rgb(h))]


def contrast(a, b):
    """WCAG 2 contrast ratio."""
    x, y = (sum(w * v for w, v in zip((.2126, .7152, .0722), linear(h))) for h in (a, b))
    return (max(x, y) + .05) / (min(x, y) + .05)


def oklab(h):
    r, g, b = linear(h)
    l = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3)
    m = (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    s = (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    return (.2104542553 * l + .7936177850 * m - .0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + .4505937099 * s,
            .0259040371 * l + .7827717662 * m - .8086757660 * s)


def chroma(h):
    return math.hypot(*oklab(h)[1:])


def mix(over, base, ratio):
    return "#" + "".join(f"{round(a * ratio + b * (1 - ratio)):02x}"
                         for a, b in zip(rgb(over), rgb(base)))


H1 = mix(C["keyword"], G["ground"], .22)
H2 = mix(C["function"], G["ground"], .14)

LEVELS = (0, 95, 135, 175, 215, 255)
XTERM = {16 + i: "#%02x%02x%02x" % c for i, c in enumerate(itertools.product(LEVELS, repeat=3))}
XTERM.update({232 + i: "#" + f"{8 + 10 * i:02x}" * 3 for i in range(24)})


def xterm(h):
    return min(XTERM, key=lambda n: math.dist(oklab(XTERM[n]), oklab(h)))


# --- terminal ---------------------------------------------------------------
NORMAL = [A["black"], A["red"], C["string"], S["amber"],
          C["function"], C["keyword"], C["variable"], G["white"]]
ANSI = NORMAL + [G["muted"]] + NORMAL[1:]
ANSI_NAMES = "black red green yellow blue magenta cyan white".split()


def ghostty():
    rows = [f"# {NOTE}"]
    rows += [f"palette = {i}={c}" for i, c in enumerate(ANSI)]
    rows += [f"background = {G['ground']}", f"foreground = {G['text']}",
             f"cursor-color = {G['focus']}", f"cursor-text = {G['ground']}",
             f"selection-background = {G['selection']}", f"selection-foreground = {G['white']}"]
    return "\n".join(rows) + "\n"


# --- Orca -------------------------------------------------------------------
def dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def orca_terminal():
    t = {"background": G["ground"], "foreground": G["text"],
         "cursor": G["focus"], "cursorAccent": G["ground"],
         "selectionBackground": G["selection"], "selectionForeground": G["white"]}
    for i, c in enumerate(ANSI):
        n = ANSI_NAMES[i % 8]
        t[n if i < 8 else "bright" + n.capitalize()] = c
    return dump({"schemaVersion": 1, "mode": "dark", "terminal": t})


ORCA = {
    "ground": "background editor-surface primary-foreground sidebar-primary-foreground "
              "tab-active theme-accent-foreground",
    "surface": "card popover secondary muted sidebar worktree-sidebar tab-bar tab-inactive "
               "chat-user-message chat-inline-code chat-code-block host-badge",
    "selection": "accent sidebar-accent worktree-sidebar-accent worktree-sidebar-active "
                 "editor-selection chat-selection",
    "border": "border floating-border menu-separator sidebar-border worktree-sidebar-border "
              "worktree-sidebar-section-divider split-divider chat-inline-code-border chart-5",
    "rule": "input chart-4",
    "dim": "split-divider-hover worktree-sidebar-active-border chart-3",
    "muted": "muted-foreground tab-inactive-foreground chat-muted-foreground "
             "host-badge-foreground git-decoration-ignored chart-2",
    "text": "foreground card-foreground popover-foreground secondary-foreground "
            "sidebar-foreground worktree-sidebar-foreground primary sidebar-primary chart-1 "
            "git-decoration-added git-decoration-modified git-decoration-deleted "
            "git-decoration-renamed git-decoration-untracked git-decoration-copied "
            "diff-added diff-removed",
    "white": "accent-foreground sidebar-accent-foreground worktree-sidebar-accent-foreground "
             "tab-active-foreground chat-bold-foreground chat-selection-foreground",
    "focus": "ring sidebar-ring worktree-sidebar-ring tab-active-indicator",
}

SCOPES = [
    ("comment, punctuation.definition.comment", G["muted"], None),
    ("keyword, storage, keyword.control, meta.preprocessor", C["keyword"], None),
    ("keyword.operator, punctuation", G["text"], None),
    ("string, string.regexp", C["string"], None),
    ("entity.name.function, support.function, meta.function-call", C["function"], None),
    ("constant, constant.numeric, constant.language", C["number"], None),
    ("entity.name.type, entity.name.class, entity.name.tag, support.type, support.class, "
     "storage.type.primitive", C["type"], None),
    ("variable, variable.parameter", C["variable"], None),
    ("markup.heading, entity.name.section", G["white"], "bold"),
    ("markup.inline.raw", C["type"], None),
    ("markup.underline.link", G["muted"], "underline"),
    ("markup.bold", G["white"], "bold"),
    ("markup.italic", G["text"], "italic"),
    ("markup.inserted, markup.deleted, markup.changed", G["text"], None),
    ("invalid", S["red"], "underline"),
]


def orca_theme():
    t = {f"--{n}": G[c] for c, names in ORCA.items() for n in names.split()}
    t["--text-link"] = t["--chat-inline-code-foreground"] = C["type"]
    for ours, theirs in (("add", "added"), ("delete", "removed")):
        t[f"--diff-{theirs}-background"] = D[ours]
        t[f"--diff-{theirs}-gutter"] = D[ours]
        t[f"--diff-{theirs}-emphasis"] = D[ours + "_strong"]
    tokens = [{"scope": s.split(", "),
               "settings": {"foreground": c, **({"fontStyle": f} if f else {})}}
              for s, c, f in SCOPES]
    return dump({"schemaVersion": 1, "base": "dark", "tokens": t, "tokenColors": tokens})


# --- Vim / Neovim -----------------------------------------------------------
g, c, s, d = G, C, S, D
# groups: (fg, bg, style, underline color)
VIM = {
    "Normal": (g["text"], g["ground"]),
    "NormalFloat Pmenu StatusLineNC TabLine TabLineFill ColorColumn": (g["text"], g["surface"]),
    "CursorLine CursorColumn": (None, g["surface"]),
    "StatusLine StatusLineTerm TabLineSel": (g["white"], g["selection"], "bold"),
    "StatusLineTermNC": (g["text"], g["surface"]),
    "PmenuSel WildMenu QuickFixLine": (g["white"], g["selection"], "bold"),
    "PmenuSbar": (None, g["surface"]),
    "PmenuThumb": (None, g["dim"]),
    "PmenuKind PmenuExtra": (g["muted"], g["surface"]),
    "PmenuMatch": (g["white"], g["surface"], "bold"),
    "PmenuMatchSel": (g["white"], g["selection"], "bold,underline"),
    "Visual VisualNOS": (None, g["selection"]),
    "Search": (g["white"], g["selection"], "underline"),
    "IncSearch CurSearch": (g["ground"], g["focus"], "bold"),
    "MatchParen": (g["white"], g["selection"], "bold"),
    "Cursor lCursor TermCursor": (g["ground"], g["focus"]),
    "LineNr SignColumn FoldColumn Comment Conceal": (g["muted"], None),
    "CursorLineNr": (g["white"], g["surface"], "bold"),
    "Folded": (g["muted"], g["surface"]),
    "VertSplit WinSeparator": (g["rule"], None),
    "NonText SpecialKey Whitespace EndOfBuffer": (g["dim"], None),
    "Directory": (g["text"], None, "bold"),
    "Title": (g["white"], None, "bold"),
    "ModeMsg MoreMsg": (g["text"], None, "bold"),
    # The editor is waiting for the user, or has failed.
    "Question WarningMsg": (s["amber"], None),
    "ErrorMsg Error": (s["red"], None, "bold"),
    "SpellBad SpellCap SpellLocal SpellRare": (None, None, "undercurl", g["muted"]),
    "Statement PreProc": (c["keyword"], None),
    "String Character": (c["string"], None),
    "Function": (c["function"], None),
    "Constant Number Boolean Float SpecialChar": (c["number"], None),
    "Type Special Tag": (c["type"], None),
    "Identifier": (c["variable"], None),
    "Operator Delimiter": (g["text"], None),
    "Underlined": (g["muted"], None, "underline"),
    "Todo": (g["white"], None, "bold"),
    "Ignore": (g["muted"], None),
    "DiffAdd": (None, d["add"]),
    "DiffDelete": (g["muted"], d["delete"]),
    "DiffChange": (None, g["surface"]),
    "DiffText": (None, g["selection"], "bold,underline"),
    "Added Changed Removed": (g["text"], None),
    "ToolbarLine ToolbarButton": (g["text"], g["surface"]),
    "diffAdded": (g["text"], d["add"]),
    "diffRemoved": (g["text"], d["delete"]),
    "diffChanged": (g["text"], g["surface"]),
    "diffFile diffIndexLine diffLine diffSubname": (g["muted"], None),
    "markdownH1": (g["white"], H1, "bold"),
    "markdownH2": (g["white"], H2, "bold"),
    "markdownH3 markdownH4 markdownH5 markdownH6": (g["white"], None, "bold"),
    "markdownCode markdownCodeBlock": (c["type"], g["surface"]),
    "markdownUrl": (g["muted"], None, "underline"),
}
NVIM = {
    "FloatBorder": (g["dim"], g["surface"]),
    "FloatTitle": (g["white"], g["surface"], "bold"),
    "DiffTextAdd": (None, d["add_strong"]),
    "WinBar": (g["white"], g["surface"], "bold"),
    "WinBarNC": (g["text"], g["surface"]),
    "OkMsg": (g["text"], None),
    "GitSignsAdd GitSignsChange GitSignsDelete": (g["muted"], None),
    "DiagnosticError": (s["red"], None),
    "DiagnosticWarn": (s["amber"], None),
    "DiagnosticInfo DiagnosticHint DiagnosticOk DiagnosticUnnecessary DiagnosticDeprecated":
        (g["muted"], None),
    "DiagnosticUnderlineError": (None, None, "undercurl", s["red"]),
    "DiagnosticUnderlineWarn": (None, None, "undercurl", s["amber"]),
    "DiagnosticUnderlineInfo DiagnosticUnderlineHint DiagnosticUnderlineOk":
        (None, None, "underdotted", g["muted"]),
    "LspReferenceText LspReferenceRead LspReferenceWrite": (None, g["selection"]),
    "LspInlayHint LspCodeLens": (g["muted"], g["surface"]),
    "@variable @variable.parameter": (c["variable"], None),
    "@property @variable.member @punctuation": (g["text"], None),
    "@constructor": (c["type"], None),
    "@markup.heading": (g["white"], None, "bold"),
    "@markup.heading.1": (g["white"], H1, "bold"),
    "@markup.heading.2": (g["white"], H2, "bold"),
    "@markup.raw": (c["type"], g["surface"]),
    "@markup.link.url": (g["muted"], None, "underline"),
    "@markup.link": (g["text"], None, "underline"),
    "@diff.plus": (g["text"], d["add"]),
    "@diff.minus": (g["text"], d["delete"]),
    "@diff.delta": (g["text"], g["surface"]),
}
# The only groups that may use a state color.
STATE_GROUPS = {
    "amber": {"Question", "WarningMsg", "DiagnosticWarn", "DiagnosticUnderlineWarn"},
    "red": {"ErrorMsg", "Error", "DiagnosticError", "DiagnosticUnderlineError"},
}
GUI_ONLY = {"undercurl": "underline", "underdotted": "underline"}


def highlights(table):
    for names, spec in table.items():
        fg, bg, style, sp = (*spec, None, None, None)[:4]
        for name in names.split():
            yield name, fg, bg, style or "NONE", sp


def hi(row, indent=""):
    name, fg, bg, style, sp = row
    cterm = ",".join(GUI_ONLY.get(x, x) for x in style.split(","))
    return (f"{indent}hi {name} guifg={fg or 'NONE'} guibg={bg or 'NONE'} guisp={sp or 'NONE'} "
            f"gui={style} ctermfg={xterm(fg) if fg else 'NONE'} "
            f"ctermbg={xterm(bg) if bg else 'NONE'} cterm={cterm}")


def vim():
    rows = [f'" {NOTE}', "set background=dark", "hi clear",
            "if exists('syntax_on')", "  syntax reset", "endif",
            "let g:colors_name = 'darkboard'", ""]
    rows += [hi(r) for r in highlights(VIM)]
    rows += ["", "if has('nvim')"]
    rows += [hi(r, "  ") for r in highlights(NVIM)]
    rows += [f"  let g:terminal_color_{i} = '{x}'" for i, x in enumerate(ANSI)]
    rows += ["else", "  let g:terminal_ansi_colors = [" +
             ", ".join(f"'{x}'" for x in ANSI) + "]", "endif"]
    return "\n".join(rows) + "\n"


# --- checks -----------------------------------------------------------------
def check():
    bad, count, lowest = [], 0, {4.5: (99, ""), 3: (99, "")}

    def need(label, fg, bg, ratio):
        nonlocal count
        count += 1
        r = contrast(fg, bg)
        lowest[ratio] = min(lowest[ratio], (r, label))
        if r < ratio:
            bad.append(f"contrast {r:.2f} < {ratio}: {label}")

    bgs = {k: G[k] for k in ("ground", "surface", "selection")} | {f"diff {k}": v for k, v in D.items()}
    texts = {k: G[k] for k in ("muted", "text", "white")} | C
    for (tn, t), (bn, b) in itertools.product(texts.items(), bgs.items()):
        need(f"{tn} on {bn}", t, b, 4.5)
    for n, b in {**{f"pill {k}": v for k, v in PILL.items()}, "h1": H1, "h2": H2}.items():
        need(f"white on {n}", G["white"], b, 4.5)
    for n, x in S.items():
        need(f"{n} mark on its pill", x, PILL[n], 3)
        need(f"{n} mark on selection", x, G["selection"], 3)
        for b in ("ground", "surface"):
            need(f"{n} text on {b}", x, G[b], 4.5)
    for b in ("ground", "surface", "selection"):
        need(f"dim symbol on {b}", G["dim"], G[b], 3)
    for i, x in enumerate(ANSI):
        if i:  # 0 is conventionally a background
            need(f"ansi {i} on ground", x, G["ground"], 4.5)

    # Real pairs in the editor theme, not only palette pairs.
    symbols = set("NonText SpecialKey Whitespace EndOfBuffer FloatBorder".split())
    rules = {"VertSplit", "WinSeparator"}
    for name, fg, bg, _, sp in itertools.chain(highlights(VIM), highlights(NVIM)):
        if fg and name not in rules:
            need(f"vim {name}", fg, bg or G["ground"], 3 if name in symbols else 4.5)
        for state, hexa in S.items():
            if hexa in (fg, bg, sp) and name not in STATE_GROUPS[state]:
                bad.append(f"state color {state} leaks into {name}")
    tokens = json.loads(orca_theme())["tokens"]
    for name, value in tokens.items():
        if value in S.values():
            bad.append(f"state color leaks into Orca {name}")
        base = name[:-len("-foreground")]
        if name.endswith("-foreground") and base in tokens:
            need(f"orca {name}", value, tokens[base], 4.5)

    for n, x in G.items():
        if chroma(x) > .006:
            bad.append(f"gray {n} is tinted")
    for n, x in C.items():
        if abs(oklab(x)[0] - .78) > .03 or abs(chroma(x) - .09) > .015:
            bad.append(f"code {n} is not L .78 / C .09")
        if chroma(x) >= min(map(chroma, S.values())):
            bad.append(f"code {n} is more vivid than a state color")

    for path, want in outputs().items():
        f = ROOT / path
        if not f.exists() or f.read_text(encoding="utf-8") != want:
            bad.append(f"drift: {path} (run python3 build.py)")
    for f in (ROOT / "orca").glob("*"), (ROOT / "ghostty").glob("*"), (ROOT / "colors").glob("*"):
        bad += [f"not generated: {x.relative_to(ROOT)}" for x in f
                if str(x.relative_to(ROOT)) not in outputs()]
    for r, (v, label) in lowest.items():
        print(f"lowest of the {r}:1 pairs: {v:.2f} ({label})")
    print("\n".join(bad) if bad else f"ok: {count} contrast pairs, {len(outputs())} files in sync")
    return bool(bad)


def outputs():
    return {"colors/darkboard.vim": vim(), "ghostty/darkboard": ghostty(),
            "orca/theme.json": orca_theme(), "orca/terminal.json": orca_terminal()}


def main():
    for value in re.findall(r'"(#.*?)"', json.dumps(P)):
        if not re.fullmatch(r"#[0-9a-f]{6}", value):
            sys.exit(f"palette.json: bad color {value}")
    if sys.argv[1:] == ["--check"]:
        sys.exit(check())
    if sys.argv[1:]:
        sys.exit(__doc__)
    for path, text in outputs().items():
        (ROOT / path).parent.mkdir(exist_ok=True)
        (ROOT / path).write_text(text, encoding="utf-8")
        print("wrote", path)


if __name__ == "__main__":
    main()

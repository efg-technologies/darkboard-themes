# Darkboard: a dark theme that stays gray until you are needed

[日本語](README.ja.md)

Darkboard is a dark color theme for **VS Code, Vim, Neovim, iTerm2, tmux, btop, Ghostty and Orca**. It is for people who keep many editors, terminals and coding agents open: the screen stays gray, and amber or red shows up only where you have to act.

![VS Code in Darkboard. The interface is gray; a file with an error is red and a file with a warning is amber](docs/vscode.png)

Install for: [VS Code](#install-for-vs-code) · [Vim and Neovim](#install-for-vim-and-neovim) · [iTerm2](#install-for-iterm2) · [tmux](#install-for-tmux) · [btop](#install-for-btop) · [Ghostty](#install-for-ghostty) · [Orca](#install-for-orca)

## What the colors mean

| State | Color | Example mark |
|---|---|---|
| Your turn: a reply, an approval or a check is waiting for you | Amber `#f0c674` | ● and text |
| Critical error, or an action that cannot be undone | Red `#ff5c62` | ▲ and text |
| In progress, waiting, merged, done | Gray `#a6a8aa` | ◐ ○ ◆ ✓ and text |

In editors, errors are red, warnings are amber, and info and hints are gray. In tmux, a window that rings the bell turns amber. Added and modified files stay gray, because they are not a problem.

![The same sample in two versions. On the left, v3 colors almost every state. On the right, this version colors only "Your turn" and "Critical error"](docs/compare.en.png)

The left side is the previous version (v3), the right side is this one, and the data is made up. In v3, your turn was red, in progress yellow, waiting green, merged purple, and done teal at 15% opacity. It had no color for critical errors.

## Principles

1. Normal is gray. Green is never used to say that nothing is wrong.
2. Vivid color is only for what needs a person, never for decoration or branding.
3. One color, one meaning.
4. Color is never the only signal. Shape, text and position also tell things apart.
5. Quiet does not mean hidden. Text keeps a contrast of at least 4.5:1, and symbols at least 3:1.
6. Code colors are calmer than state colors, and share one lightness and one chroma.
7. The palette has one source. Every theme is generated from it.

## Install for VS Code

Darkboard is not on the Marketplace yet, so install it from a clone. This works in VS Code 1.90 and later.

1. Clone the repository to a place where it can stay. VS Code reads the theme from this folder.

   ```sh
   git clone https://github.com/efg-technologies/darkboard-themes.git
   ```

2. Open the Command Palette and run **Developer: Install Extension from Location...**, then choose the `darkboard-themes` folder.
3. Run **Preferences: Color Theme** and choose **Darkboard**.

To update, run `git pull` in the folder and restart VS Code.

## Install for Vim and Neovim

Load the repository as a plugin. With vim-plug:

```vim
Plug 'efg-technologies/darkboard-themes'

set termguicolors
colorscheme darkboard
```

To install by hand, copy `colors/darkboard.vim` to `~/.vim/colors/` or `~/.config/nvim/colors/`.

## Install for iTerm2

> **Note:** The preset's format and color values are checked, but nobody has opened it in iTerm2 yet. If something looks wrong, please open an issue.

1. Download [`Darkboard.itermcolors`](https://raw.githubusercontent.com/efg-technologies/darkboard-themes/main/iterm2/Darkboard.itermcolors).
2. In iTerm2, open **Settings > Profiles > Colors**.
3. Under **Color Presets...**, choose **Import...** and select the file.
4. Choose **Darkboard** from the same menu.

## Install for tmux

No plugin manager is needed. Clone the repository:

```sh
git clone https://github.com/efg-technologies/darkboard-themes.git ~/.tmux/darkboard-themes
```

Add one line to `~/.tmux.conf`:

```tmux
source-file ~/.tmux/darkboard-themes/tmux/darkboard.conf
```

Then run `tmux source-file ~/.tmux.conf`. Only colors change; your status line text and key bindings stay as they are.

The bell marks a window with amber and `!`. If you turn on `monitor-activity`, any new output also marks a window with amber and `#`, so use it only for windows where output means you should look.

## Install for btop

Checked with btop 1.4.8 on Linux.

![btop showing the same data twice. On the left, the btop default uses green, yellow, red and blue. On the right, Darkboard is gray, and only the busy CPU is amber](docs/btop.en.png)

The CPU, temperature and memory values in the picture are made up.

1. Copy the theme:

   ```sh
   git clone https://github.com/efg-technologies/darkboard-themes.git
   mkdir -p ~/.config/btop/themes
   cp darkboard-themes/btop/darkboard.theme ~/.config/btop/themes/
   ```

2. Choose it by changing this line in `~/.config/btop/btop.conf`. If the file does not exist yet, start btop once and quit with `q`.

   ```
   color_theme = "darkboard"
   ```

3. If btop is already running, press `Ctrl+R` to read the file again. Do this before you quit, or btop may write its old settings back. View changes that you have not saved, such as sorting, return to the values in the file.

To go back, set `color_theme = "Default"` and press `Ctrl+R`.

CPU, processes, temperature and used memory stay gray up to 50% and turn amber toward their limit. **Nothing turns red, not even a critical value**; [Limits](#limits) explains why.

## Install for Ghostty

Copy `ghostty/darkboard` to `~/.config/ghostty/themes/` and add this line to your Ghostty config:

```
theme = darkboard
```

## Install for Orca

Orca 1.4.328 or later is required.

```sh
orca plugin system on
orca plugin install efg-technologies/darkboard-themes
```

Then, in the appearance settings, choose Darkboard as the dark theme for both the interface and the terminal.

## Palette and measured contrast

| Role | Color | Use |
|---|---|---|
| Background, surface, selection | `#1d1f21` `#282a2c` `#393b3d` | Backgrounds |
| Border, rule | `#3d3f41` `#4e5052` | Dividers only, so the 3:1 rule does not apply |
| Dim | `#848688` | Symbols only, never text |
| Muted | `#a6a8aa` | Comments, line numbers, secondary text |
| Text, focus, white | `#c5c8c6` `#f0f0f0` `#ffffff` | Text, cursor, headings |
| Keyword, string, function | `#c3a4e8` `#8ecfa4` `#7ec6e6` | Code |
| Number, type, variable | `#e69dc6` `#a0b6ef` `#7ecfc9` | Code |

These are WCAG 2 contrast ratios. `python3 build.py --check` measures them again and fails below 4.5:1 for text or 3:1 for symbols.

| Pair | Ratio |
|---|---|
| Text on the background | 9.80:1 |
| Muted text on the background | 6.93:1 |
| Muted text on a selection | 4.72:1 |
| Code on the background, lowest (keyword) | 7.71:1 |
| Amber on the background | 10.26:1 |
| Red on the background | 5.48:1 |
| Terminal red on the background | 4.57:1 |
| Dim symbols on a selection | 3.08:1 |

Numbers are pink rather than another cool color. Moving them into the cool range would cut the distance to the nearest code color (in OKLab) from 0.052 to 0.043, which makes them harder to tell apart.

## Limits

- **VS Code:** file icons keep the colors of your icon theme, and extensions can bring their own colors.
- **Orca:** agent states are fixed by the app in 1.4.329. Working is yellow, a question is orange and done is green. A theme cannot change them, or the editor's bracket colors.
- **Terminals:** each program decides what red and yellow mean. `git status` prints ordinary changes in red, for example. Terminal red is a softer `#ce6867` for that reason.
- **btop:** colors change gradually with the percentage, and a theme cannot set thresholds. Graphs are colored by row, so when a memory graph is two rows high, its top row takes the limit color as soon as more than half is used. The limit color is amber, so that ordinary values never look critical. In a short terminal (40 to 46 rows in our test), 58% memory already shows an amber row. It also means that a dangerous temperature or full memory does not turn red, so read the numbers too.
- **Diffs** keep the familiar green and red backgrounds. The two can look alike with some types of color vision, so read the `+` and `-` signs too.
- Some code colors are also hard to tell apart with some types of color vision, such as keywords and types, or numbers and variables.
- Terminal color 0 is a background color and cannot be read as text. Color 8 is a readable gray, so it looks bright in programs that use it as a background.
- In 256-color terminals, Vim uses the nearest available colors. Their contrast is not checked.
- A codebase with many warnings will show a lot of amber. Turn off or lower the warnings you do not plan to act on.

## Evidence

- **Airbus A318/A319/A320/A321 FCTM** describes the overhead panel rule as "Light out philosophy. The systems are ready and fit to fly." ([page](https://www.manualslib.com/manual/2570669/Airbus-A318.html?page=207)). The same page uses green for normal operation. Dropping green is our own choice.
- **14 CFR 25.1322** reserves red for warnings and amber or yellow for cautions, and limits other uses of those colors ([text](https://www.ecfr.gov/current/title-14/section-25.1322)). It is a rule for aircraft, not for software.
- **A study of 12 nuclear plant operators** ([Le Blanc et al., 2025](https://www.osti.gov/servlets/purl/2527247)) found no significant difference in response time to alarms. Operators detected alarms more accurately on the mostly gray display (p = .026), but checked simple states faster on the red and green one. The sample is small, and it does not prove that there is no difference.

We do not claim that dark themes are easier to read. [One experiment](https://www.tandfonline.com/doi/full/10.1080/00140139.2014.948496) found better proofreading on light backgrounds.

## Change a color

Edit `palette.json`, then generate and check the themes. Only Python 3.9 or later is needed.

```sh
python3 build.py          # generate every theme
python3 build.py --check  # check contrast, stray state colors and out-of-date files
python3 docs/compare.py   # redraw the comparison images (needs Chromium and the Noto CJK fonts)
```

Do not edit `btop/`, `colors/`, `ghostty/`, `iterm2/`, `orca/`, `tmux/` or `vscode/` by hand.

The `publisher` in `package.json` is the ID planned for the VS Code Marketplace. It is not registered yet.

## License

[MIT](LICENSE). Several colors, including the background, text and amber, are the same values as [Tomorrow Night](https://github.com/chriskempson/tomorrow-theme) (MIT, Copyright (C) 2011 Chris Kempson).

# Darkboard

正常なら静かに、人の対応が要る所だけ光る。Vim / Neovim、Orca、Ghostty の配色テーマです。

*Quiet when all is well. Color only where a person must act.* [English below](#english)

![左が v3、右が新しい版。左は「重大エラー」の定義がなく、ほかの状態すべてに色が付く。右は「あなたの番」と「重大エラー」だけに色が付く](docs/compare.png)

左は前の版（v3）、右がこの版です。見本は架空のデータです。v3 では、あなたの番が赤、進行中が黄、待機が緑、Merged が紫、完了が青緑（不透明度 .15）でした。重大エラー専用の色はありませんでした。

## 原則

1. 平常は灰色にする。問題がないことを緑で知らせない。
2. 鮮やかな色は、人の対応が要る所だけに使う。飾りやブランドには使わない。
3. 1つの色に、意味は1つ。
4. 色だけに頼らず、形・文字・位置でも区別する。
5. 静かにしても隠さない。文字は 4.5:1、記号は 3:1 以上のコントラストを保つ。
6. コードの色は状態の色より控えめにし、明るさと鮮やかさをそろえる。
7. 配色の正本は1つ。各アプリの設定はそこから生成する。

## 色と意味

| 状態 | 色 | 形の例 |
|---|---|---|
| 自分の番（返事・承認・確認を待っている） | アンバー `#f0c674` | ● と文字 |
| 重大エラー、取り消せない操作 | 赤 `#ff5c62` | ▲ と文字 |
| 進行中・待機・Merged・完了 | 灰 `#a6a8aa` | ◐ ○ ◆ ✓ と文字 |

エディタの診断は、Error が赤、Warning がアンバー、Info と Hint が灰です。Neovim では E / W / I / H の文字でも区別できます。

| 灰の役割 | 色 | 使い方 |
|---|---|---|
| 地・面・選択 | `#1d1f21` `#282a2c` `#393b3d` | 背景 |
| 枠・罫線 | `#3d3f41` `#4e5052` | 区切りの飾り。3:1 の対象外 |
| 薄 | `#848688` | 記号だけ。文字には使わない |
| 灰 | `#a6a8aa` | 補足の文字、コメント、行番号 |
| 本文・焦点・白 | `#c5c8c6` `#f0f0f0` `#ffffff` | 文字、カーソル、見出し |

| コード | 色 |
|---|---|
| 予約語 / 文字列 / 関数 | `#c3a4e8` / `#8ecfa4` / `#7ec6e6` |
| 数値 / 型 / 変数 | `#e69dc6` / `#a0b6ef` / `#7ecfc9` |

数値だけは寒色ではなくピンクです。寒色に替えると、いちばん近い色との差（OKLab）が 0.052 から 0.043 に縮み、見分けにくくなるためです。

## 入れ方

### Vim / Neovim

プラグインとして読み込みます。vim-plug の例です。

```vim
Plug 'efg-technologies/darkboard-themes'

set termguicolors
colorscheme darkboard
```

手で入れるときは、`colors/darkboard.vim` を `~/.vim/colors/` か `~/.config/nvim/colors/` に置きます。

### Orca

```sh
orca plugin system on
orca plugin install efg-technologies/darkboard-themes
```

そのあと設定画面で、App theme と Terminal theme の両方に Darkboard を選びます。Orca 1.4.328 以降が必要です。

### Ghostty

`ghostty/darkboard` を `~/.config/ghostty/themes/` に置き、設定に次の行を足します。

```
theme = darkboard
```

## 限界

- **Orca の進行状態の色は変えられません。** 1.4.329 では、作業中は黄、質問は橙、完了は緑で固定です。テーマから指定する項目がありません。エディタの括弧の色分けも Orca の既定色のままです。
- **端末の赤と黄は、アプリが意味を決めます。** `git status` は、ふつうの変更も赤で出します。端末の赤は状態の赤より控えめな `#ce6867` にしましたが、原則どおりにはなりません。
- **差分は緑と赤の背景を使います。** 広く通じる慣習を優先しました。色覚によっては2色の差が小さいため、`+` と `-` の記号も見てください。
- コードの色も、色覚によっては見分けにくい組があります（予約語と型、数値と変数など）。コードの色だけに意味を持たせないでください。
- 端末の0番の黒は背景用です。黒い文字は地の上で読めません。8番は読める灰にしたので、8番を背景に使うアプリでは明るく見えます。
- 256色の端末では近い色で代用します。コントラストの検査は 24bit 色だけが対象です。
- Warning が多いコードでは、アンバーも増えます。対応しない警告は、リンタ側で止めるか下げてください。

## 根拠

- **Airbus A318/A319/A320/A321 FCTM**：頭上パネルの原則を「Light out philosophy. The systems are ready and fit to fly.」と書いています（[該当ページ](https://www.manualslib.com/manual/2570669/Airbus-A318.html?page=207)）。ただし同じページで、緑は正常な動作を示す色とされています。平常の緑をなくしたのは、このテーマの判断です。
- **14 CFR 25.1322**：警報の赤は警告、アンバーか黄は注意と定め、ほかの用途での使用を制限しています（[条文](https://www.ecfr.gov/current/title-14/section-25.1322)）。航空機の規則で、画面の配色に適用されるものではありません。
- **原発の運転員12人の実験**（[Le Blanc ほか, 2025](https://www.osti.gov/servlets/purl/2527247)）：警報への反応時間に、有意な差はありませんでした。警報を見つける正確さは、灰色を基調にした画面が上でした（p = .026）。一方、単純な状態の確認は、赤と緑の画面のほうが速く答えられました。人数が少なく、差がないことの証明にはなりません。

暗い画面のほうが読みやすい、とは主張しません。明るい背景のほうが校正の成績が良かった実験があります（[Piepenbrock ほか, 2014](https://www.tandfonline.com/doi/full/10.1080/00140139.2014.948496)）。

## 色を変える

正本は `palette.json` です。Python 3.9 以降だけで動きます。

```sh
python3 build.py          # テーマを生成する
python3 build.py --check  # コントラスト、状態色の混入、生成物のずれを検査する
python3 docs/compare.py   # 比較画像を描き直す（Chromium と Noto CJK フォントが必要）
```

`colors/`、`orca/`、`ghostty/` は生成物なので、直接は編集しません。

## English

Color themes for Vim / Neovim, Orca and Ghostty.

The image above shows the previous version (v3) on the left and this one on the right, with made-up data. In v3, your turn was red, in progress yellow, waiting green, merged purple, and done teal at 15% opacity. It had no color for critical errors.

### Principles

1. Normal is gray. Do not use green to say that nothing is wrong.
2. Vivid color is only for what needs a person. Never for decoration or branding.
3. One color, one meaning.
4. Never rely on color alone. Shape, text and position must also tell things apart.
5. Quiet is not hidden. Text keeps 4.5:1 contrast or more, symbols 3:1 or more.
6. Code colors are calmer than state colors, and share one lightness and chroma.
7. The palette has one source. Every app's theme is generated from it.

### Colors

| State | Color | Example mark |
|---|---|---|
| Your turn: a reply, approval or check is needed | Amber `#f0c674` | ● and text |
| Critical error, or an action that cannot be undone | Red `#ff5c62` | ▲ and text |
| In progress, waiting, merged, done | Gray `#a6a8aa` | ◐ ○ ◆ ✓ and text |

Editor diagnostics: errors are red, warnings are amber, info and hints are gray.

### Install

- **Vim / Neovim**: load this repository as a plugin, then `set termguicolors` and `colorscheme darkboard`.
- **Orca** (1.4.328 or later): run `orca plugin system on` and `orca plugin install efg-technologies/darkboard-themes`, then choose Darkboard as both App theme and Terminal theme.
- **Ghostty**: copy `ghostty/darkboard` to `~/.config/ghostty/themes/` and set `theme = darkboard`.

### Limits

- Orca 1.4.329 fixes its agent colors (working is yellow, a question is orange, done is green). A theme cannot change them, or the editor's bracket colors.
- Terminal programs decide what red and yellow mean. `git status` prints ordinary changes in red.
- Diffs keep the usual green and red backgrounds. Read the `+` and `-` signs too; the two can look alike with some color vision.
- Some code colors are also hard to tell apart with some color vision, such as keywords and types.
- ANSI 0 is a background color and is unreadable as text. ANSI 8 is a readable gray, so it looks bright where a program uses it as a background.
- 256-color terminals get the nearest colors, and their contrast is not checked.

### Evidence

- The [Airbus FCTM](https://www.manualslib.com/manual/2570669/Airbus-A318.html?page=207) calls its overhead-panel rule "Light out philosophy". The same page uses green for normal operation; dropping green is our choice.
- [14 CFR 25.1322](https://www.ecfr.gov/current/title-14/section-25.1322) reserves red for warnings and amber or yellow for cautions, and limits other uses. It governs aircraft, not software.
- In a [study of 12 nuclear plant operators](https://www.osti.gov/servlets/purl/2527247), response time to alarms did not differ significantly. Alarm detection was more accurate on the mostly gray display (p = .026), but simple status checks were faster with red and green. The sample is small and does not prove there is no difference.
- We do not claim that dark is easier to read. [One experiment](https://www.tandfonline.com/doi/full/10.1080/00140139.2014.948496) found better proofreading on light backgrounds.

### Change a color

Edit `palette.json`, run `python3 build.py`, then `python3 build.py --check`. Do not edit `colors/`, `orca/` or `ghostty/` by hand.

## License

[MIT](LICENSE). 地・本文・アンバーなどは [Tomorrow Night](https://github.com/chriskempson/tomorrow-theme)（MIT、Copyright (C) 2011 Chris Kempson）と同じ値です。Several colors, including the background, text and amber, are the same values as Tomorrow Night.

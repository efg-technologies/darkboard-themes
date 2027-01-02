# Darkboard：自分の番が来るまで灰色のダークテーマ

[English](README.md)

Darkboard は、**VS Code・Vim・Neovim・iTerm2・tmux・btop・Ghostty・Orca** で使えるダークテーマです。エディタや端末、コーディングエージェントをいくつも開いて作業する人に向けて、ふだんの画面は灰色に抑え、自分の対応が要る所だけをアンバーか赤で示します。

![Darkboard を使った VS Code。画面は灰色で、エラーのあるファイルは赤、警告のあるファイルはアンバー](docs/vscode.png)

入れ方：[VS Code](#vs-code-に入れる)・[Vim と Neovim](#vim-と-neovim-に入れる)・[iTerm2](#iterm2-に入れる)・[tmux](#tmux-に入れる)・[btop](#btop-に入れる)・[Ghostty](#ghostty-に入れる)・[Orca](#orca-に入れる)

## 色の意味

| 状態 | 色 | 印の例 |
|---|---|---|
| 自分の番（返事・承認・確認を待っている） | アンバー `#f0c674` | ● と文字 |
| 重大エラー、取り消せない操作 | 赤 `#ff5c62` | ▲ と文字 |
| 進行中・待機・Merged・完了 | 灰 `#a6a8aa` | ◐ ○ ◆ ✓ と文字 |

エディタでは、エラーが赤、警告がアンバー、情報とヒントが灰です。tmux では、ベルが鳴ったウィンドウがアンバーになります。追加や変更をしたファイルは、問題ではないので灰色のままです。

![同じ見本の新旧比較。左の v3 はほとんどの状態に色が付く。右のこの版は「あなたの番」と「重大エラー」だけに色が付く](docs/compare.png)

左が前の版（v3）、右がこの版で、見本は架空のデータです。v3 では、あなたの番が赤、進行中が黄、待機が緑、Merged が紫、完了が青緑（不透明度 .15）でした。重大エラー専用の色はありませんでした。

## 原則

1. 平常は灰色にする。問題がないことを緑で知らせない。
2. 鮮やかな色は、人の対応が要る所だけに使う。飾りやブランドには使わない。
3. 1つの色に、意味は1つ。
4. 色だけに頼らず、形・文字・位置でも区別する。
5. 静かにしても隠さない。文字は 4.5:1、記号は 3:1 以上のコントラストを保つ。
6. コードの色は状態の色より控えめにし、明るさと鮮やかさをそろえる。
7. 配色の正本は1つ。すべてのテーマをそこから生成する。

## VS Code に入れる

公式ストア（Marketplace）にはまだ出していないので、clone したフォルダーから入れます。VS Code 1.90 以降で使えます。

1. リポジトリを、消さずに置いておける場所へ clone します。VS Code はこのフォルダーからテーマを読みます。

   ```sh
   git clone https://github.com/efg-technologies/darkboard-themes.git
   ```

2. コマンドパレットで **Developer: Install Extension from Location...** を実行し、`darkboard-themes` フォルダーを選びます。
3. **Preferences: Color Theme** を実行し、**Darkboard** を選びます。

更新するときは、フォルダーで `git pull` を実行し、VS Code を再起動します。

## Vim と Neovim に入れる

プラグインとして読み込みます。vim-plug の例です。

```vim
Plug 'efg-technologies/darkboard-themes'

set termguicolors
colorscheme darkboard
```

手で入れるときは、`colors/darkboard.vim` を `~/.vim/colors/` か `~/.config/nvim/colors/` に置きます。

## iTerm2 に入れる

> **注意：** ファイルの形式と色の値は検査しましたが、iTerm2 の実機ではまだ確かめていません。表示がおかしいときは、issue で知らせてください。

1. [`Darkboard.itermcolors`](https://raw.githubusercontent.com/efg-technologies/darkboard-themes/main/iterm2/Darkboard.itermcolors) をダウンロードします。
2. iTerm2 で **Settings > Profiles > Colors** を開きます。
3. **Color Presets...** の **Import...** で、ファイルを選びます。
4. 同じメニューから **Darkboard** を選びます。

## tmux に入れる

プラグイン管理は要りません。リポジトリを clone します。

```sh
git clone https://github.com/efg-technologies/darkboard-themes.git ~/.tmux/darkboard-themes
```

`~/.tmux.conf` に1行足します。

```tmux
source-file ~/.tmux/darkboard-themes/tmux/darkboard.conf
```

最後に `tmux source-file ~/.tmux.conf` を実行します。変わるのは色だけで、ステータス行の文字やキー操作はそのままです。

ベルが鳴ったウィンドウは、アンバーと `!` で示します。`monitor-activity` を有効にすると、新しい出力があっただけのウィンドウも、アンバーと `#` で示します。出力があれば見るべきウィンドウだけで使ってください。

## btop に入れる

Linux の btop 1.4.8 で確かめています。

![同じデータを表示した btop。左の btop の既定は緑・黄・赤・青を使う。右の Darkboard は灰色で、負荷の高い CPU だけがアンバー](docs/btop.png)

画像の CPU・温度・メモリの値は架空です。

1. テーマをコピーします。

   ```sh
   git clone https://github.com/efg-technologies/darkboard-themes.git
   mkdir -p ~/.config/btop/themes
   cp darkboard-themes/btop/darkboard.theme ~/.config/btop/themes/
   ```

2. `~/.config/btop/btop.conf` の次の行を書き換えて、テーマを選びます。ファイルがまだなければ、btop を一度起動し、`q` で終了すると作られます。

   ```
   color_theme = "darkboard"
   ```

3. btop が起動中なら、`Ctrl+R` で設定を読み直します。読み直す前に終了すると、古い設定で上書きされることがあります。並べ替えなど、保存していない表示の変更は、ファイルの値に戻ります。

元に戻すときは、`color_theme = "Default"` にして `Ctrl+R` を押します。

CPU・プロセス・温度・使用中のメモリは、50% まで灰で、上限に近づくとアンバーになります。**重大な値でも赤にはなりません。** 理由は[限界](#限界)に書いています。

## Ghostty に入れる

`ghostty/darkboard` を `~/.config/ghostty/themes/` に置き、Ghostty の設定に次の行を足します。

```
theme = darkboard
```

## Orca に入れる

Orca 1.4.328 以降が必要です。

```sh
orca plugin system on
orca plugin install efg-technologies/darkboard-themes
```

そのあと外観の設定で、インターフェースとターミナルの両方のダークテーマに Darkboard を選びます。

## 配色とコントラストの実測値

| 役割 | 色 | 使い方 |
|---|---|---|
| 地・面・選択 | `#1d1f21` `#282a2c` `#393b3d` | 背景 |
| 枠・罫線 | `#3d3f41` `#4e5052` | 区切りの飾りだけ。3:1 の対象外 |
| 薄 | `#848688` | 記号だけ。文字には使わない |
| 灰 | `#a6a8aa` | コメント、行番号、補足の文字 |
| 本文・焦点・白 | `#c5c8c6` `#f0f0f0` `#ffffff` | 文字、カーソル、見出し |
| 予約語・文字列・関数 | `#c3a4e8` `#8ecfa4` `#7ec6e6` | コード |
| 数値・型・変数 | `#e69dc6` `#a0b6ef` `#7ecfc9` | コード |

WCAG 2 のコントラスト比です。`python3 build.py --check` で測り直せます。文字が 4.5:1、記号が 3:1 を下回ると検査は失敗します。

| 組み合わせ | 比 |
|---|---|
| 地の上の本文 | 9.80:1 |
| 地の上の補足の文字 | 6.93:1 |
| 選択中の補足の文字 | 4.72:1 |
| 地の上のコード（最も低い予約語） | 7.71:1 |
| 地の上のアンバー | 10.26:1 |
| 地の上の赤 | 5.48:1 |
| 地の上の端末の赤 | 4.57:1 |
| 選択中の薄い記号 | 3.08:1 |

数値だけは寒色ではなくピンクです。寒色に替えると、いちばん近いコードの色との差（OKLab）が 0.052 から 0.043 に縮み、見分けにくくなるためです。

## 限界

- **VS Code：** ファイルのアイコンの色は、使っているアイコンテーマのままです。拡張機能が独自の色を出すこともあります。
- **Orca：** 1.4.329 では、進行状態の色がアプリ側で固定されています。作業中は黄、質問は橙、完了は緑です。エディタの括弧の色とともに、テーマからは変えられません。
- **端末：** 赤と黄の意味は、各プログラムが決めます。たとえば `git status` は、ふつうの変更も赤で出します。そのため端末の赤は、控えめな `#ce6867` にしています。
- **btop：** 色は割合に応じて連続して変わり、しきい値は決められません。グラフの色は行の位置で決まり、2行の高さでは、メモリの使用量が半分を超えただけで上の行が上限の色になります。ふだんの値を赤で知らせないよう、上限の色はアンバーにしました。縦に短い画面（実測では40〜46行）では、メモリ 58% でもアンバーの行が出ます。また、温度やメモリが本当に危険な値でも赤にはなりません。数値も見てください。
- **差分** には、見慣れた緑と赤の背景を使います。色覚によっては2色が似て見えるので、`+` と `-` の記号も見てください。
- コードの色も、色覚によっては見分けにくい組があります（予約語と型、数値と変数など）。
- 端末の0番は背景用の色で、文字には読めません。8番は読める灰にしたので、8番を背景に使うプログラムでは明るく見えます。
- 256色の端末では、Vim は近い色で代用します。代用した色のコントラストは検査していません。
- 警告が多いコードでは、アンバーも増えます。対応しない警告は、止めるか重要度を下げてください。

## 根拠

- **Airbus A318/A319/A320/A321 FCTM** は、頭上パネルの原則を「Light out philosophy. The systems are ready and fit to fly.」と書いています（[該当ページ](https://www.manualslib.com/manual/2570669/Airbus-A318.html?page=207)）。ただし同じページで、緑は正常な動作を示す色とされています。緑をなくしたのは、このテーマの判断です。
- **14 CFR 25.1322** は、赤を警告、アンバーか黄を注意の色と定め、ほかの用途での使用を制限しています（[条文](https://www.ecfr.gov/current/title-14/section-25.1322)）。航空機の規則で、ソフトウェアに適用されるものではありません。
- **原発の運転員12人の実験**（[Le Blanc ほか, 2025](https://www.osti.gov/servlets/purl/2527247)）では、警報への反応時間に有意な差はありませんでした。警報を見つける正確さは、灰色を基調にした画面が上でした（p = .026）。一方、単純な状態の確認は、赤と緑の画面のほうが速く答えられました。人数が少なく、差がないことの証明にはなりません。

暗い画面のほうが読みやすい、とは主張しません。明るい背景のほうが校正の成績が良かった[実験](https://www.tandfonline.com/doi/full/10.1080/00140139.2014.948496)があります。

## 色を変える

`palette.json` を直し、テーマを生成して検査します。必要なのは Python 3.9 以降だけです。

```sh
python3 build.py          # すべてのテーマを生成する
python3 build.py --check  # コントラスト、状態色の混入、生成物のずれを検査する
python3 docs/compare.py   # 比較画像を描き直す（Chromium と Noto CJK フォントが必要）
```

`btop/`、`colors/`、`ghostty/`、`iterm2/`、`orca/`、`tmux/`、`vscode/` は直接編集しません。

`package.json` の `publisher` は、VS Code の公式ストアで使う予定の ID です。まだ登録していません。

## ライセンス

[MIT](LICENSE) です。地・本文・アンバーなどは [Tomorrow Night](https://github.com/chriskempson/tomorrow-theme)（MIT、Copyright (C) 2011 Chris Kempson）と同じ値です。

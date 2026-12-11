# Claude Community イベントの資料置き場

Claude Community のイベントで使う手順書とコンテンツを置くリポジトリです。主催者は松江の Claude Community Ambassador です。アンバサダーは Anthropic の従業員ではなく、ボランティアとして活動しています。

## イベントを探す・申し込む

| | 使い方 |
|---|---|
| **Luma**（申し込み） | https://luma.com/claudecommunity ― Claude Community の公式カレンダーです。**参加の申し込みはすべて Luma で受け付けています** |
| **connpass**（お知らせ） | https://claude.connpass.com/ ― 日本のイベントのお知らせを載せています。connpass では申し込みを受け付けていないので、各イベントの Luma のページから申し込んでください |

新しいイベントのお知らせを受け取りたい人は、connpass のグループ「Claude Community(JP)」のメンバーになるか、Luma のカレンダーを購読してください。

## 構成

| フォルダ | 中身 |
|---|---|
| [`common/setup/`](common/setup/) | 共通の準備手順。どのイベントでも使う |
| [`common/handson/`](common/handson/) | 共通のハンズオン。くり返し使える題材を置く |
| [`events/`](events/) | イベントごとのページ。日時・会場・当日の流れ・使う手順へのリンク |

## 準備手順

- [Claude Code のセットアップ（Mac / Windows）](common/setup/claude-code/)
- [Claude デスクトップアプリで Claude Code を使う（Mac / Windows・ターミナル不要）](common/setup/claude-desktop/)

## ハンズオン

- [手元のファイルを片づける](common/handson/01-tidy-files/)（60 分）

## イベント

| 日付 | イベント | 投影資料 |
|---|---|---|
| 2027/1/27(水)（予定） | [Matsue \| Claude Code Workshop](events/2027-01-27-matsue-workshop/) | — |
| 2026/12/9(水) | [Matsue \| Claude Fable 5.2 Build Day](events/2026-12-09-matsue-build-day/) | 待機スライド（[PDF](events/2026-12-09-matsue-build-day/slides/holding.pdf)） |
| 2026/11/10(火) | [Nagoya \| Claude Code Meetup](events/2026-11-10-nagoya-claude-code-meetup/) | [PDF](events/2026-11-10-nagoya-claude-code-meetup/slides.pdf) ・ [HTML](events/2026-11-10-nagoya-claude-code-meetup/slides.html) |
| 2026/9/26(土) | [Matsue \| Claude Meetup](events/2026-09-26-matsue-meetup/) | [PDF](events/2026-09-26-matsue-meetup/slides.pdf) ・ [HTML](events/2026-09-26-matsue-meetup/slides.html) |

## 書き方のきまり

- 公開されている情報だけで書く。アンバサダー向けの資料の中身は載せない
- 画面のスクショでは、氏名・住所・組織 ID・金額・カード情報を伏せる
- 投影資料は PDF（と HTML か pptx）で置く。主催者の氏名・勤務先・経歴・顔写真・連絡先は外すか伏せる。発表者ノートは外す。登壇者の発表資料は本人のものなので置かない
- 手順は Mac と Windows を並べて書く

## 個人情報の検査

主催者の個人情報が入らないよう、commit・push・GitHub Actions で機械的に検査している（`scripts/pii-check.py`）。弾く語の一覧は、このリポジトリには置いていない。

- 手元で使うときは、clone のあとに `sh scripts/setup-hooks.sh <弾く語の一覧のファイル>` を一度実行する。一覧が無いと commit できない
- 検査は文字・ファイル名・PDF の文字とメタデータ・コミットの作者とメッセージ・画像の撮影場所（EXIF の GPS）を見る。画像に写った文字や顔は見られないので、画像を足すときは目で確かめる
- テスト: `python3 -m unittest scripts/test_pii_check.py`

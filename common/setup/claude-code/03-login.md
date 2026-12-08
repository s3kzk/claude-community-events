# 3. ログイン

[← 2. インストール](02-install.md) ｜ [次: 動かしてみる →](04-try.md)

## このページのゴール

Claude Code が起動し、入力待ちの画面になる状態にします。

## ステップ 1: 作業用のフォルダを作って移動する

Claude Code は、いまいるフォルダの中で作業します。練習用のフォルダを作って、そこに移動します。

**Mac**（1行ずつ貼って Enter）

```bash
mkdir -p ~/claude-handson
```

```bash
cd ~/claude-handson
```

**Windows（PowerShell）**（1行ずつ貼って Enter）

```powershell
mkdir ~\claude-handson
```

```powershell
cd ~\claude-handson
```

## ステップ 2: Claude Code を起動する

```bash
claude
```

初回は、文字の色（テーマ）などを聞かれることがあります。好きなものを選んで Enter で進めてください。

## ステップ 3: ログイン方法を選ぶ

ログイン方法を聞かれたら、**Anthropic Console のアカウント**を選びます。

さらに次の 2 つが出たら、**「Sign in with your Console account」（recommended）** を選びます。

| 選択肢 | 選ぶ？ |
|---|---|
| Sign in with your Console account（recommended） | **これを選ぶ** |
| Create an API key（legacy） | 選ばない |

> ログイン方法を聞かれずに起動した場合は、Claude Code の中で `/login` と打つと選び直せます。

<!-- スクショ: ログイン方法の選択（後日追加） -->

### Pro / Max で使う人

ここで **Claude.ai のアカウント**を選びます。ブラウザで Claude.ai にログインし、あとは同じです。

なお、Console のアカウントでログインすると、その PC に保存されていた Claude.ai のログインは消えます。両方を使い分けている人は気をつけてください。

## ステップ 4: ブラウザで許可する

1. ブラウザが自動で開きます。Console にログインして、許可のボタンを押します
2. ブラウザが開かないときは、ターミナルで `c` キーを押すと URL がコピーされます。ブラウザのアドレス欄に貼って開いてください
3. ブラウザにコードが表示されたら、そのコードをコピーして、ターミナルの `Paste code here if prompted` のところに貼って Enter を押します

<!-- スクショ: ブラウザの許可画面（後日追加） -->

## ステップ 5: ログイン完了を確かめる

ターミナルに `Login successful` と出たら、Enter で進みます。入力欄が出て、文字を打てる状態になれば完了です。

<!-- スクショ: Login successful と入力待ちの画面（後日追加） -->

## ✅ チェックポイント

- [ ] `Login successful` と表示された
- [ ] Claude Code の入力欄が出て、文字が打てる

うまくいかないとき → [「ログインの選択肢が違う」](troubleshooting.md#ログインの選択肢が違う)

できたら → [4. 動かしてみる](04-try.md)

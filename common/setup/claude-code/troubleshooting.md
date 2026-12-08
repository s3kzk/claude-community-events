# うまくいかないとき

[← 目次](README.md)

## claude が見つからない

`claude --version` で、Mac は `command not found`、Windows は「'claude' は、内部コマンドまたは外部コマンド…として認識されていません」のように出る場合です。

1. **ターミナル（PowerShell）を閉じて、開き直す。** たいていはこれで直ります
2. それでもだめなら、[2. インストール](02-install.md) のコマンドをもう一度貼る
3. それでもだめなら、会場のスタッフに声をかけてください

## ログインの選択肢が違う

「Sign in with your Console account」が出てこない場合です。Claude Code が古い可能性があります（この選択肢は v2.1.242 以降）。

1. `/exit` で Claude Code を抜ける
2. [2. インストール](02-install.md) のコマンドをもう一度貼る（最新版に入れ替わります）
3. ターミナルを開き直して `claude` を起動する

## ブラウザが開かない

ログインの画面で `c` キーを押すと URL がコピーされます。ブラウザのアドレス欄に貼って開いてください。

## サブスクがあるのに API の料金で動いている

環境変数 `ANTHROPIC_API_KEY` が設定されていると、サブスクよりそちらが優先されます。いったん外してから起動し直します。

**Mac**

```bash
unset ANTHROPIC_API_KEY
```

**Windows（PowerShell）**

```powershell
Remove-Item Env:ANTHROPIC_API_KEY
```

このあと `claude` を起動し直してください。

## クレジットを受け取れない

Claude.ai のプロフィールの ID ではなく、**Console の組織 ID** を入れているか確かめてください。場所は [1. 用意するもの](01-prepare.md#組織-id-の場所) にあります。

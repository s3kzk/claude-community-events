# 5. 片付け（使い終わったら）

[← 4. 動かしてみる](04-try.md) ｜ [目次](README.md)

## このページのゴール

ログイン情報を無効にし、Claude Code を PC から消します。**これからも使う人は、このページは飛ばしてください。**

消す深さを3段階から選べます。

| 段階 | やること | こんな人 |
|---|---|---|
| A | ログアウトだけ | ログイン情報だけ無効にしたい |
| B | A ＋ 本体を消す | Claude Code はもう使わない |
| C | B ＋ 設定と履歴も消す | 跡を何も残したくない |

## A. ログアウトする

Claude Code の入力欄で打ちます（起動していなければ、先に `claude` で起動します）。

```
/logout
```

Console のアカウントでログインしていた場合は、このときにログイン情報が削除され、無効になります。終わったら `/exit` で抜けます。

### ✅ チェックポイント A

- [ ] もう一度 `claude` を起動すると、ログイン方法を聞かれる（確かめたら `/exit` で抜ける）

## B. 本体を消す

ターミナル（PowerShell）で、1行ずつ貼って Enter を押します。

**Mac**

```bash
rm -f ~/.local/bin/claude
```

```bash
rm -rf ~/.local/share/claude
```

**Windows（PowerShell）**

```powershell
Remove-Item -Path "$env:USERPROFILE\.local\bin\claude.exe" -Force
```

```powershell
Remove-Item -Path "$env:USERPROFILE\.local\share\claude" -Recurse -Force
```

### ✅ チェックポイント B

ターミナルを開き直してから、次を打ちます。

```bash
claude --version
```

- [ ] Mac は `command not found`、Windows は「認識されません」と出る（＝消えている）

## C. 設定と履歴も消す

**設定・会話の履歴がすべて消えます。元に戻せません。**

**Mac**

```bash
rm -rf ~/.claude
```

```bash
rm -f ~/.claude.json
```

**Windows（PowerShell）**

```powershell
Remove-Item -Path "$env:USERPROFILE\.claude" -Recurse -Force
```

```powershell
Remove-Item -Path "$env:USERPROFILE\.claude.json" -Force
```

> VS Code の拡張機能や Claude のデスクトップアプリを入れていると、これらのフォルダが作り直されることがあります。

## 練習用フォルダ

`claude-handson` フォルダには、作ったファイルが残っています。要らなければ、Finder（Mac）やエクスプローラー（Windows）でゴミ箱に入れてください。

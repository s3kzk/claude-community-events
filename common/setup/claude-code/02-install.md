# 2. インストール

[← 1. 用意するもの](01-prepare.md) ｜ [次: ログイン →](03-login.md)

## このページのゴール

`claude --version` を実行すると、版の番号が出る状態にします。

## ステップ 1: ターミナルを開く

| | 開き方 |
|---|---|
| Mac | ⌘ + スペース →「ターミナル」と入力 → Enter |
| Windows | スタートメニュー →「PowerShell」と入力 → **Windows PowerShell** を開く（管理者として実行する必要はありません） |

## ステップ 2: インストールのコマンドを貼る

自分の PC のほうだけを貼ってください。

**Mac**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Windows（PowerShell）**

```powershell
irm https://claude.ai/install.ps1 | iex
```

文字が流れて、プロンプト（入力待ちの状態）に戻れば終わりです。1〜2 分かかることがあります。

> Windows で「Git for Windows を入れると便利」と案内されることがあります。入っていなくても動くので、今は入れずに進めて大丈夫です。

## ステップ 3: ターミナルを開き直す

**いま開いているターミナル（PowerShell）を閉じて、もう一度開きます。** 開き直さないと、次のコマンドが見つからないことがあります。

## ステップ 4: 入ったか確かめる

Mac・Windows とも同じです。

```bash
claude --version
```

`2.1.335 (Claude Code)` のように、数字の版が出れば成功です（数字は日によって違います）。

<!-- スクショ: claude --version の結果（後日追加） -->

## ✅ チェックポイント

- [ ] `claude --version` で版の番号が出た

うまくいかないとき → [「claude が見つからない」](troubleshooting.md#claude-が見つからない)

できたら → [3. ログイン](03-login.md)

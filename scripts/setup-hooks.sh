#!/bin/sh
# 使い方: sh scripts/setup-hooks.sh <弾く語の一覧のファイル>
# 一覧はこのリポジトリに入れない（一覧そのものが個人情報になるため）。書き方は scripts/pii-check.py の先頭。
set -e
[ -n "$1" ] || { echo "弾く語の一覧のファイルを指定してください" >&2; exit 2; }
[ -s "$1" ] || { echo "一覧のファイルが無いか空です: $1" >&2; exit 2; }
top=$(git rev-parse --show-toplevel)
case "$(cd "$(dirname "$1")" && pwd)/" in "$top"/*) echo "一覧はこのリポジトリの外に置いてください" >&2; exit 2;; esac
git config core.hooksPath .githooks
git config pii.patternsFile "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
chmod +x .githooks/*
python3 "$top/scripts/pii-check.py" --tree HEAD
echo "hook を有効にしました（pre-commit / commit-msg / pre-push）"

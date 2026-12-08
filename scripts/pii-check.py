#!/usr/bin/env python3
"""公開してはいけない語（主催者の氏名・連絡先・勤務先など）が入っていないかを検査する。

弾く語の一覧はこのリポジトリに置かない（一覧そのものが個人情報になるため）。
次のどちらかから読む。

- 環境変数 PII_PATTERNS（1行に1つ。CI では GitHub の Secret から渡す）
- git config pii.patternsFile が指すファイル（手元の hook 用）

一覧の書き方: 1行に1つの Python の正規表現。大文字小文字は区別しない。# で始まる行と空行は無視する。
比べる前に、本文も一覧も NFKC で正規化する（全角英数字・半角カナの違いで漏らさないため）。

終了コード: 0 = 見つからなかった / 1 = 見つかった / 2 = 検査できなかった（一覧が空・読めない等）。
一覧が空のときに 0 を返すと「何も弾けないのに合格」になるので、必ず 2 で落とす。

使い方:
  pii-check.py --staged            # commit 前。index に入っている内容を検査する
  pii-check.py --tree REV          # REV のファイル一式を検査する
  pii-check.py --commits RANGE     # RANGE のコミットのメッセージ・作者・コミッタを検査する
  pii-check.py --message-file F    # commit メッセージのファイルを検査する
"""
from __future__ import annotations

import argparse
import os
import re
import struct
import subprocess
import sys
import tempfile
import unicodedata

TEXT_EXT = {".md", ".txt", ".html", ".htm", ".css", ".js", ".json", ".yml", ".yaml", ".svg", ".csv", ".py", ".sh", ".toml", ".xml"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}
DATA_URI = re.compile(rb"data:[a-z0-9.+/-]+;base64,[A-Za-z0-9+/=\s]+", re.I)


def norm(s: str) -> str:
    return unicodedata.normalize("NFKC", s)


def load_patterns() -> list[re.Pattern]:
    raw = os.environ.get("PII_PATTERNS")
    src = "環境変数 PII_PATTERNS"
    if not raw:
        path = subprocess.run(["git", "config", "--get", "pii.patternsFile"], capture_output=True, text=True).stdout.strip()
        if not path:
            die("弾く語の一覧が見つかりません。環境変数 PII_PATTERNS を渡すか、"
                "`git config pii.patternsFile <一覧のファイル>` を設定してください（scripts/setup-hooks.sh を参照）。")
        path = os.path.expanduser(path)
        try:
            raw = open(path, encoding="utf-8").read()
        except OSError as e:
            die(f"弾く語の一覧を読めません: {path}（{e}）")
        src = path
    pats = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            pats.append(re.compile(norm(line), re.I))
        except re.error as e:
            die(f"一覧の正規表現が壊れています（{src}）: {e}")
    if not pats:
        die(f"弾く語の一覧が空です（{src}）。空のまま通すと何も検査していないのに合格になるため止めます。")
    return pats


def die(msg: str) -> None:
    print(f"pii-check: 検査できません: {msg}", file=sys.stderr)
    sys.exit(2)


def git_bytes(*args: str) -> bytes:
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def pdf_text(data: bytes) -> str:
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(data)
        f.flush()
        out = []
        for cmd in (["pdftotext", "-q", f.name, "-"], ["pdfinfo", f.name]):
            try:
                out.append(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
            except FileNotFoundError:
                die("PDF を読む pdftotext / pdfinfo（poppler）がありません。入れてから実行してください。")
            except subprocess.CalledProcessError:
                die("PDF を読めませんでした。壊れた PDF は公開前に人が確かめてください。")
        return "\n".join(out)


def tiff_has_gps(t: bytes) -> bool:
    """TIFF（EXIF の中身）の IFD0 に GPS の IFD（タグ 0x8825）があるかを見る。"""
    if len(t) < 8 or t[:2] not in (b"II", b"MM"):
        return False
    e = "<" if t[:2] == b"II" else ">"
    off = struct.unpack(e + "I", t[4:8])[0]
    if off + 2 > len(t):
        return False
    n = struct.unpack(e + "H", t[off:off + 2])[0]
    for i in range(n):
        p = off + 2 + i * 12
        if p + 2 > len(t):
            break
        if struct.unpack(e + "H", t[p:p + 2])[0] == 0x8825:
            return True
    return False


def image_has_gps(data: bytes) -> bool:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        p = 8
        while p + 8 <= len(data):
            ln, typ = struct.unpack(">I4s", data[p:p + 8])
            if typ == b"eXIf" and tiff_has_gps(data[p + 8:p + 8 + ln]):
                return True
            p += 12 + ln
        return False
    i = data.find(b"Exif\x00\x00")
    return i >= 0 and tiff_has_gps(data[i + 6:])


def scan_blob(name: str, data: bytes, pats: list[re.Pattern]) -> list[str]:
    hits = [f"{name}: ファイル名に「{m.group(0)}」" for p in pats for m in [p.search(norm(name))] if m]
    ext = os.path.splitext(name)[1].lower()
    if ext == ".pdf":
        texts = [pdf_text(data)]
    else:
        # 埋め込み画像（data URI）の base64 は文字として意味が無く、偶然の一致で誤検知するので外す。
        stripped = DATA_URI.sub(b"", data)
        texts = [stripped.decode("utf-8", "ignore")]
        if ext not in TEXT_EXT:
            # 画像などのメタデータ（作者名・XMP）は UTF-16 で入ることもある
            texts.append(data.decode("utf-16-le", "ignore"))
    for t in texts:
        t = norm(t)
        for p in pats:
            for m in p.finditer(t):
                s = t[max(0, m.start() - 20):m.end() + 20].replace("\n", " ")
                hits.append(f"{name}: 「{m.group(0)}」…{s}…")
                break
    if ext in IMAGE_EXT and image_has_gps(data):
        hits.append(f"{name}: 画像に撮影場所（EXIF の GPS）が入っています。位置情報を消してから入れてください")
    return hits


def scan_tree(rev: str | None, pats) -> tuple[list[str], int]:
    if rev is None:  # index
        ls = git_bytes("ls-files", "-z", "--cached").split(b"\0")
        files = [f.decode() for f in ls if f]
        get = lambda f: git_bytes("show", f":{f}")
    else:
        ls = git_bytes("ls-tree", "-r", "-z", "--name-only", rev).split(b"\0")
        files = [f.decode() for f in ls if f]
        get = lambda f: git_bytes("show", f"{rev}:{f}")
    if not files:
        die("検査するファイルが1つもありません。対象を確かめてください。")
    hits = []
    for f in files:
        hits += scan_blob(f, get(f), pats)
    return hits, len(files)


def scan_commits(rng: str, pats) -> tuple[list[str], int]:
    # rng は「A..B」か「SHA --not --remotes」のような git log の引数を空白区切りで受ける
    out = git_bytes("log", "--format=%H%x00%an <%ae>%x00%cn <%ce>%x00%B%x1e", *rng.split()).decode("utf-8", "ignore")
    hits, n = [], 0
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        n += 1
        h, author, committer, body = rec.split("\x00", 3)
        for label, text in (("作者", author), ("コミッタ", committer), ("メッセージ", body)):
            for p in pats:
                m = p.search(norm(text))
                if m:
                    hits.append(f"コミット {h[:7]} の{label}: 「{m.group(0)}」")
    return hits, n


def main() -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--staged", action="store_true")
    g.add_argument("--tree")
    g.add_argument("--commits")
    g.add_argument("--message-file")
    a = ap.parse_args()
    pats = load_patterns()
    if a.message_file:
        text = norm(open(a.message_file, encoding="utf-8", errors="ignore").read())
        hits = [f"コミットメッセージ: 「{m.group(0)}」" for p in pats for m in [p.search(text)] if m]
        what = "コミットメッセージ"
    elif a.commits:
        hits, n = scan_commits(a.commits, pats)
        what = f"コミット {n} 件"
    else:
        hits, n = scan_tree(None if a.staged else a.tree, pats)
        what = f"ファイル {n} 件"
    if hits:
        print(f"pii-check: 公開してはいけない語が見つかりました（{what}・語 {len(pats)} 個で検査）", file=sys.stderr)
        for h in hits:
            print("  - " + h, file=sys.stderr)
        print("直してから commit / push してください。弾く語の一覧はこのリポジトリの外にあります（scripts/setup-hooks.sh）。", file=sys.stderr)
        sys.exit(1)
    print(f"pii-check: 問題なし（{what}・語 {len(pats)} 個で検査）")


if __name__ == "__main__":
    main()

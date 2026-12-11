#!/usr/bin/env python3
"""push する common/handson/ の文書が yomiyasu で推敲済みかを確かめる。

参加者が手元で開きながらなぞる手順書なので、公開する前に必ず yomiyasu を通す。
yomiyasu の `run` は推敲した最終稿のハッシュを .yomiyasu/ に記録する。ここでは push する版の中身を
`verify --final -` に渡し、記録と合わないファイルが1つでもあれば止める。

使い方: yomiyasu-gate.py <ローカルのコミット> [<リモートのコミット>]
リモートのコミットが無い（新しいブランチ）ときは、リモートに無いコミットで変わったファイルを見る。
"""
import glob
import os
import subprocess
import sys

TARGET_PREFIX = "common/handson/"
ZERO = "0" * 40


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def find_check() -> str | None:
    path = os.environ.get("YOMIYASU_CHECK")
    if path:
        return path if os.path.isfile(path) else None
    pattern = os.path.expanduser(
        "~/.claude/plugins/cache/yomiyasu/yomiyasu/*/skills/yomiyasu/scripts/yomiyasu_check.py")
    found = glob.glob(pattern)

    def version(p: str) -> tuple:
        parts = p.split("/yomiyasu/yomiyasu/")[1].split("/")[0].split(".")
        return tuple(int(x) if x.isdigit() else 0 for x in parts)

    return max(found, key=version) if found else None


def changed_docs(local_sha: str, remote_sha: str) -> list[str]:
    if remote_sha == ZERO:
        names = git("log", "--name-only", "--format=", "--no-renames", "--diff-filter=AM", local_sha, "--not", "--remotes")
    else:
        names = git("diff", "--name-only", "--no-renames", "--diff-filter=AM", remote_sha, local_sha)
    tracked = set(git("ls-tree", "-r", "--name-only", local_sha).splitlines())
    return sorted({n for n in names.splitlines()
                   if n.startswith(TARGET_PREFIX) and n.endswith(".md") and n in tracked})


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    local_sha = sys.argv[1]
    remote_sha = sys.argv[2] if len(sys.argv) == 3 else ZERO
    docs = changed_docs(local_sha, remote_sha)
    if not docs:
        return 0
    check = find_check()
    if not check:
        print("yomiyasu-gate: yomiyasu が見つからないので、common/handson/ の文書を push できません。"
              "yomiyasu プラグインを入れるか、環境変数 YOMIYASU_CHECK に yomiyasu_check.py のパスを入れてください。",
              file=sys.stderr)
        return 1
    state_dir = os.path.join(git("rev-parse", "--show-toplevel").strip(), ".yomiyasu")
    failed = []
    for path in docs:
        body = git("show", f"{local_sha}:{path}")
        result = subprocess.run(
            [sys.executable, check, "verify", "--final", "-", "--state-dir", state_dir],
            input=body, capture_output=True, text=True)
        if result.returncode != 0:
            failed.append(path)
    if failed:
        print("yomiyasu-gate: 次の文書は、push する版が yomiyasu で推敲した版と合いません。", file=sys.stderr)
        for path in failed:
            print(f"  - {path}", file=sys.stderr)
        print("Claude Code で「/yomiyasu:yomiyasu で <ファイル> を推敲して」と頼み、推敲した版をコミットし直してから"
              " push してください。推敲のあとで1文字でも直したら、もう一度通します。", file=sys.stderr)
        return 1
    print(f"yomiyasu-gate: 問題なし（common/handson/ の文書 {len(docs)} 件が推敲済みの版と一致）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

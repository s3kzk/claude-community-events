"""pii-check.py と hook のテスト。本物の個人情報は使わず、架空の語で確かめる。

実行: python3 -m unittest scripts/test_pii_check.py
"""
import os
import struct
import subprocess
import tempfile
import unittest
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECK = os.path.join(HERE, "pii-check.py")
PATTERNS = "# テスト用の架空の語\n山田\\s*太郎\nyamada\\.taro@example\\.com\nZZQX\n"


def png_with_exif(gps: bool) -> bytes:
    # IFD0 に 1 項目だけ持つ TIFF。gps なら GPS の IFD を指すタグ 0x8825、そうでなければ 0x0131（Software）
    tag = 0x8825 if gps else 0x0131
    tiff = b"II*\x00" + struct.pack("<I", 8) + struct.pack("<H", 1) + struct.pack("<HHII", tag, 4, 1, 0) + b"\x00\x00\x00\x00"
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"eXIf", tiff) + chunk(b"IDAT", zlib.compress(b"\x00\x00")) + chunk(b"IEND", b"")


def pdf_with(text: str, author: str = "") -> bytes:
    content = f"BT /F1 12 Tf 10 50 Td ({text}) Tj ET".encode()
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 100] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Author (" + author.encode() + b") >>",
    ]
    out, offs = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode() + b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R /Info 6 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
    return out


class Repo:
    def __init__(self, patterns=PATTERNS):
        self.dir = tempfile.TemporaryDirectory()
        self.path = self.dir.name
        self.env = {**os.environ, "PII_PATTERNS": patterns, "GIT_AUTHOR_NAME": "tester", "GIT_AUTHOR_EMAIL": "t@example.org",
                    "GIT_COMMITTER_NAME": "tester", "GIT_COMMITTER_EMAIL": "t@example.org"}
        self.git("init", "-q", "-b", "main")
        self.git("config", "commit.gpgsign", "false")

    def git(self, *a, env=None, check=True):
        return subprocess.run(["git", *a], cwd=self.path, env=env or self.env, capture_output=True, text=True, check=check)

    def write(self, name, data):
        p = os.path.join(self.path, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode())
        self.git("add", name)

    def check(self, *args):
        return subprocess.run(["python3", CHECK, *args], cwd=self.path, env=self.env, capture_output=True, text=True)


class StagedTest(unittest.TestCase):
    def run_staged(self, name, data, patterns=PATTERNS):
        r = Repo(patterns)
        r.write("ok.md", "問題のない文\n")
        r.write(name, data)
        return r.check("--staged")

    def test_clean_files_pass(self):
        self.assertEqual(self.run_staged("b.md", "ふつうの文\n").returncode, 0)

    def test_name_in_markdown_is_blocked(self):
        self.assertEqual(self.run_staged("b.md", "主催は山田 太郎です\n").returncode, 1)

    def test_fullwidth_email_is_blocked_after_normalization(self):
        self.assertEqual(self.run_staged("b.md", "ｙａｍａｄａ．ｔａｒｏ＠ｅｘａｍｐｌｅ．ｃｏｍ\n").returncode, 1)

    def test_name_in_file_name_is_blocked(self):
        self.assertEqual(self.run_staged("山田太郎.md", "本文\n").returncode, 1)

    def test_base64_data_uri_does_not_false_positive(self):
        html = '<img src="data:image/png;base64,AAAAZZQXAAAA">'
        self.assertEqual(self.run_staged("a.html", html).returncode, 0)

    def test_word_outside_data_uri_is_blocked(self):
        html = '<img alt="ZZQX" src="data:image/png;base64,AAAA">'
        self.assertEqual(self.run_staged("a.html", html).returncode, 1)

    def test_name_in_pdf_text_is_blocked(self):
        self.assertEqual(self.run_staged("s.pdf", pdf_with("yamada.taro@example.com")).returncode, 1)

    def test_name_in_pdf_metadata_is_blocked(self):
        self.assertEqual(self.run_staged("s.pdf", pdf_with("hello", author="ZZQX")).returncode, 1)

    def test_clean_pdf_passes(self):
        self.assertEqual(self.run_staged("s.pdf", pdf_with("hello")).returncode, 0)

    def test_image_with_gps_is_blocked(self):
        self.assertEqual(self.run_staged("p.png", png_with_exif(gps=True)).returncode, 1)

    def test_image_without_gps_passes(self):
        self.assertEqual(self.run_staged("p.png", png_with_exif(gps=False)).returncode, 0)

    def test_empty_pattern_list_fails_instead_of_passing(self):
        self.assertEqual(self.run_staged("b.md", "ふつうの文\n", patterns="# コメントだけ\n\n").returncode, 2)

    def test_missing_pattern_list_fails(self):
        r = Repo()
        r.env.pop("PII_PATTERNS")
        r.write("b.md", "x\n")
        self.assertEqual(r.check("--staged").returncode, 2)


class CommitTest(unittest.TestCase):
    def test_commit_message_is_blocked(self):
        r = Repo()
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("docs: 山田太郎の資料を足す\n")
        self.assertEqual(r.check("--message-file", f.name).returncode, 1)
        os.unlink(f.name)

    def test_author_email_is_blocked(self):
        r = Repo()
        r.write("a.md", "x\n")
        env = {**r.env, "GIT_AUTHOR_EMAIL": "yamada.taro@example.com"}
        r.git("commit", "-q", "-m", "init", env=env)
        self.assertEqual(r.check("--commits", "HEAD").returncode, 1)

    def test_clean_commit_passes(self):
        r = Repo()
        r.write("a.md", "x\n")
        r.git("commit", "-q", "-m", "init")
        self.assertEqual(r.check("--commits", "HEAD").returncode, 0)


class HookTest(unittest.TestCase):
    """hook を実際に通して、commit と push が止まるかを確かめる。"""

    def setUp(self):
        self.r = Repo()
        os.makedirs(os.path.join(self.r.path, "scripts"))
        for f in ("pii-check.py",):
            with open(os.path.join(HERE, f), "rb") as s, open(os.path.join(self.r.path, "scripts", f), "wb") as d:
                d.write(s.read())
        subprocess.run(["cp", "-R", os.path.join(ROOT, ".githooks"), self.r.path], check=True)
        self.r.git("config", "core.hooksPath", ".githooks")
        self.remote = tempfile.TemporaryDirectory()
        subprocess.run(["git", "init", "-q", "--bare", self.remote.name], check=True)
        self.r.git("remote", "add", "origin", self.remote.name)
        self.r.write("a.md", "x\n")
        self.r.git("add", "-A")
        self.r.git("commit", "-q", "-m", "init")
        self.r.git("push", "-q", "origin", "main")

    def test_pre_commit_blocks_name(self):
        self.r.write("b.md", "山田太郎\n")
        self.assertNotEqual(self.r.git("commit", "-q", "-m", "add", check=False).returncode, 0)

    def test_commit_msg_blocks_name(self):
        self.r.write("b.md", "y\n")
        self.assertNotEqual(self.r.git("commit", "-q", "-m", "山田太郎", check=False).returncode, 0)

    def test_pre_push_blocks_commit_made_with_no_verify(self):
        self.r.write("b.md", "山田太郎\n")
        self.r.git("commit", "-q", "--no-verify", "-m", "add")
        self.assertNotEqual(self.r.git("push", "-q", "origin", "main", check=False).returncode, 0)

    def test_clean_push_succeeds(self):
        self.r.write("b.md", "y\n")
        self.r.git("commit", "-q", "-m", "add")
        self.assertEqual(self.r.git("push", "-q", "origin", "main", check=False).returncode, 0)


if __name__ == "__main__":
    unittest.main()

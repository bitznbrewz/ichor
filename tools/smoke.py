"""Exercise the release executable on disk, including real XML and HTML parsers."""

import argparse
from html.parser import HTMLParser
from http.client import HTTPConnection
import os
from pathlib import Path
import re
import select
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

ORIGIN = "https://example.org"


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        assert tag != "script", "Unexpected script in static HTML"
        for name, value in attrs:
            if name == "id":
                assert value and value not in self.ids, f"Duplicate ID {value}"
                self.ids.add(value)
            if name in ("href", "src"):
                assert value, f"Empty {name} on {tag}"
                self.links.append(value)


def check_site(root):
    pages = {p.relative_to(root).as_posix(): Page(p.read_text(encoding="utf-8"))
             for p in root.rglob("*.html")}
    for path, page in pages.items():
        assert {"top", "main"} <= page.ids
        for link in page.links:
            url = urlsplit(urljoin(f"{ORIGIN}/{path}", link))
            if url.netloc != "example.org":
                continue
            target = unquote(url.path).lstrip("/")
            if not target or target.endswith("/"):
                target += "index.html"
            assert (root / target).is_file(), f"Broken link on {path}: {link}"
            if url.fragment and target in pages:
                assert unquote(url.fragment) in pages[target].ids, f"Missing ID on {path}: {link}"
    rss = ET.parse(root / "rss.xml")
    atom = ET.parse(root / "atom.xml")
    sitemap = ET.parse(root / "sitemap.xml")
    assert len(rss.findall("./channel/item")) == 2
    assert len(atom.findall("{http://www.w3.org/2005/Atom}entry")) == 2
    locs = [entry.text for entry in sitemap.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    expected = {f"{ORIGIN}/" + name[:-len("index.html")] for name in pages if name != "404.html"}
    assert len(locs) == len(expected) and set(locs) == expected
    assert ET.parse(root / "seal.svg").getroot().tag == "{http://www.w3.org/2000/svg}svg"


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def preview(binary, project, run):
    """Use the real HTTP transport on an OS-assigned loopback port."""
    output = project / "dist"
    with subprocess.Popen([binary, "serve", "--port", "0"], cwd=project,
                          stdout=subprocess.PIPE, text=True) as server:
        try:
            assert select.select([server.stdout], [], [], 10)[0], "Preview did not start"
            line = server.stdout.readline()
            match = re.search(r"http://127\.0\.0\.1:(\d+)/", line)
            assert match, line
            port = int(match[1])
            assert 0 < port <= 65535
            assert "could not listen" in run("serve", "--port", str(port), good=False)

            def request(path, status=200, method="GET", headers=None):
                client = HTTPConnection("127.0.0.1", port, timeout=5)
                try:
                    client.request(method, path, headers=headers or {})
                    result = client.getresponse()
                    body = result.read()
                    assert result.status == status, (method, path, result.status)
                    return result.headers, body
                finally:
                    client.close()

            home = (output / "index.html").read_bytes()
            headers, body = request("/")
            assert body == home and headers["Cache-Control"] == "no-store"
            headers, body = request("/", method="HEAD")
            assert not body and int(headers["Content-Length"]) == len(home)
            assert request("/posts/last-light?x=1", 308)[0]["Location"] == "/posts/last-light/?x=1"
            assert request("/posts/last-light/")[1] == (output / "posts/last-light/index.html").read_bytes()
            headers, body = request("/file%2025%25.png?v=1")
            assert body == (output / "file 25%.png").read_bytes() and headers["Content-Type"] == "image/png"
            assert request("/empty.bin")[1] == b""
            assert request("/", 405, "POST")[0]["Allow"] == "GET, HEAD"
            request("/", 403, headers={"Host": "example.org"})
            request("/%2e%2e/site.sexp", 400)
            request("/.daywalk-output", 400)
            missing = (output / "404.html").read_bytes()
            assert request("/gone", 404)[1] == missing
            (output / "link").symlink_to("../site.sexp")
            (output / "alias").symlink_to("../content", target_is_directory=True)
            assert request("/link", 404)[1] == missing
            assert request("/alias/last-light.md", 404)[1] == missing
            run("build")
            assert request("/")[1] == home
            assert not (output / "link").is_symlink()
        finally:
            server.terminate()
            server.wait(timeout=5)


def exercise(binary, project):
    def run(*args, good=True, stdin=b""):
        proc = subprocess.run([binary, *args], cwd=project, capture_output=True,
                              timeout=30, input=stdin)
        assert proc.returncode == (0 if good else 1), (args, proc.stderr)
        return (proc.stdout if good else proc.stderr).decode()

    assert run("--version").strip() == "ichor 0.2.0"
    assert run("render", "-", stdin=b"**Hello**") == "<p><strong>Hello</strong></p>\n"
    prose = b"Paragraph\n[^1]: Original text.\n\nSee[^1].\n"
    assert "Original text." in run("render", "-", stdin=prose)
    note = b"See[^1].\n\n[^1]: Note.\n---\nAfter."
    assert run("render", "-", stdin=note) == run("render", "-", stdin=note.replace(b"\n", b"\r\n"))
    assert "invalid UTF-8" in run("render", "-", good=False, stdin=b"\xff")
    run("init")
    run("init", good=False)
    output = project / "dist"
    content = project / "content"
    public = project / "public"
    image = public / "file 25%.png"
    image.write_bytes(bytes(range(256)) * 4097)
    (public / "empty.bin").touch()
    if os.name == "posix":
        image.chmod(0o755)
    (public / ".hidden").write_text("skip", encoding="utf-8")
    with (content / "last-light.md").open("a", encoding="utf-8") as post:
        post.write("\n![Example](/file%2025%25.png)\n\n<script>bad()</script>\n")
        post.write("\n[Loopback](https://[::1]:8080/test?a=1&b=2#here)\n")
    run("check")
    assert not output.exists()
    assert "build first" in run("serve", good=False)
    run("serve", "--output", "content", good=False)
    run("build")
    original = snapshot(output)
    check_site(output)
    article = Page((output / "posts/last-light/index.html").read_text(encoding="utf-8"))
    assert "https://[::1]:8080/test?a=1&b=2#here" in article.links
    assert (output / image.name).read_bytes() == image.read_bytes()
    assert (output / "empty.bin").read_bytes() == b""
    if os.name == "posix":
        assert not (output / image.name).stat().st_mode & 0o111
    assert not (output / ".hidden").exists()
    if os.name == "posix":
        preview(binary, project, run)
    run("build")
    assert snapshot(output) == original, "Rebuilding changed the output"
    run("new", "A & B", "--date", "2024-02-29", "--tags", "essay,true,essay")
    run("new", "A & B", good=False)
    run("build", "--drafts", "--output", "preview")
    assert (project / "preview/posts/a-b/index.html").is_file()
    assert "/preview/" in (project / ".gitignore").read_text(encoding="utf-8").splitlines()
    run("build", "--drafts")
    assert (output / "posts/a-b/index.html").is_file()
    run("build")
    assert snapshot(output) == original, "Draft changes leaked into the published site"
    bad = content / "bad.md"
    bad.write_text('---\ntitle: Private\ndate: 2024-03-02\ndraft: !!str "false"\n---\nSecret', encoding="utf-8")
    assert "[draft]" in run("build", good=False)
    assert snapshot(output) == original, "Invalid draft metadata replaced the published site"
    bad.write_text("---\ntitle: Missing\ndate: 2024-03-02\n---\n[oops](/#unknown)", encoding="utf-8")
    collision = public / "theme.css"
    collision.touch()
    errors = run("check", good=False)
    assert "bad.md:5 [link]" in errors and "duplicate destination: theme.css" in errors
    collision.unlink()
    run("build", good=False)
    assert snapshot(output) == original
    bad.unlink()
    foreign = project / "foreign"
    foreign.mkdir()
    (foreign / "sentinel").write_text("preserved", encoding="utf-8")
    run("build", "--output", "foreign", good=False)
    assert (foreign / "sentinel").read_text(encoding="utf-8") == "preserved"
    for target in (".", "..", "content", "public", "site.sexp"):
        run("build", "--force", "--output", target, good=False)
    if os.name == "posix":
        (public / "leak").symlink_to("../site.sexp")
        run("check", good=False)
        (public / "leak").unlink()
        (project / "alias").symlink_to("foreign", target_is_directory=True)
        run("build", "--force", "--output", "alias/out", good=False)
        assert not (foreign / "out").exists()
    if sys.platform == "darwin" and Path("/tmp").is_symlink():
        with TemporaryDirectory(prefix="ichor-macos-", dir="/tmp") as tmp:
            run("build", "--output", tmp)
            assert snapshot(Path(tmp)) == original
    run("init", "empty", "--bare")
    run("build", "--root", "empty", "--output", "out")
    assert "No published posts" in (project / "empty/out/index.html").read_text(encoding="utf-8")
    assert snapshot(output) == original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, default=Path("bin/ichor"), nargs="?")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="ichor-site-") as tmp:
        exercise(args.binary.resolve(strict=True), Path(tmp).resolve())
    print("Passed CLI, preview, HTML links, feeds, sitemap, assets and output safety")


if __name__ == "__main__":
    main()

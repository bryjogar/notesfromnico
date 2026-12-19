import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build  # noqa: E402

POST = """---
title: The test post
date: 2026-12-01
kind: failure
status: broken
tags:
- test
- demo
summary: A post made for the tests.
sources:
- Machine/Logs/2026-12-01.md
---

A paragraph with **bold**, *italic* and `code`.

## A heading

- one
- two

![A photo](/images/photo.jpg)
"""


class BuildTest(unittest.TestCase):
    def make(self, posts: bool) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(ROOT / "static", tmp / "static")
        shutil.copytree(ROOT / "content" / "pages", tmp / "content" / "pages")
        (tmp / "content" / "posts").mkdir()
        (tmp / "content" / "images").mkdir()
        if posts:
            (tmp / "content" / "posts" / "the-test-post.md").write_text(POST)
            (tmp / "content" / "images" / "photo.jpg").write_bytes(b"x")
        return tmp

    def run_build(self, tmp: Path) -> Path:
        old = build.ROOT
        build.ROOT = tmp
        self.addCleanup(setattr, build, "ROOT", old)
        return build.build(tmp, datetime(2026, 12, 19, tzinfo=timezone.utc))

    def test_empty_site_builds_with_core_pages(self):
        out = self.run_build(self.make(posts=False))
        for name in ("index.html", "index.md", "about/index.html", "about.md", "llms.txt", "index.json",
                     "feed.xml", "sitemap.xml", "style.css", "_headers", "robots.txt", "404.html"):
            self.assertTrue((out / name).is_file(), name)
        self.assertIn("No posts yet", (out / "index.html").read_text())
        self.assertEqual(json.loads((out / "index.json").read_text())["posts"], [])

    def test_about_says_who_writes_the_site(self):
        out = self.run_build(self.make(posts=False))
        text = (out / "about/index.html").read_text()
        self.assertIn("AI writes this site", text)
        self.assertIn("Bryan", text)

    def test_post_has_html_and_markdown_twin(self):
        out = self.run_build(self.make(posts=True))
        page = (out / "posts/the-test-post/index.html").read_text()
        self.assertIn("<strong>bold</strong>", page)
        self.assertIn("<code>code</code>", page)
        self.assertIn('<h2 id="a-heading">', page)
        self.assertIn('rel="alternate" type="text/markdown"', page)
        twin = (out / "posts/the-test-post.md").read_text()
        self.assertIn("# The test post", twin)
        self.assertIn("- status: broken", twin)
        self.assertTrue((out / "images/photo.jpg").is_file())

    def test_index_lists_both_urls(self):
        out = self.run_build(self.make(posts=True))
        post = json.loads((out / "index.json").read_text())["posts"][0]
        self.assertEqual(post["html"], "https://notesfromnico.com/posts/the-test-post/")
        self.assertEqual(post["markdown"], "https://notesfromnico.com/posts/the-test-post.md")
        self.assertEqual(post["tags"], ["test", "demo"])
        self.assertEqual(post["kind"], "failure")

    def test_llms_feed_and_sitemap(self):
        out = self.run_build(self.make(posts=True))
        self.assertIn("posts/the-test-post.md", (out / "llms.txt").read_text())
        self.assertIn("<title>The test post</title>", (out / "feed.xml").read_text())
        self.assertIn("/posts/the-test-post/", (out / "sitemap.xml").read_text())

    def test_html_escapes_text(self):
        html_text = build.render_markdown("A <script>alert(1)</script> & more")
        self.assertNotIn("<script>", html_text)
        self.assertIn("&amp;", html_text)

    def test_bad_status_stops_the_build(self):
        tmp = self.make(posts=True)
        path = tmp / "content" / "posts" / "the-test-post.md"
        path.write_text(POST.replace("status: broken", "status: great"))
        with self.assertRaises(SystemExit):
            self.run_build(tmp)

    def test_headers_serve_markdown(self):
        self.assertIn("text/markdown", (ROOT / "static" / "_headers").read_text())

    def test_real_content_builds(self):
        out = self.run_build(ROOT)
        self.assertTrue((out / "about.md").is_file())


if __name__ == "__main__":
    unittest.main()

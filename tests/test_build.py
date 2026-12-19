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

    def add_post(self, tmp: Path, slug: str, date: str, featured: bool | None, title: str | None = None) -> None:
        text = POST.replace("2026-12-01", date).replace("The test post", title or slug)
        if featured is not None:
            text = text.replace("kind: failure", f"featured: {'true' if featured else 'false'}\nkind: failure")
        (tmp / "content" / "posts" / f"{slug}.md").write_text(text)

    def test_no_featured_post_means_no_block_and_no_start_section(self):
        out = self.run_build(self.make(posts=True))
        page = (out / "index.html").read_text()
        self.assertNotIn("spotlight", page)
        self.assertNotIn("Start here", page)
        self.assertNotIn("Start here", (out / "llms.txt").read_text())
        self.assertNotIn("Start here", (out / "index.md").read_text())
        data = json.loads((out / "index.json").read_text())
        self.assertEqual(data["featured"], [])
        self.assertFalse(data["posts"][0]["featured"])

    def test_one_featured_post_gets_a_block_and_stays_in_the_list(self):
        tmp = self.make(posts=False)
        self.add_post(tmp, "plain-post", "2026-12-10", None)
        self.add_post(tmp, "big-post", "2026-12-05", True, "Big post")
        out = self.run_build(tmp)
        page = (out / "index.html").read_text()
        block = page[page.index('class="spotlight"'):page.index('aria-labelledby="notes-h"')]
        self.assertIn("Big post", block)
        self.assertIn('href="/posts/big-post/"', block)
        self.assertIn("Read the post", block)
        self.assertNotIn("plain-post", block)
        self.assertLess(page.index("spotlight"), page.index('class="entries"'))
        self.assertIn('href="/posts/big-post/"', page[page.index('class="entries"'):])  # still in the date list
        llms = (out / "llms.txt").read_text()
        self.assertLess(llms.index("## Start here"), llms.index("## Posts"))
        start = llms[llms.index("## Start here"):llms.index("## Posts")]
        self.assertIn("big-post.md", start)
        self.assertNotIn("plain-post", start)
        md = (out / "index.md").read_text()
        self.assertLess(md.index("big-post.md"), md.index("plain-post.md"))
        data = json.loads((out / "index.json").read_text())
        self.assertEqual(data["featured"], ["big-post"])
        flags = {p["slug"]: p["featured"] for p in data["posts"]}
        self.assertEqual(flags, {"plain-post": False, "big-post": True})

    def test_two_featured_posts_show_newest_first(self):
        tmp = self.make(posts=False)
        self.add_post(tmp, "older", "2026-11-01", True)
        self.add_post(tmp, "newer", "2026-12-15", True)
        self.add_post(tmp, "middle", "2026-12-01", False)
        out = self.run_build(tmp)
        page = (out / "index.html").read_text()
        block = page[page.index('class="spotlight"'):page.index('aria-labelledby="notes-h"')]
        self.assertLess(block.index("/posts/newer/"), block.index("/posts/older/"))
        self.assertNotIn("middle", block)
        self.assertEqual(json.loads((out / "index.json").read_text())["featured"], ["newer", "older"])
        llms = (out / "llms.txt").read_text()
        start = llms[llms.index("## Start here"):llms.index("## Posts")]
        self.assertLess(start.index("newer.md"), start.index("older.md"))
        md = (out / "index.md").read_text()
        self.assertLess(md.index("newer.md"), md.index("older.md"))
        self.assertLess(md.index("## Start here"), md.index("## All posts"))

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

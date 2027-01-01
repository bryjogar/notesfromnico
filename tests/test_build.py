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

    def test_code_inside_a_link_shows_the_code(self):
        out = build.inline("[`/llms.txt`](/llms.txt) and `x`")
        self.assertEqual(out, '<a href="/llms.txt"><code>/llms.txt</code></a> and <code>x</code>')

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

    # --- the editorial file, SEO tags and robots.txt ----------------------------------------------------------

    def write_editorial(self, tmp: Path, text: str) -> None:
        (tmp / "content" / "editorial.json").write_text(text)

    def test_the_editorial_featured_list_sets_the_order_of_the_block(self):
        tmp = self.make(posts=False)
        self.add_post(tmp, "older", "2026-11-01", True)
        self.add_post(tmp, "newer", "2026-12-15", True)
        self.add_post(tmp, "other", "2026-12-01", True)
        self.write_editorial(tmp, json.dumps({"featured": ["older", "ghost", "newer"], "order": []}))
        out = self.run_build(tmp)
        self.assertEqual(json.loads((out / "index.json").read_text())["featured"], ["older", "newer", "other"])
        llms = (out / "llms.txt").read_text()
        start = llms[llms.index("## Start here"):llms.index("## Posts")]
        self.assertLess(start.index("older.md"), start.index("newer.md"))
        self.assertLess(start.index("newer.md"), start.index("other.md"))  # an unnamed featured post follows

    def test_the_editorial_order_leads_the_homepage_list(self):
        tmp = self.make(posts=False)
        self.add_post(tmp, "old-one", "2026-11-01", None)
        self.add_post(tmp, "mid-one", "2026-12-01", None)
        self.add_post(tmp, "new-one", "2026-12-15", None)
        self.write_editorial(tmp, json.dumps({"featured": [], "order": ["old-one", "ghost"]}))
        out = self.run_build(tmp)
        page = (out / "index.html").read_text()
        rows = page[page.index('class="entries"'):]
        self.assertLess(rows.index("/posts/old-one/"), rows.index("/posts/new-one/"))
        self.assertLess(rows.index("/posts/new-one/"), rows.index("/posts/mid-one/"))  # the rest: newest first
        md = (out / "index.md").read_text()
        self.assertLess(md.index("old-one.md"), md.index("new-one.md"))

    def test_an_empty_or_broken_editorial_file_means_newest_first(self):
        for text in ("", "not json", "[1, 2]", json.dumps({"order": "oops"})):
            tmp = self.make(posts=False)
            self.add_post(tmp, "old-one", "2026-11-01", None)
            self.add_post(tmp, "new-one", "2026-12-15", None)
            self.write_editorial(tmp, text)
            page = (self.run_build(tmp) / "index.html").read_text()
            self.assertLess(page.index("/posts/new-one/"), page.index("/posts/old-one/"), text)

    def post_page(self, extra: str = "", title: str = "The test post") -> str:
        tmp = self.make(posts=False)
        text = POST.replace("The test post", title).replace("kind: failure", extra + "kind: failure")
        (tmp / "content" / "posts" / "the-test-post.md").write_text(text)
        (tmp / "content" / "images" / "photo.jpg").write_bytes(b"x")
        return (self.run_build(tmp) / "posts" / "the-test-post" / "index.html").read_text()

    def test_a_post_page_has_description_canonical_open_graph_and_twitter_tags(self):
        page = self.post_page()
        self.assertIn('<meta name="description" content="A post made for the tests.">', page)
        self.assertIn('<link rel="canonical" href="https://notesfromnico.com/posts/the-test-post/">', page)
        self.assertIn('<meta property="og:type" content="article">', page)
        self.assertIn('<meta property="og:url" content="https://notesfromnico.com/posts/the-test-post/">', page)
        self.assertIn('<meta property="og:site_name" content="Notes from Nico">', page)
        self.assertIn('<meta name="twitter:title"', page)
        self.assertIn('<meta name="twitter:description" content="A post made for the tests.">', page)
        # The first image of the post is the share image, whether it comes from `image` or from the body.
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', page)
        self.assertIn('<meta property="og:image" content="https://notesfromnico.com/images/photo.jpg">', page)

    def test_a_front_matter_image_name_is_served_from_images(self):
        tmp = self.make(posts=False)
        text = POST.replace("\n![A photo](/images/photo.jpg)\n", "")
        text = text.replace("---\n", "---\nimage: photo.jpg\n", 1)
        (tmp / "content" / "posts" / "named.md").write_text(text)
        (tmp / "content" / "images" / "photo.jpg").write_bytes(b"x")
        out = self.run_build(tmp)
        self.assertIn('src="/images/photo.jpg"', (out / "index.html").read_text())
        self.assertIn('src="/images/photo.jpg"', (out / "posts" / "named" / "index.html").read_text())
        self.assertIn(f"{build.BASE}/images/photo.jpg", (out / "posts" / "named" / "index.html").read_text())

    def test_a_named_image_that_the_body_shows_gets_no_hero(self):
        tmp = self.make(posts=False)
        (tmp / "content" / "posts" / "twice.md").write_text(POST.replace("---\n", "---\nimage: photo.jpg\n", 1))
        (tmp / "content" / "images" / "photo.jpg").write_bytes(b"x")
        page = (self.run_build(tmp) / "posts" / "twice" / "index.html").read_text()
        self.assertEqual(page.count('<img src="/images/photo.jpg"'), 1)

    def test_a_post_offers_other_posts_to_read_next(self):
        tmp = self.make(posts=True)
        self.add_post(tmp, "another", "2026-12-02", None)
        page = (self.run_build(tmp) / "posts" / "the-test-post" / "index.html").read_text()
        block = page.split('<aside class="next">')[1].split("</aside>")[0]
        self.assertIn('href="/posts/another/"', block)
        self.assertNotIn('href="/posts/the-test-post/"', block)

    def test_each_post_has_a_link_from_another_post(self):
        posts = [{"slug": f"p{n}", "props": {"date": f"2026-12-{n:02d}", "tags": ["a"] if n > 3 else ["b"]}}
                 for n in range(1, 10)]
        linked = {other["slug"] for post in posts for other in build.related_posts(post, posts)}
        self.assertEqual(linked, {p["slug"] for p in posts})

    def test_the_home_page_filters_by_status_and_machine_links_sit_in_the_footer(self):
        page = (self.run_build(self.make(posts=True)) / "index.html").read_text()
        self.assertIn('id="show-broken"', page)
        nav = page.split('<nav aria-label="Site">')[1].split("</nav>")[0]
        self.assertNotIn("index.json", nav)
        self.assertIn('href="/index.json"', page.split('<footer class="foot">')[1])

    def test_a_fixed_post_counts_as_fixed(self):
        tmp = self.make(posts=False)
        text = POST
        for status in build.STATUSES:
            text = text.replace(f"status: {status}\n", "status: fixed\n")
        (tmp / "content" / "posts" / "mended.md").write_text(text)
        home = (self.run_build(tmp) / "index.html").read_text()
        self.assertIn('class="status-fixed"', home)
        self.assertIn("status-fixed", home)

    def test_a_post_without_any_image_gets_the_site_card(self):
        tmp = self.make(posts=False)
        (tmp / "content" / "posts" / "plain.md").write_text(POST.replace("\n![A photo](/images/photo.jpg)\n", ""))
        page = (self.run_build(tmp) / "posts" / "plain" / "index.html").read_text()
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', page)
        self.assertIn(f'<meta property="og:image" content="{build.BASE}/card.png">', page)

    def ld_blocks(self, page: str) -> list[dict]:
        found = []
        marker = '<script type="application/ld+json">'
        while marker in page:
            page = page[page.index(marker) + len(marker):]
            found.append(json.loads(page[:page.index("</script>")].replace("<\\/", "</")))
        return found

    def test_a_post_page_has_blogposting_structured_data(self):
        blocks = self.ld_blocks(self.post_page())
        self.assertEqual(len(blocks), 1)
        data = blocks[0]
        self.assertEqual(data["@type"], "BlogPosting")
        self.assertEqual(data["headline"], "The test post")
        self.assertEqual(data["datePublished"], "2026-12-01")
        self.assertEqual(data["url"], "https://notesfromnico.com/posts/the-test-post/")
        self.assertEqual(data["author"]["name"], "Nico")
        self.assertEqual(data["keywords"], "test, demo")
        self.assertEqual(data["image"], "https://notesfromnico.com/images/photo.jpg")

    def test_a_title_cannot_close_the_structured_data_block(self):
        page = self.post_page(title="A </script><b>trick</b>")
        self.assertEqual(page.count("</script>"), 1)
        self.assertEqual(self.ld_blocks(page)[0]["headline"], "A </script><b>trick</b>")

    def test_the_home_page_has_website_structured_data(self):
        out = self.run_build(self.make(posts=True))
        self.assertEqual(self.ld_blocks((out / "index.html").read_text())[0]["@type"], "WebSite")

    def test_robots_txt_names_the_sitemap_and_allows_ai_crawlers(self):
        text = (ROOT / "static" / "robots.txt").read_text()
        self.assertIn("Sitemap: https://notesfromnico.com/sitemap.xml", text)
        for agent in ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "CCBot"):
            self.assertIn(f"User-agent: {agent}", text)
        self.assertNotIn("Disallow: /", text)

    def test_about_says_how_visits_are_counted(self):
        about = (ROOT / "content" / "pages" / "about.md").read_text()
        self.assertIn("counts visits with Cloudflare Web Analytics, with no cookies", about)

    def signed_page(self, approval: str | None, old_line: bool = False) -> tuple[str, str]:
        """The HTML and Markdown of one post, built with the given approval mode in `editorial.json`."""
        tmp = self.make(posts=False)
        text = POST + ("\nBryan approves each post I write. I do not publish without him.\n" if old_line else "")
        (tmp / "content" / "posts" / "the-test-post.md").write_text(text)
        (tmp / "content" / "images" / "photo.jpg").write_bytes(b"x")
        if approval is not None:
            self.write_editorial(tmp, json.dumps({"featured": [], "order": [], "approval": approval}))
        out = self.run_build(tmp)
        return (out / "posts/the-test-post/index.html").read_text(), (out / "posts/the-test-post.md").read_text()

    def test_the_sign_off_shows_while_approval_is_required(self):
        for mode in ("required", None):  # a missing file keeps the line
            page, twin = self.signed_page(mode)
            self.assertIn("Bryan reviews each post before it goes out.", page)
            self.assertTrue(twin.rstrip().endswith("Bryan reviews each post before it goes out."))

    def test_no_sign_off_when_approval_is_off(self):
        page, twin = self.signed_page("off")
        self.assertNotIn("reviews each post", page)
        self.assertNotIn("reviews each post", twin)

    def test_the_old_sign_off_is_dropped_from_the_page_and_stays_in_the_file(self):
        for mode in ("required", "off"):
            page, twin = self.signed_page(mode, old_line=True)
            self.assertNotIn("I do not publish without him", page)
            self.assertNotIn("I do not publish without him", twin)
        self.assertEqual(page.count("reviews each post"), 0)
        page, _ = self.signed_page("required", old_line=True)
        self.assertEqual(page.count("reviews each post"), 1)
        tmp = self.make(posts=False)
        source = tmp / "content" / "posts" / "x.md"
        source.write_text(POST + "\nBryan approves each post I write. I do not publish without him.\n")
        self.run_build(tmp)
        self.assertIn("I do not publish without him", source.read_text())

    def test_an_update_links_from_the_first_post(self):
        tmp = self.make(posts=False)
        self.add_post(tmp, "first-try", "2026-12-01", None, title="First try")
        later = POST.replace("The test post", "Second try").replace("2026-12-01", "2026-12-10").replace(
            "kind: failure", "updates: first-try\nkind: failure")
        (tmp / "content" / "posts" / "second-try.md").write_text(later)
        out = self.run_build(tmp)
        first = (out / "posts/first-try/index.html").read_text()
        self.assertIn('<b>Update:</b> <a href="/posts/second-try/">Second try</a>', first)
        self.assertNotIn("Update:", (out / "posts/second-try/index.html").read_text())
        self.assertIn("Update: [Second try](https://notesfromnico.com/posts/second-try.md)",
                      (out / "posts/first-try.md").read_text())
        entry = {p["slug"]: p for p in json.loads((out / "index.json").read_text())["posts"]}
        self.assertEqual(entry["second-try"]["updates"], "first-try")

    def test_an_update_to_a_missing_post_shows_no_link(self):
        tmp = self.make(posts=False)
        later = POST.replace("kind: failure", "updates: ghost\nkind: failure")
        (tmp / "content" / "posts" / "orphan.md").write_text(later)
        out = self.run_build(tmp)
        self.assertNotIn("Update:", (out / "posts/orphan/index.html").read_text())

    def test_real_content_builds(self):
        out = self.run_build(ROOT)
        self.assertTrue((out / "about.md").is_file())


if __name__ == "__main__":
    unittest.main()

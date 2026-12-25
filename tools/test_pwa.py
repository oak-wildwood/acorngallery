#!/usr/bin/env python3
"""Tests for acorns that are apps: python3 tools/test_pwa.py"""
import contextlib, io, json, pathlib, re, shutil, tempfile, unittest
from unittest import mock

import app_icons, build, privacy, pwa

ICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" fill="#123456"/></svg>'
PNGS = {name: b"\x89PNG " + name.encode() for name, *_ in app_icons.ICONS}


class App(unittest.TestCase):
    """Runs on a made-up site/ with published "alpha" and draft "gamma"."""

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(dir=build.ROOT))
        self.addCleanup(shutil.rmtree, self.tmp)
        site = self.tmp / "site"
        for module in (build, privacy):
            self.addCleanup(setattr, module, "SITE", module.SITE)
            module.SITE = site
        patch = mock.patch.object(app_icons, "draw", return_value=PNGS)  # no Chrome needed here
        self.draw = patch.start()
        self.addCleanup(patch.stop)
        for name, published in (("alpha", True), ("gamma", False)):
            d = site / name
            d.mkdir(parents=True)
            (d / "index.html").write_text(f'<!doctype html><head><link rel="manifest" href="manifest.webmanifest"><title>{name}</title></head><body></body>')
            (d / "manifest.webmanifest").write_text(json.dumps({"name": name, "start_url": "./", "icons": [{"src": "icon.svg"}]}))
            (d / "icon.svg").write_text(ICON)
            (d / "my photo.jpg").write_bytes(b"jpg")
            (d / "acorn.json").write_text(json.dumps({"gathered": "2026-12-01", "published": published}))

    def quiet(self, f, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            f(*args)
        return out.getvalue()

    def acorn(self, name="alpha"):
        out = self.tmp / "out"
        self.quiet(build.build_acorn, name, out, build.config())
        return out

    def test_off_by_default_and_cleans_up(self):
        out = self.acorn()
        self.assertNotIn("serviceWorker", (out / "index.html").read_text())
        self.assertIn("unregister", (out / "sw.js").read_text())
        self.assertNotIn("/sw.js", (out / "_headers").read_text())
        self.assertFalse((out / "app-icon-192.png").exists())

    def test_on_adds_worker_icons_and_headers(self):
        self.quiet(pwa.save, "alpha", True)
        out = self.acorn()
        page, sw, headers = [(out / f).read_text() for f in ("index.html", "sw.js", "_headers")]
        self.assertIn("serviceWorker.register('sw.js')", page)
        self.assertEqual(page.count('rel="apple-touch-icon"'), 1)
        files = json.loads(re.search(r"const FILES = (\[.*?\]);", sw)[1])
        self.assertIn("./", files)
        self.assertIn("my%20photo.jpg", files)
        for f in ("_headers", "404.html", "robots.txt", "index.html", "sw.js", "acorn.json", "preview.jpg"):
            self.assertNotIn(f, files)
        self.assertNotIn("{{", sw)
        icons = json.loads((out / "manifest.webmanifest").read_text())["icons"]
        self.assertEqual({i.get("sizes") for i in icons[:3]}, {"192x192", "512x512"})
        page_rule, sw_rule = headers.split("\n/sw.js\n")
        self.assertIn("connect-src 'none'", page_rule)  # the page keeps the browser-only data rule
        self.assertTrue(sw_rule.startswith("  ! Content-Security-Policy\n"))

    def test_the_version_follows_the_content(self):
        self.quiet(pwa.save, "alpha", True)
        version = lambda: re.search(r'VERSION = "(\w+)"', (self.acorn() / "sw.js").read_text())[1]
        first = version()
        self.assertEqual(version(), first)
        page = build.SITE / "alpha" / "index.html"
        page.write_text(page.read_text().replace("<body>", "<body>New"))
        self.assertNotEqual(version(), first)

    def test_without_chrome_it_still_works_offline(self):
        self.quiet(pwa.save, "alpha", True)
        self.draw.side_effect = RuntimeError("no Chrome")
        out = self.acorn()
        self.assertIn("addAll", (out / "sw.js").read_text())
        self.assertEqual(json.loads((out / "manifest.webmanifest").read_text())["icons"], [{"src": "icon.svg"}])

    def test_the_studio_never_gets_an_offline_worker(self):
        self.quiet(pwa.save, "gamma", True)
        out = self.tmp / "studio"
        self.quiet(build.build_studio, out, build.config())
        self.assertEqual(list(out.rglob("sw.js")), [])
        self.assertNotIn("serviceWorker", (out / "gamma" / "index.html").read_text())

    def test_the_home_page_gets_no_app_files(self):
        out = self.tmp / "home"
        self.quiet(build.build_home, out, build.config())
        self.assertEqual([p.name for p in out.rglob("*") if p.name.startswith("acorn-") or p.name == "sw.js"], [])

    def test_off_restores_the_file_and_the_stamp_survives(self):
        path = build.SITE / "alpha" / "acorn.json"
        meta, mark = json.loads(path.read_text()), privacy.fingerprint("alpha")
        self.quiet(pwa.save, "alpha", True)
        self.assertEqual(privacy.fingerprint("alpha"), mark)
        self.quiet(pwa.save, "alpha", False)
        self.assertEqual(json.loads(path.read_text()), meta)

    def test_acorns_that_cannot_be_apps_are_refused(self):
        with self.assertRaises(SystemExit):
            pwa.save("nope", True)
        (build.SITE / "alpha" / "sw.js").write_text("")
        with self.assertRaises(SystemExit):
            pwa.save("alpha", True)
        (build.SITE / "alpha" / "sw.js").unlink()
        (build.SITE / "alpha" / "icon.svg").unlink()
        with self.assertRaises(SystemExit):
            pwa.save("alpha", True)

    def test_a_value_that_is_not_true_or_false_stops_the_build(self):
        for value in ("yes", 1, None):
            (build.SITE / "alpha" / "acorn.json").write_text(json.dumps({"pwa": value}))
            with self.subTest(value), self.assertRaises(SystemExit):
                build.acorns()


if __name__ == "__main__":
    unittest.main()

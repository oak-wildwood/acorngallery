#!/usr/bin/env python3
"""Tests for unlisted acorns: python3 tools/test_listing.py"""
import contextlib, io, json, pathlib, shutil, tempfile, unittest

import build, feature, listing, privacy


class Unlisted(unittest.TestCase):
    """Runs on a made-up site/ with three acorns: listed "alpha", listed "beta" and draft "gamma"."""

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(dir=build.ROOT))
        self.addCleanup(shutil.rmtree, self.tmp)
        site = self.tmp / "site"
        for module, name, value in ((build, "SITE", site), (privacy, "SITE", site),
                                    (feature, "FILE", site / "featured.json")):
            self.addCleanup(setattr, module, name, getattr(module, name))
            setattr(module, name, value)
        for i, (name, published) in enumerate((("alpha", True), ("beta", True), ("gamma", False)), 1):
            (site / name).mkdir(parents=True)
            (site / name / "index.html").write_text(f"<!doctype html><title>{name}</title><body></body>")
            (site / name / "preview.jpg").write_bytes(b"jpg")
            self.write(name, {"blurb": f"About {name}.", "gathered": f"2026-12-0{i}", "published": published})

    def write(self, name, meta):
        (build.SITE / name / "acorn.json").write_text(json.dumps(meta))

    def quiet(self, f, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            f(*args)
        return out.getvalue()

    def home(self):
        out = self.tmp / "home"
        self.quiet(build.build_home, out, build.config())
        return (out / "index.html").read_text(), sorted(p.name for p in (out / "previews").glob("*"))

    def test_home_page_leaves_it_out_completely(self):
        self.quiet(listing.save, "beta", True)
        page, previews = self.home()
        self.assertIn("About alpha.", page)
        self.assertNotIn("beta", page)
        self.assertEqual(previews, ["alpha.jpg"])

    def test_it_stays_published(self):
        self.quiet(listing.save, "beta", True)
        self.assertEqual({a["name"] for a in build.published()}, {"alpha", "beta"})

    def test_listing_again_restores_the_file(self):
        before = json.loads((build.SITE / "beta" / "acorn.json").read_text())
        self.quiet(listing.save, "beta", True)
        self.quiet(listing.save, "beta", False)
        self.assertEqual(json.loads((build.SITE / "beta" / "acorn.json").read_text()), before)

    def test_the_privacy_stamp_survives(self):
        before = privacy.fingerprint("beta")
        self.quiet(listing.save, "beta", True)
        self.assertEqual(privacy.fingerprint("beta"), before)

    def test_it_cannot_be_featured(self):
        self.quiet(feature.save, "beta")
        self.assertIn("featured acorn", self.quiet(listing.save, "beta", True))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(build.featured())
        with self.assertRaises(SystemExit):
            feature.save("beta")

    def test_drafts_and_unknown_names_are_refused(self):
        for name in ("gamma", "nope"):
            with self.subTest(name), self.assertRaises(SystemExit):
                listing.save(name, True)

    def test_a_value_that_is_not_true_or_false_stops_the_build(self):
        for value in ("yes", "true", 1, None):
            self.write("beta", {"unlisted": value})
            with self.subTest(value), self.assertRaises(SystemExit):
                build.acorns()


if __name__ == "__main__":
    unittest.main()

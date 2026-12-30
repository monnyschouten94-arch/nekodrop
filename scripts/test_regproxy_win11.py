# SPDX-License-Identifier: GPL-2.0-only
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import regproxy_win11 as lab


class Win11Inf(unittest.TestCase):
    def setUp(self):
        self.source = lab.INF.read_text(encoding="ascii")

    def test_only_target_service_and_unused_name_change(self):
        variant = lab.render(self.source)
        self.assertEqual(variant.count("NTamd64.10.0.1..22000"), 2)
        self.assertNotIn(lab.OLD, variant)
        self.assertNotIn("WudfRdDisplayName", variant)
        start = "[RegProxy.NT.Services]\n"
        end = "[RegProxy.NT.Wdf]\n"
        prefix, rest = variant.split(start)
        service, suffix = rest.split(end)
        self.assertEqual(service, "Include = WUDFRD.inf\nNeeds = WUDFRD.NT.Services\n\n")
        # Compare every other line, including ClassInstall32, ACLs and all PCI IDs.
        before, after = self.source.split(start)
        self.assertEqual(prefix.replace(lab.NEW, lab.OLD), before)
        expected = after.split(end)[1].splitlines(keepends=True)
        self.assertEqual(suffix, "".join(s for s in expected if not s.startswith("WudfRdDisplayName =")))

    def test_windows_line_endings(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / lab.INF.name
            crlf = self.source.replace("\n", "\r\n").encode("ascii")
            source.write_bytes(crlf)
            with mock.patch.object(lab, "INF", source):
                output = lab.write_fixture(Path(tmp) / "offline")
                self.assertEqual(output.read_bytes(), lab.render(self.source).encode("ascii"))
            self.assertEqual(source.read_bytes(), crlf)

    def test_refuse_source_drift(self):
        for changed in (
            self.source.replace("ErrorControl  = 1", "ErrorControl  = 2"),
            self.source.replace("[RegProxy.NT.Wdf]", "AddReg = Extra\n[RegProxy.NT.Wdf]"),
            self.source + "[RegProxy.NT.Services]\n",
            self.source + "[manufacturer] ; duplicate\n",
            self.source + "Other = %WudfRdDisplayName%\n",
            self.source + "[Models.NTamd64]\n",
            self.source.replace("WudfRdDisplayName =", "OtherName ="),
            self.source.replace("...19041", "...22000"),
            lab.render(self.source),
        ):
            with self.subTest(), self.assertRaises(ValueError):
                lab.render(changed)

    def test_refuse_new_folder_inside_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / "repo"
            (root / "driver").mkdir(parents=True)
            with mock.patch.object(lab, "ROOT", root):
                for name in ("repo", "REPO"):
                    alias = root.with_name(name)
                    if alias.exists() and alias.samefile(root):
                        with self.subTest(name=name), self.assertRaises(ValueError):
                            lab.write_fixture(alias / "driver" / "win11-fixture")
            self.assertFalse((root / "driver" / "win11-fixture").exists())

    def test_new_directory_only(self):
        original = lab.INF.read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "offline"
            output = lab.write_fixture(directory)
            self.assertEqual(list(directory.iterdir()), [directory / lab.INF.name])
            self.assertEqual(output.read_bytes(), lab.render(self.source).encode("ascii"))
            with self.assertRaises(FileExistsError):
                lab.write_fixture(directory)
        self.assertEqual(lab.INF.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()

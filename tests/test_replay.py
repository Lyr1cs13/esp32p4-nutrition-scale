# SPDX-License-Identifier: AGPL-3.0-only
import csv
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import replay


class FirmwareReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.program = replay.build(Path(cls.tmp.name))
        cls.items = ["beef:180", "potato:120"]

    def test_raw_table(self):
        result = replay.predict(self.program, "raw", self.items)
        self.assertEqual(result["cooked_weight_g"], 300)
        self.assertAlmostEqual(result["cooked_energy_kcal"], 305.64, places=2)

    def test_cooked_reference(self):
        result = replay.predict(self.program, "steam", self.items)
        self.assertAlmostEqual(result["cooked_weight_g"], 284.082, places=2)
        self.assertAlmostEqual(result["cooked_protein_g"], 34.311, places=2)

    def test_all_methods(self):
        for method in replay.METHODS:
            with self.subTest(method=method):
                row = replay.predict(self.program, method, self.items)
                self.assertEqual(len(row), 11)
                energy = 4 * row["cooked_protein_g"] + 9 * row["cooked_fat_g"] + 4 * row["cooked_carbohydrate_g"]
                self.assertAlmostEqual(row["cooked_energy_kcal"], energy, delta=0.01)

    def test_invalid_input(self):
        for items in ([], ["apple:0"], ["apple:-1"], ["apple:nan"], ["apple:inf"],
                      ["apple:7g"], ["unknown:12"], ["apple:10"] * 5):
            with self.subTest(items=items):
                self.assertEqual(subprocess.run([*self.program, "raw", *items]).returncode, 2)

    def test_invalid_pack(self):
        exe, blob = self.program
        broken = blob.with_name("broken.bin")
        broken.write_bytes(blob.read_bytes()[:128])
        self.assertEqual(subprocess.run([exe, broken, "steam", *self.items]).returncode, 1)


class ProjectLayout(unittest.TestCase):
    def test_partitions(self):
        cursor = 0
        with (ROOT / "partitions.csv").open() as f:
            for row in csv.reader(f, skipinitialspace=True):
                if not row or row[0].startswith("#"):
                    continue
                offset = int(row[3], 0) if row[3].strip() else cursor
                size = int(row[4], 0)
                self.assertGreaterEqual(offset, cursor)
                if row[0].strip() == "yolo_model":
                    self.assertLessEqual((ROOT / "models/food_yolo.espdl").stat().st_size, size)
                cursor = offset + size
        self.assertEqual(cursor, 32 * 1024**2)

    def test_upload_mapping(self):
        app = (ROOT / "main/main.c").read_text(encoding="utf8")
        fields = re.findall(r"record\.(cooked_\w+) = meal->outputs\[(\d+)\]", app)
        self.assertEqual(fields, [(name, str(i)) for i, name in enumerate(replay.MODEL_NAMES)])
        cloud = (ROOT / "components/cloud_upload/src/cloud_upload.c").read_text(encoding="utf8")
        for name in replay.MODEL_NAMES:
            self.assertIn(f'"{name}", record->{name}', cloud)

    def test_offline_defaults(self):
        for file in ROOT.glob("sdkconfig.defaults*"):
            self.assertNotRegex(file.read_text(), r"(?m)^CONFIG_AI_SCALE_CLOUD_")
        config = (ROOT / "components/cloud_upload/Kconfig").read_text()
        self.assertRegex(config, r"config AI_SCALE_CLOUD_UPLOAD_ENABLED\s+bool [^\n]+\s+default n")
        self.assertNotRegex(config, r'default "[^"]+"')


if __name__ == "__main__":
    unittest.main()

import io
import json
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import unittest

from fatepal_bazi_check import check, check_columns, check_csv, main


def statuses(report):
    return {item["rule"]: item["status"] for item in report["checks"]}


class PillarTests(unittest.TestCase):
    def test_delimiters(self):
        same = check("甲子丙寅丙申戊子")
        self.assertTrue(same["ok"])
        for sep in [" ", "、", "，", ", ", "\t", "  "]:
            self.assertEqual(check(sep.join(same["pillars"])), same)

    def test_all_ganzhi(self):
        stems = "甲乙丙丁戊己庚辛壬癸"
        branches = "子丑寅卯辰巳午未申酉戌亥"
        pairs = {stems[i % 10] + branches[i % 12] for i in range(60)}
        for s in stems:
            for b in branches:
                result = check_columns([s + b, "丙寅", "丙申", "戊子"])
                self.assertEqual(statuses(result)["year"] == "pass", s+b in pairs)

    def test_complete_month_and_hour_tables(self):
        # The five rows are independent literal reference sequences.
        rows = [
            ("甲子", "丙丁戊己庚辛壬癸甲乙丙丁", "甲乙丙丁戊己庚辛壬癸甲乙"),
            ("乙丑", "戊己庚辛壬癸甲乙丙丁戊己", "丙丁戊己庚辛壬癸甲乙丙丁"),
            ("丙寅", "庚辛壬癸甲乙丙丁戊己庚辛", "戊己庚辛壬癸甲乙丙丁戊己"),
            ("丁卯", "壬癸甲乙丙丁戊己庚辛壬癸", "庚辛壬癸甲乙丙丁戊己庚辛"),
            ("戊辰", "甲乙丙丁戊己庚辛壬癸甲乙", "壬癸甲乙丙丁戊己庚辛壬癸"),
        ]
        for (base, months, hours), other in zip(rows, ["己巳", "庚午", "辛未", "壬申", "癸酉"]):
            for source in (base, other):
                for i in range(12):
                    fields = [source, months[i]+"寅卯辰巳午未申酉戌亥子丑"[i],
                              source, hours[i]+"子丑寅卯辰巳午未申酉戌亥"[i]]
                    self.assertTrue(check_columns(fields)["ok"], fields)

    def test_two_cross_errors(self):
        report = check("丙子 丙辰 辛丑 戊午")
        self.assertFalse(report["ok"])
        self.assertEqual([c.get("expected") for c in report["checks"][-2:]], ["壬辰", "甲午"])
        self.assertEqual(report["pillars"], ["丙子", "丙辰", "辛丑", "戊午"])

    def test_duplicate_delimiter_keeps_empty_column(self):
        s = statuses(check("甲子,,辛丑,戊午"))
        self.assertEqual((s["month"], s["year_month"], s["day_hour"]), ("fail", "skip", "fail"))

    def test_typo_does_not_trigger_cascade(self):
        s = statuses(check("甲子 丙寅 戍戌 戊子"))
        self.assertEqual((s["year_month"], s["day"], s["day_hour"]), ("pass", "fail", "skip"))

    def test_format(self):
        for value in ("", "甲子丙寅", "甲子 丙寅 丙申 戊子 备注", "乙亥,丙子 丙申,戊子"):
            self.assertEqual(statuses(check(value)), {"format": "fail"})

    def test_api_type(self):
        with self.assertRaises(TypeError):
            check_columns("甲子丙寅丙申戊子")
        with self.assertRaises(TypeError):
            check(None)

    def test_column_order_requires_a_sequence(self):
        columns = ["甲子", "丙寅", "丙申", "戊子"]
        self.assertEqual(check_columns(tuple(columns)), check_columns(columns))
        for invalid in (dict.fromkeys(columns), set(columns), iter(columns), b"", bytearray()):
            with self.assertRaises(TypeError):
                check_columns(invalid)


class BatchTests(unittest.TestCase):
    def test_stdin_utf8_contract(self):
        def run(payload):
            return subprocess.run(
                [sys.executable, "-m", "fatepal_bazi_check", "--csv", "-", "--json"],
                cwd=Path(__file__).resolve().parents[1], input=payload,
                capture_output=True, check=False,
            )

        prefix = "\ufeffyear,month,day,hour\r\n甲子,丙寅,丙申,".encode("utf-8")
        invalid = run(prefix + b"\xff\r\n")
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, b"")
        self.assertNotIn(b"Traceback", invalid.stderr)
        valid = run(prefix + "戊子\r\n".encode("utf-8"))
        self.assertEqual(valid.returncode, 0)
        self.assertTrue(json.loads(valid.stdout)["ok"])

    def test_csv_preserves_invalid_records(self):
        source = io.StringIO("\ufeffyear,month,day,hour\n甲子,丙寅,丙申,戊子\n\n甲子,丙寅\n")
        rows = list(check_csv(source))
        self.assertEqual([r["ok"] for r in rows], [True, False, False])
        self.assertEqual([r["record"] for r in rows], [1, 2, 3])

    def test_csv_header(self):
        with self.assertRaises(ValueError):
            list(check_csv(io.StringIO("hour,day,month,year\n")))

    def test_json_cli(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "pillars.csv"
        with redirect_stdout(io.StringIO()) as out:
            code = main(["--json", "--csv", str(path)])
        self.assertEqual(code, 1)
        rows = [json.loads(x) for x in out.getvalue().splitlines()]
        self.assertEqual([r["record"] for r in rows if r["ok"]], [1, 6])

    def test_single_cli(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["甲子", "丙寅", "丙申", "戊子"]), 0)
        self.assertIn("日上起时", out.getvalue())

    def test_io_error(self):
        with redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["--csv", ""]), 2)
        self.assertIn("批次未完成", err.getvalue())


if __name__ == "__main__":
    unittest.main()

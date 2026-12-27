"""Compare the 183-row public case table using a local Markdown file."""

import argparse
from collections import Counter
from pathlib import Path
import re

from fatepal_bazi_check import check_columns


def category(columns):
    report = check_columns(columns)
    failed = {c["rule"] for c in report["checks"] if c["status"] == "fail"}
    if not failed:
        return "相符"
    if failed == {"year_month"}:
        return "年上起月"
    if failed == {"day_hour"}:
        return "日上起时"
    if failed & {"year", "month", "day", "hour"}:
        return "原文用字"
    return "多项待查"


def compare(markdown):
    found = {}
    counts = Counter()
    differences = []
    for line in markdown.splitlines():
        if not line.startswith("|"):
            continue
        row = [s.strip() for s in line.strip("|").split("|")]
        if len(row) != 6 or not re.fullmatch("[0-9]{3}", row[0]):
            continue
        number, *columns, label = row
        if number in found:
            raise ValueError(f"编号 {number} 重复")
        found[number] = True
        if "日主" in label:
            label = "相符"
        elif label not in {"原文用字", "年上起月", "日上起时"}:
            raise ValueError(f"编号 {number} 的分类格式已改变")
        result = category(columns)
        counts[result] += 1
        if result != label:
            differences.append(f"{number} 表中为{label}，程序为{result}")
    if set(found) != {f"{i:03}" for i in range(1, 184)}:
        raise ValueError("未识别出完整的 001 至 183 命例表，请检查输入版本")
    return counts, differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        counts, differences = compare(args.file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        parser.error(str(e))
    print("，".join(f"{name} {n}" for name, n in counts.items()))
    print(f"与表中标注不一致 {len(differences)} 条")
    for issue in differences:
        print(issue)
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())

"""Every mara/data/DT_*.csv has a row struct in MaraDataRows.h whose properties match its columns exactly.

Unreal's DataTable CSV import matches columns to UPROPERTY names, so a renamed column silently imports as a default.
The struct is the one right after a `/** DT_<Name>` comment.
"""
import csv
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
HEADER = os.path.join(ROOT, "unreal", "Source", "MaraCore", "Public", "MaraDataRows.h")


def structs():
    text = open(HEADER).read()
    out = {}
    for m in re.finditer(r"/\*\*\s*(DT_\w+).*?struct\s+(\w+)\s*:\s*public FTableRowBase\s*\{(.*?)\n\};", text, re.S):
        table, body = m.group(1), m.group(3)
        props = re.findall(r"UPROPERTY\([^)]*\)\s*[\w<>:, ]+?\s+(\w+)\s*(?:=|;)", body)
        out[table] = (m.group(2), props)
    return out


def test_every_csv_has_a_matching_struct():
    found = structs()
    for path in sorted(glob.glob(os.path.join(ROOT, "mara", "data", "DT_*.csv"))):
        table = os.path.splitext(os.path.basename(path))[0]
        assert table in found, "%s has no row struct in MaraDataRows.h" % table
        with open(path, newline="") as f:
            cols = next(csv.reader(f))
        assert cols[0] == "Name", table
        name, props = found[table]
        assert props == cols[1:], "%s vs %s:\n csv    %s\n struct %s" % (table, name, cols[1:], props)

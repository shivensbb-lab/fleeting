#!/usr/bin/env python3
"""Writes stand-in *.generated.h files for the stub engine (what Unreal's UHT would generate).

For every GENERATED_BODY() in a header, the matching MARA_GB_<line> macro gives the class or struct declared there
its `Super` typedef and StaticClass()/StaticStruct(), as UHT does.
    python make_generated_headers.py <Public dir> <out dir>
"""
import os
import re
import sys

DECL = re.compile(r"^\s*(class|struct)\s+(?:\w+_API\s+)?(\w+)(?:\s+final)?\s*(?::\s*public\s+([\w:<>]+))?")


def main(src, out):
    os.makedirs(out, exist_ok=True)
    for name in sorted(os.listdir(src)):
        if not name.endswith(".h"):
            continue
        lines = open(os.path.join(src, name), encoding="utf-8").read().splitlines()
        macros = []
        for i, line in enumerate(lines):
            if "GENERATED_BODY()" not in line or line.lstrip().startswith("//") or "#define" in line:
                continue
            for j in range(i, -1, -1):
                m = DECL.match(lines[j])
                if m and not lines[j].rstrip().endswith(";"):
                    kind, cls, base = m.groups()
                    body = "public: "
                    if base:
                        body += f"typedef {base} Super; "
                    if kind == "class":
                        body += "static UClass* StaticClass() { return nullptr; } private:"
                    else:
                        body += "static UScriptStruct* StaticStruct() { return nullptr; }"
                    macros.append((i + 1, body))
                    break
            else:
                sys.exit(f"{name}:{i + 1}: GENERATED_BODY() with no class or struct above it")
        gen = os.path.join(out, name[:-2] + ".generated.h")
        with open(gen, "w") as f:
            f.write("// Stand-in for UHT output (unreal/Tests/ue_stub).\n")
            for ln, body in macros:
                f.write(f"#undef MARA_GB_{ln}\n#define MARA_GB_{ln} {body}\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

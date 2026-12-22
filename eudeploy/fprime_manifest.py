"""flight-core-eu: list F components and their ports from a source tree."""
import os, re, sys

PORT = re.compile(r"^\s*(?:sync|async|guarded|output)\s+input\s+port\s+(\w+)", re.M)
COMP = re.compile(r"^class\s+(\w+)\s*:\s*public\s+Fpp::Component", re.M)


def scan(root):
    found = []
    for base, _dirs, files in os.walk(root):
        for f in files:
            if f.endswith((".hpp", ".h")):
                p = os.path.join(base, f)
                text = open(p, encoding="utf-8", errors="ignore").read()
                comps = COMP.findall(text)
                if comps:
                    found.append({"path": p, "component": comps[0], "ports": PORT.findall(text)})
    return sorted(found, key=lambda x: x["component"])


def main(root):
    rows = scan(root)
    print(f"{len(rows)} components")
    for r in rows:
        print(f"  {r['component']}: {len(r['ports'])} ports {r['ports']}")
    return 0


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "Ping.hpp"), "w").write(
            "class Ping : public Fpp::Component {\n"
            "  sync input port pingIn;\n  output port pingOut;\n};\n")
        open(os.path.join(d, "other.txt"), "w").write("class Nope : public Fpp::Component {}")
        rows = scan(d)
        assert len(rows) == 1, rows
        assert rows[0]["component"] == "Ping"
        assert rows[0]["ports"] == ["pingIn"], rows[0]["ports"]
    print("selftest OK")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else ".")

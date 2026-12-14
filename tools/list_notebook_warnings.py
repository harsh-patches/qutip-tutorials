import collections
import os
import re
import sys
 
# Regex pattern for finding the warning line of the format:
# ./<notebook>.ipynb:<source file>:<line number>: <warning category>:
LINE = re.compile(r"(?:\./)?(.+?\.ipynb):(.*):\d+: (\w+): ")

# Regex pattern for finding the package from the path
# e.g. ".../site-packages/qutip/solver.py" captures "qutip".
PACKAGE = re.compile(r"(?:site|dist)-packages/([^/:.]+)")
 
 
def get_pkg_name(source):
    if package := PACKAGE.search(source):
        return package[1]
    return "notebook code" if "ipykernel_" in source else "other"
 
 
def categorize_data(path):
    counts = collections.Counter()
    with open(path, encoding="utf8") as file:
        for line in file:
            notebook, source, kind = LINE.match(line).groups()
            counts[kind, get_pkg_name(source), notebook] += 1
    return counts

 
def format_data(counts):
    lines, last = [], (None, None)
    for (kind, pkg, notebook), n in sorted(counts.items()):
        if kind != last[0]:
            lines += ["", f"{kind}:"]
        if (kind, pkg) != last:
            lines += [f"  {pkg}:"]
        lines += [f"    {n:3d}x {notebook}"]
        last = (kind, pkg)
    return "\n".join(lines[1:])
 
 
def main(path, label=""):
    counts = categorize_data(path)
    if not counts:
        return
    note = "Counts are warnings per notebook."
    found = format_data(counts)
    print(note, found, sep="\n")
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as file:
        file.write(f"### Notebook warnings ({label})\n{note}\n```\n{found}\n```\n")
 

if __name__ == "__main__":
    main(*sys.argv[1:])
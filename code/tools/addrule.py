#!/usr/bin/env python3
"""APPEND A RULE TO A FINISH (2026-12-01): the rule (JSON, an argument or stdin) added as the last of
assets/finishes/<name>.json's `rules` -- as TEXT, one line in the file's own style, before the list's closing bracket:
the rest of the file kept as it was written (many finishes are laid out by hand -- a rule a line, long ones wrapped --
and a json.dump over one turns a two-line change into hundreds). Last is where a rule meant for what nothing else
takes belongs: a rule only gets the pieces no rule before it took (code/js/arch/finish.js: the first that matches wins).

    python3 code/tools/addrule.py florence '{"parts": "hood", "pattern": "stone/marble", "palette": "carrara"}'
    echo '{...}' | python3 code/tools/addrule.py florence
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    name = sys.argv[1].removeprefix("finishes/").removesuffix(".json")
    path = os.path.join(ROOT, "assets/finishes", name + ".json")
    rule = json.loads(sys.argv[2] if len(sys.argv) > 2 else sys.stdin.read())
    text = open(path, encoding="utf-8").read()
    doc = json.loads(text)
    m = list(re.finditer(r"\n([ \t]*)\][ \t]*\n?[ \t]*\}[ \t]*\n?$", text))
    if not m or not isinstance(doc.get("rules"), list):
        sys.exit(f"{name}: no `rules` list closing the file -- edit it by hand")
    m = m[-1]
    # (the rules' own indent and brace style: the last rule's first line, else one step in from the bracket)
    body = text[:m.start()].rstrip()
    last = body[body.rfind("\n") + 1:] if doc["rules"] else ""
    lead = re.match(r"[ \t]*", last).group(0) if last.lstrip().startswith("{") else ""
    if not lead:   # (the last rule spread over lines: its opening brace's line)
        starts = [l for l in body.split("\n") if re.match(r"^[ \t]*\{", l)]
        lead = re.match(r"[ \t]*", starts[-1]).group(0) if starts else m.group(1) + " "
    spaced = bool(re.search(r"^[ \t]*\{ ", body, re.M))
    line = json.dumps(rule, ensure_ascii=False)
    if spaced:
        line = "{ " + line[1:-1] + " }"
    sep = "," if doc["rules"] else ""
    new = body + sep + "\n" + lead + line + text[m.start():]
    if json.loads(new) != {**doc, "rules": doc["rules"] + [rule]}:
        sys.exit(f"{name}: the text would not read back as the finish plus the rule -- nothing written")
    open(path, "w", encoding="utf-8").write(new)
    print(f"added to finishes/{name}: {line[:100]}")


if __name__ == "__main__":
    main()

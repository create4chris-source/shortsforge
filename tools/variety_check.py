"""Compare a new episode prompt with the earlier ones, so the channel does not repeat itself.

  python variety_check.py ep17-closer.md                    compares with the other ep*.md files in the same folder
  python variety_check.py ep17-closer.md --history <folder>

It gives advice and never blocks a build. It reads the episode .md files, so there is no log to keep up to date.
The limits are this channel's own choices, not YouTube numbers."""
import argparse, re, sys
from difflib import SequenceMatcher
from pathlib import Path

SHAPES = {"closer", "suspect", "false-finish", "hidden-link", "shrinking-clock", "broken-rule", "argument", "open-case"}
SHAPE_REST = 4            # episodes before a shape may come back
WORDS = (100, 115)
SIMILAR = 0.50            # average sentence-pattern match with past episodes. Eps 9-16 scored 0.51-0.62 and all share one template.
BEATS = ["HOOK", "#5", "#4", "#3", "#2", "#1A", "#1B"]
# Words that make up a script's skeleton. Everything else becomes "_", so only the sentence pattern is compared.
KEEP = set("a an the and or but so because if when then that this these those it its you your they their he she we our in on "
           "at to of from by with without under over into inside out up down for before after until is are was were be been "
           "has have had can could may might will would not no never nothing nobody one two three four five number".split())


def episode_number(path):
    m = re.match(r"ep(\d+)", path.name)
    return int(m.group(1)) if m else -1


def field(text, name):
    m = re.search(rf"^{name}:[ \t]*(.*)$", text, re.M)
    value = m.group(1).strip() if m else ""
    return "" if value.startswith("<") else value


def parse(path):
    text = Path(path).read_text(encoding="utf-8")
    beats = {}
    for m in re.finditer(r'^(?:- )?(HOOK|#[1-5][ab]?)\s*\([^\n]*\):[ \t]*(?:\r?\n[ \t]+)?"([^"\n]+)"', text, re.M):
        beats.setdefault(m.group(1).upper(), m.group(2))
    title = re.search(r"^(?:- )?Title:\s*(.+)$", text, re.M)
    return {"path": Path(path), "n": episode_number(Path(path)), "text": text, "beats": beats,
            "title": title.group(1).strip() if title else "",
            "shape": field(text, "SHAPE").lower(),
            "tools": {t.strip().lower() for t in field(text, "TENSION TOOLS").split(",") if t.strip()}}


def spoken(line):
    return re.sub(r"\[[^\]]*\]", " ", line)


def words(line):
    return re.findall(r"[^\W_]+(?:['’\-][^\W_]+)*", spoken(line))


def skeleton(ep):
    out = []
    for b in BEATS:
        for tok in re.findall(r"\.\.\.|[.,:?!]|[^\W_]+(?:['’\-][^\W_]+)*", spoken(ep["beats"].get(b, "")).lower()):
            tok = tok if tok in KEEP or not tok[0].isalnum() else "_"
            if not (tok == "_" and out and out[-1] == "_"):
                out.append(tok)
        out.append("|")
    return out


def similarity(a, b):
    return SequenceMatcher(None, skeleton(a), skeleton(b), autojunk=False).ratio()


def is_stock_item(line):
    """'Number four: the hairworm. It grows...' : the name comes first, then the fact."""
    return bool(re.match(r"\s*(and )?number (one|two|three|four|five)\s*(:|\.\.\.)", spoken(line), re.I))


def check(ep, history):
    """Return a list of (level, message). Levels: OK, LOOK (worth changing), FIX (missing safety item)."""
    res = []
    say = lambda bad, good_msg, bad_msg, level="LOOK": res.append((level, bad_msg) if bad else ("OK", good_msg))
    if missing := [b for b in ("HOOK", "#5", "#4", "#3", "#2") if b not in ep["beats"]]:
        res.append(("FIX", f"could not read these script beats: {', '.join(missing)}"))
    past = sorted((h for h in history if h["beats"]), key=lambda h: h["n"], reverse=True)

    # story
    recent = [h for h in past[:SHAPE_REST] if h["shape"] and h["shape"] == ep["shape"]]
    if ep["shape"] not in SHAPES:
        res.append(("FIX", f"SHAPE is missing or unknown. Choose one: {', '.join(sorted(SHAPES))}"))
    else:
        say(recent, f"shape '{ep['shape']}' is fresh", f"shape '{ep['shape']}' was used in ep {recent[0]['n'] if recent else ''}; let it rest")
    if past and ep["beats"]:
        scores = {h["path"]: similarity(ep, h) for h in past}
        avg = sum(scores.values()) / len(scores); top = max(past, key=lambda h: scores[h["path"]])
        say(avg >= SIMILAR, f"sentence pattern is new ({avg:.0%} like past episodes)",
            f"sentence pattern is {avg:.0%} like past episodes, most like ep {top['n']}; rewrite some entries")
    stock = [b for b in ("#5", "#4", "#3", "#2", "#1", "#1A") if is_stock_item(ep["beats"].get(b, ""))]
    say(len(stock) > 2, f"{len(stock)} of 5 items open with 'Number X: name'", f"{len(stock)} of 5 items open with 'Number X: name'; use 2 at most")
    opening = [w.lower() for w in words(ep["beats"].get("HOOK", ""))[:2]]
    same = [h["n"] for h in past[:3] if opening and [w.lower() for w in words(h["beats"].get("HOOK", ""))[:2]] == opening]
    say(same, "hook opening is new", f"hook opens like ep {', '.join(map(str, same))}: '{' '.join(opening)}'")
    gasp = lambda e: any("[gasp]" in l for l in e["beats"].values())
    say(gasp(ep) and any(gasp(h) for h in past[:2]), "gasp is not overused", "[gasp] was also used in the last two episodes; try another tool")
    say(not 2 <= len(ep["tools"]) <= 3, f"tension tools: {', '.join(sorted(ep['tools']))}", "choose 2 or 3 TENSION TOOLS")
    say(bool(past and ep["tools"] and ep["tools"] == past[0]["tools"]), "tool set differs from the last episode", "same tool set as the last episode")
    say(not field(ep["text"], "PLANTED CLUE"), "planted clue is set", "no PLANTED CLUE, so there is less reason to rewatch")
    pattern = lambda t: bool(re.match(r"(5|five)\b.*\bthat\b", t, re.I))
    say(pattern(ep["title"]) and any(pattern(h["title"]) for h in past[:2]), "title pattern is varied", "another '5 ... That ...' title; change the sentence around the 5")

    # length
    n = sum(len(words(l)) for l in ep["beats"].values())
    say(not WORDS[0] <= n <= WORDS[1], f"{n} spoken words", f"{n} spoken words; aim for {WORDS[0]}-{WORDS[1]}")

    # safety
    say(not field(ep["text"], "OWN ANGLE"), "own angle is written", "OWN ANGLE is empty", "FIX")
    links = len(set(re.findall(r"https?://[^\s)>\"]+", ep["text"])))
    say(links < 3, f"{links} source links", f"{links} source links; the description needs at least 3", "FIX")
    say(not field(ep["text"], "AI DISCLOSURE"), "AI disclosure is decided", "AI DISCLOSURE is empty (yes for realistic scenes)", "FIX")
    say(not field(ep["text"], "MUSIC RIGHTS"), "music rights are noted", "MUSIC RIGHTS is empty", "FIX")
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", type=Path); ap.add_argument("--history", type=Path)
    a = ap.parse_args(argv)
    ep = parse(a.episode)
    files = [p for p in (a.history or a.episode.parent).glob("ep*.md") if p.resolve() != a.episode.resolve()]
    history = [h for h in map(parse, files) if ep["n"] < 0 or h["n"] < ep["n"]]
    res = check(ep, history)
    print(f"{a.episode.name} compared with {len(history)} earlier episodes")
    for level, msg in res:
        print(f"  {level:<4} {msg}")
    print(f"{sum(l == 'FIX' for l, _ in res)} to fix, {sum(l == 'LOOK' for l, _ in res)} to look at")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()

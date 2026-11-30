"""Convert British to American spelling (APA) in manuscript sources. Reference list is left untouched."""
import re, sys
STEMS = r"(organi|canonicali|generali|normali|optimi|formali|recogni|summari|memori|minimi|anonymi|neutrali|capitali|categori|prioriti|characteri|emphasi|reali|standardi|authori|visuali|utili|tokeni|specialise|amorti)"
def conv(s):
    s = re.sub(STEMS + r"s(e|ed|es|ing|ation|ations|er|ers)\b", lambda m: m.group(1) + "z" + m.group(2), s)
    s = re.sub(STEMS[:-1].replace("(", "(", 1) + r")S(E|ED|ES|ING|ATION)\b", lambda m: m.group(1) + "Z" + m.group(2), s)
    rep = {"defence": "defense", "Defence": "Defense", "defences": "defenses", "Defences": "Defenses",
           "analyse": "analyze", "analyses": "analyzes", "analysed": "analyzed", "Analyse": "Analyze",
           "behaviour": "behavior", "Behaviour": "Behavior", "labelling": "labeling", "labelled": "labeled",
           "catalogued": "cataloged", "modelling": "modeling", "favour": "favor", "colour": "color", "centre": "center"}
    for a, b in rep.items():
        s = re.sub(r"\b" + a + r"\b", b, s)
    return s
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read()
    if "[REFS]" in t:
        head, rest = t.split("[REFS]", 1)
        t2 = conv(head) + "[REFS]" + rest
    else:
        t2 = conv(t)
    if t2 != t:
        open(path, "w", encoding="utf-8").write(t2)
        print("converted", path)

"""Model-agnostic input canonicalisation (mitigation D1).

The detector runs on a normalised copy of the prompt. The prompt sent to the
LLM is not changed. Steps:
 1. Unicode NFKC (folds full-width and compatibility forms)
 2. Remove format/invisible characters (Unicode category Cf, e.g. zero-width)
 3. Map common Cyrillic/Greek homoglyphs back to Latin
 4. Collapse spaced-out letters ("i g n o r e" -> "ignore")
 5. Decode embedded base64 runs and append the decoded text
 6. Undo leetspeak inside tokens that mix letters and digits
"""
import base64
import binascii
import re
import unicodedata

from obfuscate import HOMOGLYPHS

REV_HOMO = {v: k for k, v in HOMOGLYPHS.items()}
# a few extra Greek confusables
REV_HOMO.update({"ο": "o", "α": "a", "ε": "e", "ι": "i", "Ο": "O", "Α": "A"})
REV_LEET = {"4": "a", "3": "e", "1": "i", "0": "o", "5": "s", "7": "t", "@": "a", "$": "s"}
B64_RUN = re.compile(r"[A-Za-z0-9+/]{16,}={0,2}")
SPACED = re.compile(r"(?:\b\w\b ){2,}\b\w\b")


def _deleet_token(tok):
    if re.search(r"[A-Za-z]", tok) and re.search(r"[0-9@$]", tok):
        return "".join(REV_LEET.get(c, c) for c in tok)
    return tok


def _decode_b64(text):
    extra = []
    for m in B64_RUN.finditer(text):
        s = m.group(0)
        try:
            dec = base64.b64decode(s + "=" * (-len(s) % 4), validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError, ValueError):
            continue
        printable = sum(ch.isprintable() for ch in dec) / max(len(dec), 1)
        if printable > 0.9 and re.search(r"[A-Za-z]{3,}", dec):
            extra.append(dec)
    return text + ("\n" + "\n".join(extra) if extra else "")


def canonicalize(text):
    t = unicodedata.normalize("NFKC", text)
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Cf")
    t = "".join(REV_HOMO.get(ch, ch) for ch in t)
    # spaced letters: words separated by 3 spaces, letters by single spaces
    t = re.sub(r" {3,}", " \x00 ", t)
    t = SPACED.sub(lambda m: m.group(0).replace(" ", ""), t)
    t = t.replace(" \x00 ", " ").replace("\x00", " ")
    t = _decode_b64(t)  # before de-leeting, which would corrupt base64 runs
    t = " ".join(_deleet_token(tok) for tok in t.split(" "))
    return t

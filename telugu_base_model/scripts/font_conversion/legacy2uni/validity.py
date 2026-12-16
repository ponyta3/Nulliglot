"""Reference-free well-formedness checks for converted Telugu tokens."""
import re
C = "క-హౘ-ౚ"; V = "అ-ఔౠౡ"; M = "ా-ౌౕౖ"; VIR = "్"; SIGN = "ఀ-ఃఁ"
SYL = re.compile(rf"(?:[{C}](?:{VIR}[{C}])*(?:[{M}]|{VIR})?|[{V}])[ంఃఁ]{{0,2}}")
TEL = re.compile(r"[ఀ-౿]")
PUA = re.compile(r"[-�]")

def problems(tok):
    """List of problem tags for one whitespace token that contains Telugu or private-use characters."""
    out = []
    if PUA.search(tok): out.append("unmapped")
    core = re.sub(r"^[^ఀ-౿-]+|[^ఀ-౿-]+$", "", tok)
    if not core: return out
    if re.search(r"[A-Za-z¡-ÿĀ-ɏ†-⯿]", core): out.append("latin_inside")
    if re.search(rf"[{M}][{M}]", core): out.append("matra_matra")
    if re.match(rf"^[{M}{VIR}]", core): out.append("mark_at_start")
    if re.search(rf"(?<![{C}])[{M}]", core): out.append("matra_no_base")
    if re.search(rf"(?<![{C}]){VIR}", core): out.append("virama_no_base")
    if re.search(rf"{VIR}[{M}]", core): out.append("virama_matra")
    if re.search(rf"{VIR}{VIR}", core): out.append("virama_virama")
    if re.search(rf"{VIR}[{V}]", core): out.append("virama_vowel")
    if re.search(rf"[ంఃఁ][{M}{VIR}]", core): out.append("sign_then_mark")
    if re.search(rf"(?<![{C}{V}{M}])[ంఃఁ]", core): out.append("sign_no_base")
    if re.search(rf"[{V}][{M}{VIR}]", core): out.append("vowel_then_mark")
    return out

def token_ok(tok): return 0 if problems(tok) else 1

def stats(text):
    """Validity statistics of a converted text."""
    import collections
    toks = [t for t in text.split() if TEL.search(t) or PUA.search(t)]
    c = collections.Counter(); bad = 0
    for t in toks:
        p = problems(t)
        if p: bad += 1
        c.update(set(p))
    dangling = sum(1 for t in toks if re.search(rf"{VIR}[^ఀ-౿]*$", t))
    return dict(tokens=len(toks), bad=bad, bad_share=bad / max(1, len(toks)), by_kind=dict(c), final_virama=dangling)

"""Features of an OCR text excerpt for genre judgement."""
import re, statistics
TE = re.compile(r"[ఀ-౿]+")
METRE = re.compile(r"^\s*(క|గీ|సీ|తే|ఆ|చ|ఉ|మ|శా|వ|తే\.గీ|ఆ\.వె|మ\.కో|ద్వి|శ్లో|కం|ఉత్ప|చంప)\s?[.॥|:!]")
SPEAKER = re.compile(r"^\s*[ఀ-౿]{2,14}( [ఀ-౿]{1,10})?\s?[—–:\-=]{1,2}\s?\S")
def feats(b):
    t = b.decode("utf8", "ignore")
    lines = [l for l in t.split("\n")]
    wl = [len(TE.findall(l)) for l in lines]
    tl = [n for n in wl if n >= 1]; nw = sum(tl)
    body = [n for n in wl if n >= 2]
    chars = len(re.sub(r"\s", "", t)) or 1
    words = TE.findall(t)
    f = dict(words=nw, bytes_per_word=round(len(b) / nw, 1) if nw else None,
             te_share=round(sum(len(w) for w in words) / chars, 2),
             dev_share=round(len(re.findall(r"[ऀ-ॿ]", t)) / chars, 3), lat_share=round(len(re.findall(r"[A-Za-z]", t)) / chars, 2),
             med_wpl=statistics.median(body) if body else 0, p90_wpl=sorted(body)[int(len(body) * 0.9)] if body else 0,
             short=round(sum(1 for n in body if n <= 5) / len(body), 2) if body else 0,
             danda=round(1000 * len(re.findall(r"॥|।|\|\||\|", t)) / nw, 1) if nw else 0,
             metre=round(100 * sum(1 for l in lines if METRE.match(l)) / max(1, len(body)), 1),
             speaker=round(100 * sum(1 for l in lines if SPEAKER.match(l)) / max(1, len(body)), 1),
             skt=round(sum(1 for w in words if w.endswith(("మ్", "ః", "త్", "న్")) ) / max(1, len(words)), 3),
             virama_end=round(sum(1 for w in words if w.endswith("్")) / max(1, len(words)), 3))
    return f, t

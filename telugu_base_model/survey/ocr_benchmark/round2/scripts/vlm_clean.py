"""Model output (markdown / HTML / YAML front matter) -> plain text lines. One rule set for every generative model,
so no model gets a private clean-up. Punctuation is dropped later by textnorm.toks; this only removes markup WORDS
(tag names, attribute values, image descriptions, front matter keys) that would otherwise count as inserted words."""
import html, re

_BLOCK = re.compile(r"<div\b[^>]*data-label=\"?(Page-Header|Page-Footer|Image|Figure)\"?[^>]*>.*?</div>", re.S | re.I)

def to_text(raw):
    t = raw
    t = re.sub(r"<think>.*?</think>", " ", t, flags=re.S)
    t = re.sub(r"\A\s*---\s*\n(?:[a-z_]+:.*\n)+---\s*\n", "", t)             # olmOCR YAML front matter
    t = re.sub(r"^```[a-zA-Z]*\s*$", "", t, flags=re.M)                       # code fences
    t = _BLOCK.sub("\n", t)                                                   # Chandra layout blocks that are not body text
    t = re.sub(r"<img\b[^>]*>.*?</img>", " ", t, flags=re.S | re.I)           # Nanonets image descriptions
    t = re.sub(r"<img\b[^>]*>", " ", t, flags=re.I)
    t = re.sub(r"<(page_number|watermark|header|footer)>.*?</\1>", " ", t, flags=re.S | re.I)   # Nanonets tags
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)                               # markdown images (alt text is a description)
    t = re.sub(r"<\|[^|>]*\|>", " ", t)                                       # special tokens such as <|ref|> <|det|>
    t = re.sub(r"\[\[\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*\d+\s*\]\]", " ", t)   # DeepSeek grounding boxes
    t = re.sub(r"<br\s*/?>|</(p|div|tr|h[1-6]|li|td|th)>", "\n", t, flags=re.I)
    t = re.sub(r"</?[A-Za-z][^<>]*>", " ", t)
    return html.unescape(t)

def to_lines(raw):
    return [l.strip() for l in to_text(raw).split("\n") if l.strip()]

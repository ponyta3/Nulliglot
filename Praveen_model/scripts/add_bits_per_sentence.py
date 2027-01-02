#!/usr/bin/env python3
"""Add bits per sentence to the FLORES+ result files of the four models. Nothing is measured again.

    python scripts/add_bits_per_sentence.py        (run from the Praveen_model folder)

bits per sentence = total bits of all sentences / number of sentences.
eval_flores.py stored bits_per_char = total bits / characters, so total bits = bits_per_char x
chars, exactly. The field is written into every stats/flores/*_floresplus.json, into each
summary_floresplus.json and into the flores_plus_devtest block of configs/train_manifest.json.
eval_flores.py writes the same field itself from 2027-01-02 on.
"""
import glob, json

LANGS = {"Tamil": ("tam_Taml", "tam_taml"), "Malayalam": ("mal_Mlym", "mal_mlym"),
         "Hindi": ("hin_Deva", "hin_deva"), "Urdu": ("urd_Arab", "urd_arab")}


def bps(t):
    return t["bits_per_char"] * t["chars"] / t["sentences"]


man = json.load(open("configs/train_manifest.json", encoding="utf-8"))
runs = {r["run_id"]: r for r in man["runs"]}
for name, (code, gold) in LANGS.items():
    fl = f"{name}_model_new/stats/flores"
    for path in sorted(glob.glob(f"{fl}/*_floresplus.json")):
        if "summary" in path:
            continue
        d = json.load(open(path, encoding="utf-8"))
        for t in d["texts"].values():
            t["bits_per_sentence"] = bps(t)
        json.dump(d, open(path, "w", encoding="utf-8"), indent=1)
    ours = json.load(open(f"{fl}/ours_floresplus.json", encoding="utf-8"))["texts"]
    gf = {s: json.load(open(f"{fl}/goldfish_{gold}_{s}_floresplus.json", encoding="utf-8"))["texts"][code] for s in ("5mb", "10mb", "100mb", "1000mb")}
    summ = json.load(open(f"{fl}/summary_floresplus.json", encoding="utf-8"))
    block = {f"goldfish-models/{gold}_{s} on {code}": round(gf[s]["bits_per_sentence"], 2) for s in ("1000mb", "100mb", "10mb", "5mb")}
    block.update({f"{name}_model_new/models/lr8e-4/final on {c}": round(t["bits_per_sentence"], 2) for c, t in ours.items()})
    summ["bits_per_sentence"] = block
    summ["bits_per_sentence_note"] = "total bits / 1012 sentences; derived on 2027-01-02 from bits_per_char x chars of the same measurement"
    json.dump(summ, open(f"{fl}/summary_floresplus.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    fp = runs[f"{name.lower()}_lr8e-4"]["results"]["flores_plus_devtest"]
    fp["bits_per_sentence"] = round(ours[code]["bits_per_sentence"], 2)
    fp["goldfish_bits_per_sentence_same_sentences"] = {s: round(gf[s]["bits_per_sentence"], 2) for s in ("5mb", "10mb", "100mb", "1000mb")}
    fp["other_language_bits_per_sentence"] = {c: round(t["bits_per_sentence"], 2) for c, t in ours.items() if c != code}
    print(name, "own", round(ours[code]["bits_per_sentence"], 2), "| goldfish", fp["goldfish_bits_per_sentence_same_sentences"], "| other", fp["other_language_bits_per_sentence"])
with open("configs/train_manifest.json", "w", encoding="utf-8") as f:
    json.dump(man, f, indent=2, ensure_ascii=False)
    f.write("\n")

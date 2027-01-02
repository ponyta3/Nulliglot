#!/usr/bin/env python3
"""Build the dashboard of the four base models: one HTML file with a clickable flow chart.

    python scripts/build_dashboard.py [output html]        (run from the Praveen_model folder)

The page needs no internet and no other file. A switch at the top chooses one model (Tamil,
Malayalam, Hindi, Urdu) or all four side by side; the flow chart on the left chooses the step.
Every number on the page is read from the result files of the four language folders
(stats/filter_*_stats.json, stats/tokens_meta.json, stats/lr_test/, stats/test_eval.json,
stats/flores/) and from configs/train_manifest.json. Only the explanations are written here.
The single-model Tamil page (build_flow_chart.py) is a separate file and is not changed.
"""
import csv, json, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "base_models_dashboard.html"
STATUS = "1 January 2027"
# What is not in the result files: Slurm job numbers, FLORES / Goldfish codes, writing direction.
LANGS = [
    {"name": "Tamil", "code": "tam_Taml", "gold": "tam_taml", "html": "ta", "dir": "ltr", "job": "5238945", "evaljob": "5258317", "trained": "25 December 2026"},
    {"name": "Malayalam", "code": "mal_Mlym", "gold": "mal_mlym", "html": "ml", "dir": "ltr", "job": "5636169", "evaljob": "5668463", "trained": "1 January 2027"},
    {"name": "Hindi", "code": "hin_Deva", "gold": "hin_deva", "html": "hi", "dir": "ltr", "job": "5636170", "evaljob": "5668464", "trained": "1 January 2027"},
    {"name": "Urdu", "code": "urd_Arab", "gold": "urd_arab", "html": "ur", "dir": "rtl", "job": "5636172", "evaljob": "5668465", "trained": "1 January 2027"},
]
LEAK_SAME = "All 997 dev and 1,012 devtest FLORES+ sentences are identical to the FLORES-200 ones that the filter searched for in the training text."
LEAK = {"Urdu": "All 1,012 devtest FLORES+ sentences and 995 of the 997 dev sentences are identical to the FLORES-200 ones that the filter searched for in the training text. Two dev sentences were reworded in FLORES+; dev is not used for scoring."}
CODE_NAME = {"tam_Taml": "Tamil", "mal_Mlym": "Malayalam", "hin_Deva": "Hindi", "urd_Arab": "Urdu", "eng_Latn": "English"}


def load(path):
    return json.load(open(path, encoding="utf-8"))


def sample(path):
    """Second opening of the last block of samples.txt: (opening, generated text)."""
    blocks = open(path, encoding="utf-8").read().split("\n=== step ")
    parts = [p.strip() for p in blocks[-1].split("\n", 1)[1].split("\n---\n") if p.strip()]
    s = parts[1] if len(parts) > 1 else parts[0]
    opening, rest = s[1:].split("]", 1)
    rest = " ".join(rest.split())
    if len(rest) > 330:
        rest = rest[:330].rsplit(" ", 1)[0] + " …"
    return [opening, rest]


manifest = {r["run_id"]: r for r in load("configs/train_manifest.json")["runs"]}
data = {"status": STATUS, "order": [l["name"] for l in LANGS], "codeName": CODE_NAME, "L": {}}
for l in LANGS:
    d = f"{l['name']}_model_new"
    run = f"{d}/stats/lr_test/lr8e-4"
    ft, fe = load(f"{d}/stats/filter_train_stats.json"), load(f"{d}/stats/filter_test_stats.json")
    tok = load(f"{d}/stats/tokens_meta.json")["splits"]
    te = load(f"{d}/stats/test_eval.json")["splits"]
    best, done, rj = load(f"{run}/best.json"), load(f"{run}/done.json"), load(f"{run}/run.json")
    ours = load(f"{d}/stats/flores/ours_floresplus.json")["texts"]
    gtexts = {s: load(f"{d}/stats/flores/goldfish_{l['gold']}_{s}_floresplus.json")["texts"][l["code"]] for s in ("5mb", "10mb", "100mb", "1000mb")}
    gold = {s: t["bits_per_char"] for s, t in gtexts.items()}
    sent = lambda t: t["bits_per_char"] * t["chars"] / t["sentences"]      # total bits / sentences
    log = list(csv.DictReader(open(f"{run}/log.tsv"), delimiter="\t"))
    ev = list(csv.DictReader(open(f"{run}/eval.tsv"), delimiter="\t"))
    m = manifest[f"{l['name'].lower()}_lr8e-4"]
    lr = []
    for r in sorted(os.listdir(f"{d}/stats/lr_test"), key=lambda x: float(x[2:]) if x.startswith("lr") else 0):
        if r.startswith("lr"):
            b = load(f"{d}/stats/lr_test/{r}/best.json")
            lr.append([r[2:], b["val_loss"], b["val_ppl"]])
    keep = ("tokens", "documents", "words", "chars")
    data["L"][l["name"]] = {
        **{k: l[k] for k in ("name", "code", "html", "dir", "job", "evaljob", "trained")},
        "folder": d, "script": ft["lid_label"], "fraction": ft["fraction"], "mtSites": ft["mt_domains"], "floresSents": ft["flores_sentences"],
        "ft": ft["counts"], "fe": fe["counts"],
        "tok": {s: {k: tok[s][k] for k in keep} for s in ("train", "val", "test")},
        "tpw": tok["train"]["tokens_per_word"],
        "params": rj["parameters"], "gpu": rj["gpu"], "lrate": rj["settings"]["lr"], "seed": rj["settings"]["seed"],
        "steps": done["steps"], "hours": done["hours"], "trainLoss": best["train_loss"],
        "tps": round(sum(float(r["tokens_per_s"]) for r in log[20:]) / len(log[20:])),
        "lr": lr,
        "train": [[int(r["step"]), float(r["loss"])] for r in log if int(r["step"]) >= 500],
        "val": [[int(r["step"]), float(r["val_loss"]), float(r["val_ppl"])] for r in ev if int(r["step"]) >= 500],
        "startLoss": float(ev[0]["val_loss"]),
        "res": {s: {k: te[s][k] for k in ("tokens_in_split", "documents", "loss", "perplexity", "bits_per_char")} for s in ("val", "test")},
        "sample": sample(f"{run}/samples.txt"),
        "flores": {"own": ours[l["code"]]["bits_per_char"], "gold": gold, "other": {c: v["bits_per_char"] for c, v in ours.items()},
                   "ownS": sent(ours[l["code"]]), "goldS": {s: sent(t) for s, t in gtexts.items()}, "otherS": {c: sent(v) for c, v in ours.items()},
                   "chars": ours[l["code"]]["chars"], "sentences": ours[l["code"]]["sentences"]},
        "leak": LEAK.get(l["name"], LEAK_SAME),
        "hf": m.get("published_model_hf_id"), "hfName": f"pgopalan/{l['name']}_base_model_100m", "sha": m["results"]["model_safetensors_sha256"],
    }

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Base models dashboard: Tamil, Malayalam, Hindi, Urdu</title>
<style>
:root{--bg:#f7f7f4;--surface:#ffffff;--text:#1c1c1a;--muted:#5e5e58;--line:#d9d9d2;--accent:#1f5fbf;--accent-soft:#e6eefb;--bar:#a4a49d;--grid:#e9e9e3;
--c0:#1f5fbf;--c1:#b4530b;--c2:#0b7a6b;--c3:#8a3fa8}
@media (prefers-color-scheme:dark){:root{--bg:#151514;--surface:#1e1e1d;--text:#ececea;--muted:#a5a59f;--line:#3a3a37;--accent:#74aaff;--accent-soft:#1d2a40;--bar:#6f6f69;--grid:#2c2c2a;
--c0:#74aaff;--c1:#f0a35e;--c2:#4fc9b5;--c3:#cf9cf0}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Sans","Noto Sans Tamil","Noto Sans Malayalam","Noto Sans Devanagari","Noto Nastaliq Urdu",sans-serif}
.wrap{max-width:1240px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:1.7rem;line-height:1.2;margin:0 0 6px;text-wrap:balance}
.sub{color:var(--muted);margin:0 0 18px;max-width:78ch}
.switch{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px;align-items:center}
.switch .lbl{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-right:4px}
.switch button{font:inherit;font-weight:600;color:var(--text);background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:6px 16px;cursor:pointer;display:inline-flex;align-items:center;gap:8px}
.switch button:hover{border-color:var(--accent)}
.switch button:focus-visible,.flow button:focus-visible,.nav button:focus-visible,.link:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.switch button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--surface)}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block;flex:none}
.switch button[aria-pressed="true"] .dot{outline:2px solid var(--surface)}
.switch .all{margin-left:8px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:26px}
.tile{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.tile .k{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.tile .v{font-size:1.55rem;font-weight:650;font-variant-numeric:tabular-nums;line-height:1.25}
.tile .n{font-size:.82rem;color:var(--muted)}
.summary{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin-bottom:26px}
.layout{display:grid;grid-template-columns:290px minmax(0,1fr);gap:26px;align-items:start}
.flow{list-style:none;margin:0;padding:0;position:sticky;top:16px}
.flow li{position:relative;padding-bottom:22px}
.flow li:not(:last-child)::after{content:"";position:absolute;left:26px;bottom:3px;height:16px;border-left:2px solid var(--line)}
.flow li:not(:last-child)::before{content:"";position:absolute;left:21px;bottom:1px;border:6px solid transparent;border-top-color:var(--line);border-bottom:0}
.flow button{display:grid;grid-template-columns:28px 1fr;gap:10px;width:100%;text-align:left;font:inherit;color:inherit;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 12px;cursor:pointer}
.flow button:hover{border-color:var(--accent)}
.flow button[aria-selected="true"]{border-color:var(--accent);background:var(--accent-soft);box-shadow:inset 3px 0 0 var(--accent)}
.flow .num{width:28px;height:28px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center;font-size:.85rem;font-weight:600;background:var(--bg)}
.flow button[aria-selected="true"] .num{background:var(--accent);border-color:var(--accent);color:var(--surface)}
.flow .t{font-weight:600;line-height:1.25}
.flow .d{font-size:.83rem;color:var(--muted);line-height:1.3;margin-top:2px}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:22px 24px;min-width:0}
.head{display:flex;justify-content:space-between;gap:12px;align-items:baseline;flex-wrap:wrap}
.panel h2{margin:0 0 4px;font-size:1.3rem}
.panel h3{font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:22px 0 8px}
.lead{margin:0 0 6px;max-width:76ch}
.panel p,.panel li{max-width:76ch}
.panel ul{padding-left:1.2em;margin:6px 0}
.panel li{margin:3px 0}
.link{font:inherit;font-size:.88rem;color:var(--accent);background:none;border:1px solid var(--line);border-radius:8px;padding:4px 10px;cursor:pointer;white-space:nowrap}
.link:hover{border-color:var(--accent)}
.tablebox{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.93rem}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:.75rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600;white-space:nowrap}
td.r,th.r{text-align:right}
td.r{white-space:nowrap}
table.wrap{table-layout:fixed}
table.wrap th:first-child{width:26%}
table.wrap td.r{white-space:normal}
table.wrap td.r code{white-space:nowrap;overflow-wrap:normal}
td:first-child{min-width:170px}
tr.hi td,td.hi{background:var(--accent-soft);font-weight:600}
.rule{font-size:.82rem;color:var(--muted);max-width:46ch;line-height:1.35}
code{font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:0 4px;overflow-wrap:anywhere}
.cond{display:inline-block;font-size:.78rem;border:1px solid var(--line);border-radius:999px;padding:1px 9px;margin:0 6px 6px 0;color:var(--muted)}
.files{font-size:.88rem;color:var(--muted)}
.chart{margin:8px 0 18px}
.chart .cap{font-weight:600;font-size:.95rem}
.chart .note{font-size:.8rem;color:var(--muted)}
.chart svg{display:block;width:100%;height:auto;overflow:visible}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:.85rem;margin:2px 0 4px}
.legend span{display:inline-flex;align-items:center;gap:6px}
.tip{position:fixed;pointer-events:none;background:var(--text);color:var(--bg);font-size:.8rem;padding:5px 9px;border-radius:6px;display:none;z-index:5;font-variant-numeric:tabular-nums;line-height:1.45}
.bars{display:grid;grid-template-columns:max-content minmax(60px,1fr) max-content;gap:6px 10px;align-items:center;font-size:.92rem;font-variant-numeric:tabular-nums;margin:8px 0 6px}
.bars .track{height:16px}
.bars .fill{height:100%;background:var(--bar);border-radius:0 4px 4px 0}
.bars .lab.ours-l{font-weight:600}
.sample{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:.95rem;line-height:1.8;margin:6px 0 12px}
.sample b{font-weight:600;color:var(--accent)}
.sname{font-weight:600;font-size:.9rem;display:flex;align-items:center;gap:7px;margin-top:10px}
details{margin-top:28px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 16px}
summary{cursor:pointer;font-weight:600}
details ol{max-width:80ch}
a{color:var(--accent)}
.nav{display:flex;justify-content:space-between;gap:10px;margin-top:22px;border-top:1px solid var(--line);padding-top:14px}
.nav button{font:inherit;color:var(--accent);background:none;border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer}
.nav button:disabled{visibility:hidden}
@media (max-width:860px){.layout{grid-template-columns:1fr}.flow{position:static}.panel{padding:18px 16px}.switch .all{margin-left:0}}
@media print{.flow,.nav,.switch{display:none}.layout{display:block}}
</style>
</head>
<body>
<div class="wrap">
<h1>Base models dashboard: Tamil, Malayalam, Hindi, Urdu</h1>
<p class="sub">Four single-language models, each trained from an untrained state on 100 million tokens of FineWeb-2 text, all built the same way. Choose a model, or all four together, then click a box in the flow chart to see what was done at that step, the numbers, and the files behind them. Status as of __STATUS__.</p>

<div class="switch" id="switch" role="group" aria-label="Model shown"></div>
<div id="top"></div>

<div class="layout">
<ol class="flow" id="flow" role="tablist" aria-label="Steps of the build"></ol>
<div class="panel" id="panel">
 <div id="body"></div>
 <div class="nav"><button id="prev">&larr; Previous step</button><button id="next">Next step &rarr;</button></div>
</div>
</div>

<details>
<summary>The 12 corpus conditions every model follows</summary>
<ol>
<li>Every model is built the same way; any change to the specification is asked first.</li>
<li>Base models only, no instruction tuning.</li>
<li>FineWeb-2 for every language; no other data source.</li>
<li>Train on FineWeb-2's train split; the test split is kept for evaluation.</li>
<li>Native script for each language.</li>
<li>Gemma 3 tokenizer (<code>google/gemma-3-1b-pt</code>, tokenizer only, no weights); no tokenizer is trained.</li>
<li>Vocabulary size 262,144 and tied word embeddings.</li>
<li>100M Gemma tokens per language, one pass over the data.</li>
<li>The first four models are Tamil, Malayalam, Hindi and Urdu.</li>
<li>Before training, remove text not in the model's language (90% script check plus language ID, in the manner of <code>run_mixed_language_audit.py</code>) and any FLORES test sentences; then train on exactly 100M randomly sampled Gemma tokens with the same settings.</li>
<li>A checkpoint after every 500 steps.</li>
<li>No machine-translated text; English words are filtered except brand names; numbers are allowed; the same filter for all languages.</li>
</ol>
</details>
</div>
<div class="tip" id="tip"></div>

<script>
const D = __DATA__;
const ORDER=D.order, $=id=>document.getElementById(id);
const n=v=>v.toLocaleString('en-US'), f=(v,d)=>v.toFixed(d), M=v=>(v/1e6).toFixed(1)+'M';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const col=name=>`var(--c${ORDER.indexOf(name)})`, dot=name=>`<span class="dot" style="background:${col(name)}"></span>`;
let sel='all', cur=0;
const S=()=>sel==='all'?ORDER:[sel], multi=()=>sel==='all';
const who=()=>multi()?'all four models':'the '+sel+' model';

// A table with one row per item and one value column per model shown.
// row = [label, rule or '', L => value | [value, highlight], {hi:true} for a highlighted row]
function tbl(rows,first,wrap){
 const names=S();
 let h=`<div class="tablebox"><table${wrap?' class="wrap"':''}><tr><th>${first||'Item'}</th>`+(multi()?names.map(x=>`<th class="r">${dot(x)} ${x}</th>`).join(''):'<th class="r">Value</th>')+'</tr>';
 for(const [lab,rule,fn,o] of rows){
  h+=`<tr${o&&o.hi?' class="hi"':''}><td>${lab}${rule?`<div class="rule">${rule}</div>`:''}</td>`;
  for(const x of names){let v=fn(D.L[x]),hi=false;if(Array.isArray(v)){hi=v[1];v=v[0]}h+=`<td class="r${hi?' hi':''}">${v}</td>`}
  h+='</tr>'}
 return h+'</table></div>'}
const plain=(head,rows)=>'<div class="tablebox"><table><tr>'+head.map(x=>`<th>${x}</th>`).join('')+'</tr>'+rows.map(r=>`<tr${r.hi?' class="hi"':''}>`+r.c.map(x=>`<td>${x}</td>`).join('')+'</tr>').join('')+'</table></div>';
const conds=a=>a.map(x=>`<span class="cond">${x}</span>`).join('');
const files=a=>`<p class="files">Files: ${a.map(x=>`<code>${x}</code>`).join(', ')}</p>`;
const perLang=p=>multi()?`&lt;language&gt;_model_new/${p}`:`${sel}_model_new/${p}`;
const pct=(a,b)=>(a/b*100).toFixed(1)+'%';

const STEPS=[
{t:'Source text',d:()=>multi()?'FineWeb-2, four languages':`FineWeb-2, ${sel}, ${M(D.L[sel].ft.docs_in_split)} documents`,
 body:()=>`<p class="lead">All text comes from FineWeb-2, one language configuration for each model. No other data source is used.</p>
 ${conds(['Condition 3: FineWeb-2 only','Condition 4: train split for training','Condition 5: native script'])}
 ${tbl([
  ['Dataset configuration','<code>HuggingFaceFW/fineweb-2</code>, licence ODC-By 1.0',L=>`<code>${L.code}</code>`],
  ['Train split, documents','',L=>n(L.ft.docs_in_split)],
  ['Share of the train split drawn at random','Only 100M tokens are needed, so a random part is drawn (by a hash of each document id) and filtered',L=>(L.fraction*100).toFixed(0)+'%'],
  ['Documents drawn','',L=>n(L.ft.docs_drawn)],
  ['Test split, documents','Kept for evaluation and never trained on',L=>n(L.fe.docs_in_split)]])}
 <h3>Notes</h3><ul>
 <li>The draw is sized so that every language has about four times the text that training uses. Hindi has by far the largest train split, so its share is the smallest.</li>
 <li>The SHA-256 of every downloaded file is recorded, so the exact input can be checked later.</li>
 <li>The download and all heavy work ran as Slurm jobs on the Hopper cluster.</li></ul>
 ${files(['scripts/download_fineweb2.slurm','scripts/languages.tsv',perLang('stats/fineweb2_sha256.txt')])}`},

{t:'Filtering',d:()=>'Machine translation, script, language ID, FLORES',
 body:()=>`<p class="lead">Each document passes the same filters, in this order. The same code and settings are used for every language; only the script name, the language-ID label and the FLORES code differ.</p>
 ${conds(['Condition 10: script check, language ID, FLORES removal','Condition 12: no machine-translated text, English words limited'])}
 <h3>Removed from the train draw</h3>
 ${tbl([
  ['Machine translation, documents',`Documents from a list of ${D.L[ORDER[0]].mtSites} machine-translation sites, or that state they are machine translated`,L=>n(L.ft.docs_dropped_mt_domain+(L.ft.docs_dropped_mt_marker||0))],
  ['Script, 90% rule, paragraphs','A paragraph is kept when at least 90% of its words are in the language\'s script',L=>n(L.ft.paragraphs_dropped_script)],
  ['English words, paragraphs','At most two Latin-letter words in a paragraph (room for a brand name); digits are allowed',L=>n(L.ft.paragraphs_dropped_latin)],
  ['No words, paragraphs','Paragraphs with no words at all (symbols, numbers only)',L=>n(L.ft.paragraphs_dropped_no_words)],
  ['Language ID, paragraphs','fastText <code>lid.176</code>, following <code>run_mixed_language_audit.py</code> and its settings (500-character pieces, confidence at least 0.5)',L=>n((L.ft.paragraphs_dropped_language_other||0)+(L.ft.paragraphs_dropped_language_unsure||0))],
  ['Language ID, whole documents','',L=>n((L.ft.docs_dropped_language_other||0)+(L.ft.docs_dropped_language_unsure||0))],
  ['Nothing left, documents','Documents with no paragraph left after the filters above',L=>n(L.ft.docs_dropped_nothing_left)],
  ['FLORES sentences',`Any sentence equal to one of the ${n(D.L[ORDER[0]].floresSents)} FLORES dev and devtest sentences of the language is cut out`,L=>'none found']],'Filter')}
 <h3>Result</h3>
 ${tbl([
  ['Train: documents drawn','',L=>n(L.ft.docs_drawn)],
  ['Train: documents kept','',L=>n(L.ft.docs_kept)],
  ['Train: paragraphs kept','',L=>`${n(L.ft.paragraphs_kept)} of ${n(L.ft.paragraphs_in)}`],
  ['Train: share of the characters kept','',L=>pct(L.ft.chars_kept,L.ft.chars_in)],
  ['Train: words kept','',L=>n(L.ft.words_kept),{hi:true}],
  ['Test: documents kept','The whole test split goes through exactly the same filters',L=>`${n(L.fe.docs_kept)} of ${n(L.fe.docs_in_split)}`],
  ['Test: words kept','',L=>n(L.fe.words_kept)]])}
 <h3>Notes</h3><ul>
 <li>Urdu and Hindi lose more paragraphs to language ID than Tamil and Malayalam, because other languages are written in the Arabic and Devanagari scripts; the Tamil and Malayalam scripts are used almost only for those languages.</li>
 <li>Examples of dropped text are kept for inspection.</li></ul>
 ${files(['scripts/filter_corpus.py','scripts/mt_domains.txt','scripts/mt_markers.txt','external/mixed_language_audit/',perLang('stats/filter_train_stats.json'),perLang('stats/filter_test_stats.json'),perLang('stats/filter_train_dropped_samples.jsonl')])}`},

{t:'Tokens and sampling',d:()=>'Gemma 3 tokenizer, exactly 100M tokens',
 body:()=>`<p class="lead">The filtered text is turned into token ids with the Gemma 3 tokenizer, and exactly 100,000,000 tokens of randomly ordered documents become the training text of each model.</p>
 ${conds(['Condition 6: Gemma 3 tokenizer, no weights','Condition 8: 100M tokens','Condition 10: random sample, exact count'])}
 ${tbl([
  ['Training: tokens','One pass',L=>n(L.tok.train.tokens),{hi:true}],
  ['Training: documents','',L=>n(L.tok.train.documents)],
  ['Training: words','',L=>n(L.tok.train.words)],
  ['Training: characters','',L=>n(L.tok.train.chars)],
  ['Gemma tokens per word','',L=>f(L.tpw,2)],
  ['Validation: tokens','Held out from the train split; never trained on',L=>n(L.tok.val.tokens)],
  ['Validation: documents','',L=>n(L.tok.val.documents)],
  ['Test: tokens','FineWeb-2\'s own test split; final measurement only',L=>n(L.tok.test.tokens)],
  ['Test: documents','',L=>n(L.tok.test.documents)]],'Part')}
 <h3>How</h3><ul>
 <li>Tokenizer: <code>google/gemma-3-1b-pt</code>, tokenizer files only. No tokenizer was trained and no Gemma weights are used. Vocabulary 262,144. The same tokenizer file (same SHA-256) is used for all four languages.</li>
 <li>Each document is stored as a start token, its tokens, and an end token.</li>
 <li>Documents are taken in a uniform random order. The first ones form the validation slice (whole documents, so the slice is a little over 1M tokens); the following ones are the training text, and the last document is cut short so that the count is exactly 100,000,000.</li>
 <li>The same 100M tokens hold very different amounts of text: the tokenizer needs ${f(D.L.Malayalam.tpw,2)} tokens for a Malayalam word but ${f(D.L.Hindi.tpw,2)} for a Hindi word. This is why loss per token cannot be compared between the languages.</li>
 <li>No document is shared between training, validation and test. The SHA-256 of each token file is recorded.</li></ul>
 ${files(['scripts/prepare_tokens.py',perLang('stats/tokens_meta.json'),'configs/data_manifest.json'])}`},

{t:'Model',d:()=>'Llama-style decoder, 184.6M parameters',
 body:()=>`<p class="lead">A small decoder-only language model, started from random weights. The architecture is fixed and is the same for all four languages: the <code>config.json</code> files of the four models are identical (same SHA-256).</p>
 ${conds(['Condition 2: base model only','Condition 7: vocabulary 262,144, tied embeddings'])}
 ${plain(['Item','Value, same for every model'],[
  {c:['Type','Llama-style causal language model (<code>LlamaForCausalLM</code>): RMSNorm, rotary positions, SiLU-gated MLP, no biases']},
  {c:['Layers','12']},{c:['Hidden size','512']},{c:['Attention heads','8']},{c:['MLP size','2,048']},{c:['Context length','512 tokens']},
  {c:['Vocabulary','262,144, input and output embeddings tied']},{c:['Dropout','0']},
  {c:['Parameters',n(D.L[ORDER[0]].params)+' (about 134M in the embedding table, 50M in the layers)'],hi:true}])}
 <h3>Note</h3><ul><li>Most of the parameters sit in the embedding table, because the Gemma vocabulary is large. The part that does the language modelling is about 50M parameters.</li></ul>
 ${files(['scripts/pretrain.py','configs/train_manifest.json',perLang('models/lr8e-4/final/config.json')])}`},

{t:'Training',d:()=>'12,207 steps, learning rate 8e-4, curves',
 body:()=>{const T=D.L.Tamil;return `<p class="lead">One pass over the 100M tokens: 12,207 steps of 8,192 tokens. The peak learning rate was chosen once, on Tamil, and the same rate and the same command were used for the other three models.</p>
 ${conds(['Condition 1: every model built the same way','Condition 8: one pass, no repeated epochs','Condition 11: checkpoint every 500 steps'])}
 ${tbl([
  ['Peak learning rate','',L=>L.lrate.toExponential().replace('e-','e-')],
  ['Steps','',L=>n(L.steps)],
  ['Training time, minutes','',L=>Math.round(L.hours*60)],
  ['Tokens per second','Average after the first 1,000 steps',L=>n(L.tps)],
  ['Training loss at the end','Mean of the last steps, per Gemma token',L=>f(L.trainLoss,4)],
  ['Validation loss at the last step','',L=>f(L.res.val.loss,4),{hi:true}],
  ['Trained on','',L=>L.trained],
  ['Hopper job','',L=>L.job]])}
 <h3>Learning-rate choice (Tamil runs)</h3>
 ${plain(['Peak learning rate','Validation loss','Perplexity','Outcome'],T.lr.map(r=>({c:[r[0],f(r[1],4),f(r[2],2),r[0]==='8e-4'?'Chosen: this run is the Tamil model, and 8e-4 is used for Malayalam, Hindi and Urdu':''],hi:r[0]==='8e-4'})))}
 <p>The loss is worse on both sides of 8e-4, so the best rate lies inside the tested range. Each run started from an untrained model and made one full pass. The validation slice was used for this choice; the test split was not. No rate search was repeated for the other three languages.</p>
 <h3>Curves${multi()?' of the four runs':' of the '+sel+' run'}</h3>
 <div class="chart"><div class="cap">Training loss</div><div id="c1"></div><div class="note">One point every 50 steps. The first 500 steps (loss falling from ${f(T.startLoss,1)}) are not drawn.</div></div>
 <div class="chart"><div class="cap">Validation loss</div><div id="c2"></div><div class="note">Measured every 500 steps on the held-out slice. In every run the lowest value is at the last step.</div></div>
 <div class="chart"><div class="cap">Validation perplexity</div><div id="c3"></div><div class="note">exp(validation loss), per Gemma token.</div></div>
 ${multi()?'<p>The four curves have the same shape. Their heights differ because a token carries a different amount of text in each language; see bits per character in step 6 for a fair comparison.</p>':''}
 <h3>Training values, same for every model</h3>
 ${plain(['Item','Value'],[
  {c:['Step size','16 windows of 512 tokens = 8,192 tokens']},
  {c:['Optimizer','AdamW, betas 0.9 and 0.95, weight decay 0.1 on the weight matrices']},
  {c:['Schedule','Linear warm-up for 600 steps, then a cosine fall to zero']},
  {c:['Other','Gradient clipping 1.0, bfloat16 mixed precision, seed 1']},
  {c:['Hardware','One NVIDIA A100 80GB for each run']},
  {c:['Saved models','Every 500 steps and after the last step (25 in all)']}])}
 ${files(['scripts/pretrain.py','scripts/pretrain.slurm',perLang('stats/lr_test/lr8e-4/')+' (log.tsv, eval.tsv, run.json)'])}`}},

{t:'Validation and test',d:()=>multi()?'Loss, perplexity, bits per character':`Loss ${f(D.L[sel].res.val.loss,4)} and ${f(D.L[sel].res.test.loss,4)}`,
 body:()=>`<p class="lead">Each finished model was measured once on its held-out validation slice and once on its whole filtered FineWeb-2 test split.</p>
 ${conds(['Condition 4: test split kept for evaluation'])}
 ${tbl([
  ['Validation: tokens','',L=>n(L.res.val.tokens_in_split)],
  ['Validation: loss','',L=>f(L.res.val.loss,4)],
  ['Validation: perplexity','',L=>f(L.res.val.perplexity,2)],
  ['Validation: bits per character','',L=>f(L.res.val.bits_per_char,3)],
  ['Test: tokens','',L=>n(L.res.test.tokens_in_split)],
  ['Test: documents','',L=>n(L.res.test.documents)],
  ['Test: loss','Per Gemma token',L=>f(L.res.test.loss,4)],
  ['Test: perplexity','Per Gemma token',L=>f(L.res.test.perplexity,2)],
  ['Test: bits per character','Does not depend on the tokenizer',L=>f(L.res.test.bits_per_char,3),{hi:true}],
  ['Hopper job','',L=>L.evaljob]],'Measured')}
 ${multi()?'<h3>Test split, bits per character (lower is better)</h3><div class="bars" id="b0"></div>':''}
 <h3>Notes</h3><ul>
 <li>Loss and perplexity are per Gemma token, so they cannot be compared between the languages or with models that use another tokenizer. Bits per character can.</li>
 <li>For every model the evaluation script gives the same validation loss as the training run, which shows that the script and the saved model agree.</li>
 <li>The test split was used only for this final measurement, not for any choice.</li></ul>
 <h3>What the model${multi()?'s write':' writes'}</h3>
 <p>The opening in colour was given; the rest was generated (temperature 0.8, top-p 0.9) at the last step. The content is made up, as expected from a small base model. Nobody on the project has checked the Malayalam, Hindi or Urdu text for fluency.</p>
 ${S().map(x=>{const L=D.L[x];return (multi()?`<div class="sname">${dot(x)} ${x}</div>`:'')+`<div class="sample" lang="${L.html}" dir="${L.dir}"><b>${esc(L.sample[0])}</b>${esc(L.sample[1])}</div>`}).join('')}
 ${files(['scripts/eval_test.py',perLang('stats/test_eval.json'),perLang('stats/lr_test/lr8e-4/samples.txt')])}`},

{t:'FLORES+ checks',d:()=>'Goldfish comparison, other languages, bits per sentence',
 body:()=>{const one=multi()?null:D.L[sel];return `<p class="lead">Checks on the 1,012 sentences of FLORES+ devtest for each language, in bits per character (lower is better). Bits per character does not depend on the tokenizer, so different models can be compared.</p>
 <h3>Is the score in a normal range? Our model against the Goldfish models of the same language</h3>
 ${one?'<div class="bars" id="b1"></div>':tbl([
  ['Goldfish 5mb','',L=>f(L.flores.gold['5mb'],3)],
  ['Goldfish 10mb','',L=>f(L.flores.gold['10mb'],3)],
  ['Our model','100M Gemma tokens of filtered FineWeb-2',L=>f(L.flores.own,3),{hi:true}],
  ['Goldfish 100mb','',L=>f(L.flores.gold['100mb'],3)],
  ['Goldfish 1000mb','',L=>f(L.flores.gold['1000mb'],3)]],'Model, scored on its own language')}
 <p>${one?`The ${sel} model (${f(one.flores.own,3)}) sits`:'Every one of our models sits'} between the public Goldfish 10mb and 100mb models of the same language, close to the 100mb one and behind the 1000mb one.</p>
 <h3>Is the score about the language? Our model${multi()?'s':''} on every language's sentences</h3>
 ${one?'<div class="bars" id="b2"></div>':tbl(Object.keys(D.codeName).map(c=>[D.codeName[c]+' sentences','',L=>[f(L.flores.other[c],3),c===L.code]]),'Scored on')}
 <p>${multi()?'Each model is best by a wide margin on its own language (highlighted) and far worse on the other four':'Every other language is far worse than '+sel}, so ${multi()?'each model':'the model'} learned its language specifically.</p>
 <h3>Bits per sentence</h3>
 <p>Total bits of all sentences divided by the 1,012 sentences (lower is better). FLORES+ holds the same 1,012 sentences in every language, so this number compares the languages on the same content, whatever the script or the length of the words.</p>
 ${tbl([
  ['Goldfish 5mb','',L=>f(L.flores.goldS['5mb'],1)],
  ['Goldfish 10mb','',L=>f(L.flores.goldS['10mb'],1)],
  ['Our model','',L=>f(L.flores.ownS,1),{hi:true}],
  ['Goldfish 100mb','',L=>f(L.flores.goldS['100mb'],1)],
  ['Goldfish 1000mb','',L=>f(L.flores.goldS['1000mb'],1)],
  ['Characters per sentence, average','Why bits per sentence and bits per character rank the languages differently',L=>f(L.flores.chars/L.flores.sentences,1)]],'Model, scored on its own language')}
 ${tbl(Object.keys(D.codeName).map(c=>[D.codeName[c]+' sentences','',L=>[f(L.flores.otherS[c],1),c===L.code]]),'Our model'+(multi()?'s':'')+', scored on')}
 <p>Against Goldfish the order is the same as in bits per character, because every model of a language is scored on the same sentences. Bits per sentence is the loss of a whole sentence, so it is not defined for the FineWeb-2 test split, which is stored as documents and not as sentences.</p>
 <h3>Notes</h3><ul>
 <li>FLORES is a different kind of text from web pages, so a higher number here than on the FineWeb-2 test split is expected.</li>
 ${S().map(x=>`<li>No leak, ${x}: ${D.L[x].leak}</li>`).join('')}
 <li>Method: each sentence is scored by itself after the model's start token; total bits are divided by the characters of all sentences. All models were measured with the same script on the same sentence files.</li>
 <li>These measurements ran on a laptop CPU. Nothing was trained.</li></ul>
 ${files(['scripts/eval_flores.py',perLang('stats/flores/'),'configs/train_manifest.json (results block)'])}`}},

{t:'Release',d:()=>'Hugging Face, GitHub, copies',
 body:()=>`<p class="lead">Where ${who()} and ${multi()?'their':'its'} records are kept. Only the Tamil model is on Hugging Face so far.</p>
 ${tbl([
  ['Hugging Face name','Language name + <code>_base_model_100m</code>, under the account <code>pgopalan</code>',L=>{const nm=L.hfName.split('/')[1].replace('_','_<wbr>');return L.hf?`<a href="https://huggingface.co/${L.hf}">${nm}</a>`:nm}],
  ['Hugging Face status','',L=>L.hf?'Public':'Not uploaded yet'],
  ['Weights, SHA-256','<code>model.safetensors</code>, 738 MB',L=>`<code>${L.sha.slice(0,8)}…${L.sha.slice(-4)}</code>`],
  ['Copies of the final model','Same checksum in the three places',L=>'Hopper scratch, Hopper home, laptop'],
  ['Saved models of every 500 steps','About 21 GB for each model',L=>'Hopper scratch only'],
  ['Manifest run','<code>configs/train_manifest.json</code>',L=>`<code>${L.name.toLowerCase()}_lr8e-4</code>`]],'Item',true)}
 <h3>Shared records</h3><ul>
 <li>GitHub: <a href="https://github.com/ponyta3/Nulliglot/tree/main/Praveen_model">ponyta3/Nulliglot, folder Praveen_model</a>: scripts, statistics, manifests, history. Weights are not in git.</li>
 <li><code>configs/train_manifest.json</code> and <code>configs/data_manifest.json</code>: architecture, training values, data sources, and the results of the four runs.</li>
 <li>The laptop, GitHub and both Hopper folders are compared by checksum after every step.</li></ul>
 <h3>Licence</h3><ul>
 <li>Tamil model on Hugging Face: weights and configuration under CC BY 4.0.</li>
 <li>Tokenizer files: Google's, copied unchanged from <code>google/gemma-3-1b-pt</code>, under the Gemma Terms of Use. No Gemma weights are loaded.</li>
 <li>Training text: FineWeb-2, ODC-By 1.0.</li></ul>
 <h3>Not done</h3><ul><li>Malayalam, Hindi and Urdu are not uploaded to Hugging Face and have no model card yet. Their names are decided (shown above); the upload waits for a separate instruction.</li></ul>`}
];

function topBox(){
 if(!multi()){const L=D.L[sel],g=Object.values(L.flores.gold);
  $('top').innerHTML=`<div class="tiles">
  <div class="tile"><div class="k">Parameters</div><div class="v">${M(L.params)}</div><div class="n">12 layers, hidden size 512</div></div>
  <div class="tile"><div class="k">Training text</div><div class="v">100M tokens</div><div class="n">${M(L.tok.train.words)} ${sel} words, one pass</div></div>
  <div class="tile"><div class="k">Validation loss</div><div class="v">${f(L.res.val.loss,4)}</div><div class="n">perplexity ${f(L.res.val.perplexity,2)}</div></div>
  <div class="tile"><div class="k">FineWeb-2 test</div><div class="v">${f(L.res.test.bits_per_char,3)}</div><div class="n">bits per character</div></div>
  <div class="tile"><div class="k">FLORES+ devtest</div><div class="v">${f(L.flores.own,3)}</div><div class="n">bits per character; Goldfish ${f(Math.min(...g),3)} to ${f(Math.max(...g),3)}</div></div>
  <div class="tile"><div class="k">FLORES+ per sentence</div><div class="v">${f(L.flores.ownS,1)}</div><div class="n">bits per sentence; Goldfish 100mb ${f(L.flores.goldS['100mb'],1)}</div></div></div>`;return}
 $('top').innerHTML='<div class="summary">'+tbl([
  ['Training words in the 100M tokens','',L=>M(L.tok.train.words)],
  ['Validation loss','',L=>f(L.res.val.loss,4)],
  ['Test loss','',L=>f(L.res.test.loss,4)],
  ['Test perplexity','',L=>f(L.res.test.perplexity,2)],
  ['Test, bits per character','',L=>f(L.res.test.bits_per_char,3)],
  ['FLORES+ devtest, bits per character','',L=>f(L.flores.own,3)],
  ['Goldfish 100mb on the same sentences','',L=>f(L.flores.gold['100mb'],3)],
  ['FLORES+ devtest, bits per sentence','',L=>f(L.flores.ownS,1)],
  ['Goldfish 100mb, bits per sentence','',L=>f(L.flores.goldS['100mb'],1)]],'Key numbers')+'</div>'}

const tip=$('tip'), NS='http://www.w3.org/2000/svg';
function el(t,a,x){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(x!=null)e.textContent=x;return e}
// series = [{name, pts:[[step,value]]}]
function line(id,series,name,dec){
 const box=$(id);box.textContent='';
 if(series.length>1){const lg=document.createElement('div');lg.className='legend';lg.innerHTML=series.map(s=>`<span>${dot(s.name)}${s.name}</span>`).join('');box.append(lg)}
 const W=720,H=series.length>1?290:250,m={l:52,r:series.length>1?104:60,t:10,b:30},ys=series.flatMap(s=>s.pts.map(p=>p[1]));
 const x0=0,x1=12207;let lo=Math.min(...ys),hi=Math.max(...ys);const pad=(hi-lo)*.08;lo-=pad;hi+=pad;
 const X=v=>m.l+(v-x0)/(x1-x0)*(W-m.l-m.r),Y=v=>H-m.b-(v-lo)/(hi-lo)*(H-m.t-m.b);
 const s=el('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':name+' by training step'});
 const st=(hi-lo)/4;for(let i=0;i<=4;i++){const v=lo+st*i;s.append(el('line',{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),stroke:'var(--grid)'}),el('text',{x:m.l-8,y:Y(v)+4,'text-anchor':'end','font-size':12,fill:'var(--muted)'},v.toFixed(dec)))}
 for(const v of [0,2000,4000,6000,8000,10000,12000])s.append(el('text',{x:X(v),y:H-8,'text-anchor':'middle','font-size':12,fill:'var(--muted)'},v.toLocaleString('en-US')));
 s.append(el('text',{x:X(12000)+26,y:H-8,'text-anchor':'start','font-size':12,fill:'var(--muted)'},'step'));
 for(const q of series)s.append(el('path',{d:q.pts.map((p,i)=>(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join(''),fill:'none',stroke:col(q.name),'stroke-width':2,'stroke-linejoin':'round'}));
 // end labels, pushed apart so they do not overlap
 const ends=series.map(q=>{const p=q.pts[q.pts.length-1];return {q,p,y:Y(p[1])}}).sort((a,b)=>a.y-b.y);
 for(let i=1;i<ends.length;i++)if(ends[i].y-ends[i-1].y<14)ends[i].y=ends[i-1].y+14;
 for(const e of ends){s.append(el('circle',{cx:X(e.p[0]),cy:Y(e.p[1]),r:4,fill:col(e.q.name),stroke:'var(--surface)','stroke-width':2}),
  el('text',{x:X(e.p[0])+8,y:e.y+4,'font-size':12.5,'font-weight':600,fill:'var(--text)'},e.p[1].toFixed(dec)+(series.length>1?' '+e.q.name:'')))}
 const cross=el('line',{y1:m.t,y2:H-m.b,stroke:'var(--muted)','stroke-dasharray':'3 3',visibility:'hidden'});s.append(cross);
 const dots=series.map(q=>{const c=el('circle',{r:4.5,fill:col(q.name),stroke:'var(--surface)','stroke-width':2,visibility:'hidden'});s.append(c);return c});
 const hit=el('rect',{x:m.l,y:m.t,width:W-m.l-m.r,height:H-m.t-m.b,fill:'transparent'});s.append(hit);
 hit.addEventListener('pointermove',e=>{const r=s.getBoundingClientRect(),vx=x0+((e.clientX-r.left)/r.width*W-m.l)/(W-m.l-m.r)*(x1-x0);
  const near=series.map(q=>{let b=q.pts[0];for(const p of q.pts)if(Math.abs(p[0]-vx)<Math.abs(b[0]-vx))b=p;return b});
  cross.setAttribute('x1',X(near[0][0]));cross.setAttribute('x2',X(near[0][0]));cross.setAttribute('visibility','visible');
  near.forEach((b,i)=>{dots[i].setAttribute('cx',X(b[0]));dots[i].setAttribute('cy',Y(b[1]));dots[i].setAttribute('visibility','visible')});
  tip.innerHTML=`<b>step ${near[0][0].toLocaleString('en-US')}</b>, ${name.toLowerCase()}<br>`+series.map((q,i)=>`${series.length>1?dot(q.name)+' '+q.name+' ':''}${near[i][1].toFixed(dec)}`).join('<br>');tip.style.display='block';
  tip.style.left=Math.min(e.clientX+14,window.innerWidth-tip.offsetWidth-8)+'px';tip.style.top=Math.max(4,e.clientY-tip.offsetHeight-10)+'px'});
 hit.addEventListener('pointerleave',()=>{cross.setAttribute('visibility','hidden');dots.forEach(c=>c.setAttribute('visibility','hidden'));tip.style.display='none'});
 box.append(s)}
// rows = [label, value, bold?, colour?]
function bars(id,rows,max){const b=$(id);if(!b)return;for(const [lab,v,ours,c] of rows){const l=document.createElement('div');l.className='lab'+(ours?' ours-l':'');l.textContent=lab;
 const t=document.createElement('div');t.className='track';const fl=document.createElement('div');fl.className='fill';if(c)fl.style.background=c;fl.style.width=(v/max*100)+'%';t.append(fl);
 const x=document.createElement('div');x.textContent=v.toFixed(3);if(ours)x.style.fontWeight=600;b.append(l,t,x)}}

function after(){
 if(cur===4){const ss=S().map(x=>D.L[x]);
  line('c1',ss.map(L=>({name:L.name,pts:L.train})),'Training loss',2);
  line('c2',ss.map(L=>({name:L.name,pts:L.val.map(p=>[p[0],p[1]])})),'Validation loss',2);
  line('c3',ss.map(L=>({name:L.name,pts:L.val.map(p=>[p[0],p[2]])})),'Validation perplexity',1)}
 if(cur===5&&multi())bars('b0',ORDER.map(x=>[x,D.L[x].res.test.bits_per_char,0,col(x)]),1.5);
 if(cur===6&&!multi()){const L=D.L[sel],g=L.flores.gold,c=col(sel);
  bars('b1',[['Goldfish '+sel+' 5mb',g['5mb']],['Goldfish '+sel+' 10mb',g['10mb']],['Our '+sel+' model',L.flores.own,1,c],['Goldfish '+sel+' 100mb',g['100mb']],['Goldfish '+sel+' 1000mb',g['1000mb']]].sort((a,b)=>b[1]-a[1]),2.4);
  bars('b2',Object.keys(D.codeName).map(k=>[D.codeName[k],L.flores.other[k],k===L.code?1:0,k===L.code?c:null]).sort((a,b)=>a[1]-b[1]),6.6)}}

function render(scroll){
 document.querySelectorAll('#switch button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===sel));
 topBox();
 $('flow').innerHTML=STEPS.map((s,i)=>`<li><button role="tab" data-s="${i}" aria-selected="${i===cur}"><span class="num">${i+1}</span><span><span class="t">${s.t}</span><br><span class="d">${s.d()}</span></span></button></li>`).join('');
 const st=STEPS[cur];
 $('body').innerHTML=`<div class="head"><h2>${cur+1}. ${st.t}${multi()?': all four models':': '+sel}</h2>`+
  (multi()?'':`<button class="link" id="cmp">Compare this step across all four</button>`)+'</div>'+st.body();
 const c=$('cmp');if(c)c.onclick=()=>{sel='all';render()};
 $('prev').disabled=cur===0;$('next').disabled=cur===STEPS.length-1;
 after();
 if(scroll&&window.matchMedia('(max-width:860px)').matches)$('panel').scrollIntoView({behavior:'smooth'});
 history.replaceState(null,'','#'+sel+'-step'+(cur+1))}

$('switch').innerHTML='<span class="lbl">Model</span>'+ORDER.map(x=>`<button data-m="${x}">${dot(x)}${x}</button>`).join('')+'<button class="all" data-m="all">All four together</button>';
$('switch').addEventListener('click',e=>{const b=e.target.closest('button');if(b){sel=b.dataset.m;render()}});
$('flow').addEventListener('click',e=>{const b=e.target.closest('button');if(b){cur=+b.dataset.s;render(true)}});
$('prev').onclick=()=>{cur--;render(true)};$('next').onclick=()=>{cur++;render(true)};
document.addEventListener('keydown',e=>{if(e.target.closest&&e.target.closest('.flow')){const d=e.key==='ArrowDown'?1:e.key==='ArrowUp'?-1:0;
 if(d&&cur+d>=0&&cur+d<STEPS.length){cur+=d;render();document.querySelector(`.flow button[data-s="${cur}"]`).focus();e.preventDefault()}}});
const h=location.hash.match(/^#(\w+)-step(\d)$/);
if(h){if(h[1]==='all'||D.L[h[1]])sel=h[1];const i=+h[2];if(i>=1&&i<=STEPS.length)cur=i-1}
render();
</script>
</body>
</html>
"""
page = HTML.replace("__STATUS__", STATUS).replace("__DATA__", json.dumps(data, separators=(",", ":"), ensure_ascii=False))
open(OUT, "w", encoding="utf-8").write(page)
print("written:", OUT, f"({len(page) // 1024} KB, models: {', '.join(data['order'])})")

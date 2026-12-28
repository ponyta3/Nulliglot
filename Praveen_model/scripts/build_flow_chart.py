#!/usr/bin/env python3
"""Build the review page of a base model: one HTML file with a clickable flow chart.

    python build_flow_chart.py <run folder with log.tsv and eval.tsv> <output html>

The page needs no internet and no other file. The curves are drawn from log.tsv (training
loss) and eval.tsv (validation loss and perplexity) of the run; the text of the page is in this
script. Written for the Tamil model (Tamil_model_new, run lr8e-4).
"""
import csv, json, sys

run, out = sys.argv[1], sys.argv[2]
train = [[int(r["step"]), float(r["loss"])] for r in csv.DictReader(open(f"{run}/log.tsv"), delimiter="\t")]
val = [[int(r["step"]), float(r["val_loss"]), float(r["val_ppl"])] for r in csv.DictReader(open(f"{run}/eval.tsv"), delimiter="\t")]
data = {"train": [p for p in train if p[0] >= 500], "val": [p for p in val if p[0] >= 500]}

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tamil base model: how it was built</title>
<style>
:root{--bg:#f7f7f4;--surface:#ffffff;--text:#1c1c1a;--muted:#5e5e58;--line:#d9d9d2;--accent:#1f5fbf;--accent-soft:#e6eefb;--bar:#a4a49d;--grid:#e9e9e3}
@media (prefers-color-scheme:dark){:root{--bg:#151514;--surface:#1e1e1d;--text:#ececea;--muted:#a5a59f;--line:#3a3a37;--accent:#74aaff;--accent-soft:#1d2a40;--bar:#6f6f69;--grid:#2c2c2a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Sans","Noto Sans Tamil",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:1.7rem;line-height:1.2;margin:0 0 6px;text-wrap:balance}
.sub{color:var(--muted);margin:0 0 22px;max-width:70ch}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:26px}
.tile{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.tile .k{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.tile .v{font-size:1.55rem;font-weight:650;font-variant-numeric:tabular-nums;line-height:1.25}
.tile .n{font-size:.82rem;color:var(--muted)}
.layout{display:grid;grid-template-columns:300px minmax(0,1fr);gap:26px;align-items:start}
.flow{list-style:none;margin:0;padding:0;position:sticky;top:16px}
.flow li{position:relative;padding-bottom:22px}
.flow li:not(:last-child)::after{content:"";position:absolute;left:26px;bottom:3px;height:16px;border-left:2px solid var(--line)}
.flow li:not(:last-child)::before{content:"";position:absolute;left:21px;bottom:1px;border:6px solid transparent;border-top-color:var(--line);border-bottom:0}
.flow button{display:grid;grid-template-columns:28px 1fr;gap:10px;width:100%;text-align:left;font:inherit;color:inherit;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 12px;cursor:pointer}
.flow button:hover{border-color:var(--accent)}
.flow button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.flow button[aria-selected="true"]{border-color:var(--accent);background:var(--accent-soft);box-shadow:inset 3px 0 0 var(--accent)}
.flow .num{width:28px;height:28px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center;font-size:.85rem;font-weight:600;background:var(--bg)}
.flow button[aria-selected="true"] .num{background:var(--accent);border-color:var(--accent);color:var(--surface)}
.flow .t{font-weight:600;line-height:1.25}
.flow .d{font-size:.83rem;color:var(--muted);line-height:1.3;margin-top:2px}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:22px 24px;min-width:0}
.panel h2{margin:0 0 4px;font-size:1.3rem}
.panel h3{font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:22px 0 8px}
.lead{margin:0 0 6px;max-width:72ch}
.panel p,.panel li{max-width:72ch}
.panel ul{padding-left:1.2em;margin:6px 0}
.panel li{margin:3px 0}
.tablebox{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.93rem}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:.75rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600}
td.r,th.r{text-align:right}
tr.hi td{background:var(--accent-soft);font-weight:600}
code{font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:0 4px;overflow-wrap:anywhere}
.cond{display:inline-block;font-size:.78rem;border:1px solid var(--line);border-radius:999px;padding:1px 9px;margin:0 6px 6px 0;color:var(--muted)}
.files{font-size:.88rem;color:var(--muted)}
.chart{margin:8px 0 18px}
.chart .cap{font-weight:600;font-size:.95rem}
.chart .note{font-size:.8rem;color:var(--muted)}
.chart svg{display:block;width:100%;height:auto;overflow:visible}
.tip{position:fixed;pointer-events:none;background:var(--text);color:var(--bg);font-size:.8rem;padding:4px 8px;border-radius:6px;white-space:nowrap;display:none;z-index:5;font-variant-numeric:tabular-nums}
.bars{display:grid;grid-template-columns:max-content minmax(60px,1fr) max-content;gap:6px 10px;align-items:center;font-size:.92rem;font-variant-numeric:tabular-nums;margin:8px 0 6px}
.bars .track{height:16px}
.bars .fill{height:100%;background:var(--bar);border-radius:0 4px 4px 0}
.bars .ours{background:var(--accent)}
.bars .lab.ours-l{font-weight:600}
.sample{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:.95rem;line-height:1.7}
.sample b{font-weight:600;color:var(--accent)}
details{margin-top:28px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 16px}
summary{cursor:pointer;font-weight:600}
details ol{max-width:80ch}
a{color:var(--accent)}
.nav{display:flex;justify-content:space-between;gap:10px;margin-top:22px;border-top:1px solid var(--line);padding-top:14px}
.nav button{font:inherit;color:var(--accent);background:none;border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer}
.nav button:disabled{visibility:hidden}
.js .step{display:none}.js .step.on{display:block}
html:not(.js) .step+.step{margin-top:34px}
@media (max-width:860px){.layout{grid-template-columns:1fr}.flow{position:static}.panel{padding:18px 16px}}
@media print{.js .step{display:block}.flow,.nav{display:none}.layout{display:block}}
</style>
</head>
<body>
<div class="wrap">
<h1>Tamil base model: how it was built</h1>
<p class="sub">A Tamil-only language model trained from an untrained state on 100 million tokens of FineWeb-2 text. Click a box in the flow chart to see what was done at that step, the numbers, and the files behind them. Status as of 28 December 2026. This page covers the Tamil model only.</p>

<div class="tiles">
 <div class="tile"><div class="k">Parameters</div><div class="v">184.6M</div><div class="n">12 layers, hidden size 512</div></div>
 <div class="tile"><div class="k">Training text</div><div class="v">100M tokens</div><div class="n">41.8M Tamil words, one pass</div></div>
 <div class="tile"><div class="k">Validation loss</div><div class="v">3.1085</div><div class="n">perplexity 22.39</div></div>
 <div class="tile"><div class="k">FineWeb-2 test</div><div class="v">1.171</div><div class="n">bits per character</div></div>
 <div class="tile"><div class="k">FLORES+ devtest</div><div class="v">1.467</div><div class="n">bits per character; Goldfish 1.280 to 1.881</div></div>
</div>

<div class="layout">
<ol class="flow" role="tablist" aria-label="Steps of the build">
 <li><button role="tab" data-s="0"><span class="num">1</span><span><span class="t">Source text</span><br><span class="d">FineWeb-2, Tamil, 5.5M documents</span></span></button></li>
 <li><button role="tab" data-s="1"><span class="num">2</span><span><span class="t">Filtering</span><br><span class="d">Machine translation, script, language ID, FLORES</span></span></button></li>
 <li><button role="tab" data-s="2"><span class="num">3</span><span><span class="t">Tokens and sampling</span><br><span class="d">Gemma 3 tokenizer, exactly 100M tokens</span></span></button></li>
 <li><button role="tab" data-s="3"><span class="num">4</span><span><span class="t">Model</span><br><span class="d">Llama-style decoder, 184.6M parameters</span></span></button></li>
 <li><button role="tab" data-s="4"><span class="num">5</span><span><span class="t">Training</span><br><span class="d">12,207 steps, learning rate 8e-4, curves</span></span></button></li>
 <li><button role="tab" data-s="5"><span class="num">6</span><span><span class="t">Validation and test</span><br><span class="d">Loss 3.1085 and 3.0587</span></span></button></li>
 <li><button role="tab" data-s="6"><span class="num">7</span><span><span class="t">FLORES+ checks</span><br><span class="d">Goldfish comparison, other languages</span></span></button></li>
 <li><button role="tab" data-s="7"><span class="num">8</span><span><span class="t">Release</span><br><span class="d">Hugging Face, GitHub, manifests</span></span></button></li>
</ol>

<div class="panel" id="panel">

<section class="step">
<h2>1. Source text</h2>
<p class="lead">All text comes from the Tamil part of FineWeb-2. No other data source is used.</p>
<span class="cond">Condition 3: FineWeb-2 only</span><span class="cond">Condition 4: train split for training</span><span class="cond">Condition 5: native script</span>
<div class="tablebox"><table>
<tr><th>Item</th><th>Value</th></tr>
<tr><td>Dataset</td><td><code>HuggingFaceFW/fineweb-2</code>, configuration <code>tam_Taml</code></td></tr>
<tr><td>Dataset licence</td><td>ODC-By 1.0</td></tr>
<tr><td>Train split</td><td>5,528,854 documents</td></tr>
<tr><td>Test split</td><td>41,100 documents, kept for evaluation and never trained on</td></tr>
</table></div>
<h3>Notes</h3>
<ul>
<li>The SHA-256 of every downloaded file is recorded, so the exact input can be checked later.</li>
<li>The download and all heavy work ran as Slurm jobs on the Hopper cluster.</li>
</ul>
<p class="files">Files: <code>scripts/download_fineweb2.slurm</code>, <code>Tamil_model_new/stats/fineweb2_sha256.txt</code></p>
</section>

<section class="step">
<h2>2. Filtering</h2>
<p class="lead">Each document passes four filters, in this order. The same code and settings are used for every language; only the script name, the language-ID label and the FLORES code differ.</p>
<span class="cond">Condition 10: script check, language ID, FLORES removal</span><span class="cond">Condition 12: no machine-translated text, English words limited</span>
<div class="tablebox"><table>
<tr><th>Filter</th><th>Rule</th><th class="r">Removed (train)</th></tr>
<tr><td>Machine translation</td><td>Documents from a list of 668 machine-translation sites, or that state they are machine translated</td><td class="r">12,461 documents</td></tr>
<tr><td>Script, 90% rule</td><td>A paragraph is kept when at least 90% of its words are in Tamil script</td><td class="r">720,831 paragraphs</td></tr>
<tr><td>English words</td><td>At most two Latin-letter words in a paragraph (room for a brand name); digits are allowed</td><td class="r">46,155 paragraphs</td></tr>
<tr><td>No words</td><td>Paragraphs with no words at all (symbols, numbers only)</td><td class="r">69,649 paragraphs</td></tr>
<tr><td>Language ID</td><td>fastText <code>lid.176</code>, following <code>run_mixed_language_audit.py</code> and its settings (500-character pieces, confidence at least 0.5)</td><td class="r">34 paragraphs, 270 documents</td></tr>
<tr><td>FLORES</td><td>Any sentence equal to one of the 2,009 FLORES dev and devtest sentences is cut out</td><td class="r">none found</td></tr>
</table></div>
<h3>Result</h3>
<div class="tablebox"><table>
<tr><th>Split</th><th class="r">Documents in</th><th class="r">Documents kept</th><th class="r">Paragraphs kept</th><th class="r">Words kept</th></tr>
<tr><td>Train (11% random draw)</td><td class="r">610,219</td><td class="r">595,197</td><td class="r">6,953,992 of 7,790,954</td><td class="r">161,215,268</td></tr>
<tr><td>Test (whole split)</td><td class="r">41,100</td><td class="r">40,078</td><td class="r">470,363 of 526,806</td><td class="r">10,934,828</td></tr>
</table></div>
<h3>Notes</h3>
<ul>
<li>Only 100M tokens are needed, so a random 11% of the train split was drawn (by a hash of each document's id) and filtered. This already gives about four times the text that training uses.</li>
<li>2,291 more documents were dropped because nothing was left of them after the paragraph filters.</li>
<li>The test split goes through exactly the same filters, so test and training text are the same kind.</li>
<li>Examples of dropped text are kept for inspection.</li>
</ul>
<p class="files">Files: <code>scripts/filter_corpus.py</code>, <code>scripts/mt_domains.txt</code>, <code>scripts/mt_markers.txt</code>, <code>external/mixed_language_audit/</code>, <code>Tamil_model_new/stats/filter_train_stats.json</code>, <code>filter_test_stats.json</code>, <code>filter_train_dropped_samples.jsonl</code></p>
</section>

<section class="step">
<h2>3. Tokens and sampling</h2>
<p class="lead">The filtered text is turned into token ids with the Gemma 3 tokenizer, and exactly 100,000,000 tokens of randomly ordered documents become the training text.</p>
<span class="cond">Condition 6: Gemma 3 tokenizer, no weights</span><span class="cond">Condition 8: 100M tokens</span><span class="cond">Condition 10: random sample, exact count</span>
<div class="tablebox"><table>
<tr><th>Part</th><th class="r">Documents</th><th class="r">Tokens</th><th class="r">Words</th><th>Use</th></tr>
<tr><td>Validation</td><td class="r">1,564</td><td class="r">1,069,039</td><td class="r">446,659</td><td>Held out from the train split; never trained on</td></tr>
<tr class="hi"><td>Training</td><td class="r">153,960</td><td class="r">100,000,000</td><td class="r">41,773,557</td><td>One pass</td></tr>
<tr><td>Test</td><td class="r">40,078</td><td class="r">26,161,134</td><td class="r">10,934,828</td><td>FineWeb-2's own test split; final measurement only</td></tr>
</table></div>
<h3>How</h3>
<ul>
<li>Tokenizer: <code>google/gemma-3-1b-pt</code>, tokenizer files only. No tokenizer was trained and no Gemma weights are used. Vocabulary 262,144.</li>
<li>Each document is stored as a start token, its tokens, and an end token.</li>
<li>Documents are taken in a uniform random order. The first 1,564 form the validation slice; the following ones are the training text, and the last document is cut short so that the count is exactly 100,000,000.</li>
<li>Tamil needs about 2.39 Gemma tokens per word. The training text is 376.9 million characters.</li>
<li>The SHA-256 of the tokenizer file and of each token file is recorded.</li>
</ul>
<p class="files">Files: <code>scripts/prepare_tokens.py</code>, <code>Tamil_model_new/stats/tokens_meta.json</code>, <code>configs/data_manifest.json</code></p>
</section>

<section class="step">
<h2>4. Model</h2>
<p class="lead">A small decoder-only language model, started from random weights. The same architecture is fixed for every language.</p>
<span class="cond">Condition 2: base model only</span><span class="cond">Condition 7: vocabulary 262,144, tied embeddings</span>
<div class="tablebox"><table>
<tr><th>Item</th><th>Value</th></tr>
<tr><td>Type</td><td>Llama-style causal language model (<code>LlamaForCausalLM</code>): RMSNorm, rotary positions, SiLU-gated MLP, no biases</td></tr>
<tr><td>Layers</td><td>12</td></tr>
<tr><td>Hidden size</td><td>512</td></tr>
<tr><td>Attention heads</td><td>8</td></tr>
<tr><td>MLP size</td><td>2,048</td></tr>
<tr><td>Context length</td><td>512 tokens</td></tr>
<tr><td>Vocabulary</td><td>262,144, input and output embeddings tied</td></tr>
<tr><td>Dropout</td><td>0</td></tr>
<tr class="hi"><td>Parameters</td><td>184,562,176 (about 134M in the embedding table, 50M in the layers)</td></tr>
</table></div>
<h3>Note</h3>
<ul><li>Most of the parameters sit in the embedding table, because the Gemma vocabulary is large. The part that does the language modelling is about 50M parameters.</li></ul>
<p class="files">Files: <code>scripts/pretrain.py</code>, <code>configs/train_manifest.json</code>, <code>Tamil_model_new/models/lr8e-4/final/config.json</code></p>
</section>

<section class="step">
<h2>5. Training</h2>
<p class="lead">One pass over the 100M tokens: 12,207 steps of 8,192 tokens. The peak learning rate was chosen from four full Tamil runs by validation loss.</p>
<span class="cond">Condition 8: one pass, no repeated epochs</span><span class="cond">Condition 11: checkpoint every 500 steps</span>
<h3>Learning-rate choice</h3>
<div class="tablebox"><table>
<tr><th>Peak learning rate</th><th class="r">Validation loss</th><th class="r">Perplexity</th><th>Outcome</th></tr>
<tr><td>2e-4</td><td class="r">3.2309</td><td class="r">25.30</td><td></td></tr>
<tr><td>4e-4</td><td class="r">3.1374</td><td class="r">23.04</td><td></td></tr>
<tr class="hi"><td>8e-4</td><td class="r">3.1085</td><td class="r">22.39</td><td>Chosen: this run is the Tamil model</td></tr>
<tr><td>1.6e-3</td><td class="r">3.1725</td><td class="r">23.87</td><td></td></tr>
</table></div>
<p>The loss is worse on both sides of 8e-4, so the best rate lies inside the tested range. Each run started from an untrained model and made one full pass. The validation slice was used for this choice; the test split was not.</p>
<h3>Curves of the chosen run</h3>
<div class="chart"><div class="cap">Training loss</div><div id="c1"></div><div class="note">One point every 50 steps. The first 500 steps (loss falling from 12.6) are not drawn.</div></div>
<div class="chart"><div class="cap">Validation loss</div><div id="c2"></div><div class="note">Measured every 500 steps on the held-out slice. Lowest at the last step: 3.1085.</div></div>
<div class="chart"><div class="cap">Validation perplexity</div><div id="c3"></div><div class="note">exp(validation loss), per Gemma token. Last step: 22.39.</div></div>
<h3>Training values</h3>
<div class="tablebox"><table>
<tr><th>Item</th><th>Value</th></tr>
<tr><td>Step size</td><td>16 windows of 512 tokens = 8,192 tokens</td></tr>
<tr><td>Optimizer</td><td>AdamW, betas 0.9 and 0.95, weight decay 0.1 on the weight matrices</td></tr>
<tr><td>Schedule</td><td>Linear warm-up for 600 steps, then a cosine fall to zero</td></tr>
<tr><td>Other</td><td>Gradient clipping 1.0, bfloat16 mixed precision, seed 1</td></tr>
<tr><td>Hardware and time</td><td>One NVIDIA A100 80GB, about 38 minutes, about 63,000 tokens per second</td></tr>
<tr><td>Saved models</td><td>Every 500 steps and after the last step (25 in all)</td></tr>
</table></div>
<p class="files">Files: <code>scripts/pretrain.py</code>, <code>scripts/pretrain.slurm</code>, <code>Tamil_model_new/stats/lr_test/</code> (<code>log.tsv</code>, <code>eval.tsv</code>, <code>run.json</code> of all four runs)</p>
</section>

<section class="step">
<h2>6. Validation and test</h2>
<p class="lead">The finished model was measured once on the held-out validation slice and once on the whole filtered FineWeb-2 test split.</p>
<span class="cond">Condition 4: test split kept for evaluation</span>
<div class="tablebox"><table>
<tr><th>Measured on</th><th class="r">Tokens</th><th class="r">Loss</th><th class="r">Perplexity</th><th class="r">Bits per character</th></tr>
<tr><td>Validation slice</td><td class="r">1,069,039</td><td class="r">3.1085</td><td class="r">22.39</td><td class="r">1.194</td></tr>
<tr class="hi"><td>FineWeb-2 test split</td><td class="r">26,161,134</td><td class="r">3.0587</td><td class="r">21.30</td><td class="r">1.171</td></tr>
</table></div>
<h3>Notes</h3>
<ul>
<li>Loss and perplexity are per Gemma token, so they cannot be compared with models that use another tokenizer. Bits per character can.</li>
<li>The evaluation script gives the same validation loss as the training run (3.10847), which shows that the script and the saved model agree.</li>
<li>The test split was used only for this final measurement, not for any choice.</li>
<li>Training, validation and test were all done: training on the 100M tokens, validation during training and for the learning-rate choice, test once at the end.</li>
</ul>
<h3>What the model writes</h3>
<p>The opening in bold was given; the rest was generated (temperature 0.8, top-p 0.9). The Tamil is fluent, but the content is made up, as expected from a small base model.</p>
<div class="sample" lang="ta"><b>பங்களாதேஷ் கிரிக்கெட் வீரர் சாகதத் ஹோசைன்</b> இந்த வருட ஐபிஎல் கிரிக்கெட் போட்டிக்கான அணியில் அமைய வேண்டும் என நிபந்தனை விதித்துள்ளது. சமீபத்தில் நடப்பு ஐபிஎல் கிரிக்கெட் போட்டிக்கான அணிக்கான அணியில் சாகதத்தின் அடிப்படையில் சாகதத்தை அமைத்தார் சாகதத் ஹோசைன்.</div>
<p class="files">Files: <code>scripts/eval_test.py</code>, <code>Tamil_model_new/stats/test_eval.json</code>, <code>Tamil_model_new/stats/lr_test/lr8e-4/samples.txt</code></p>
</section>

<section class="step">
<h2>7. FLORES+ checks</h2>
<p class="lead">Three checks on the 1,012 sentences of FLORES+ devtest, in bits per character (lower is better). Bits per character does not depend on the tokenizer, so different models can be compared.</p>
<h3>Is the score in a normal range? Tamil sentences, our model against Goldfish</h3>
<div class="bars" id="b1"></div>
<p>Our model (1.467) sits inside the range of the public Goldfish Tamil models: almost equal to the 100mb model and behind the 1000mb model. Our training text is about 1 GB of Tamil.</p>
<h3>Is the score about Tamil? Our model on other languages</h3>
<div class="bars" id="b2"></div>
<p>Every other language is far worse than Tamil, so the model learned Tamil specifically.</p>
<h3>Notes</h3>
<ul>
<li>FLORES is a different kind of text from web pages, so 1.467 here against 1.171 on the FineWeb-2 test split is expected.</li>
<li>No leak: the FLORES+ Tamil sentences (997 dev, 1,012 devtest) are identical to the FLORES-200 ones that the filter searched for in the training text.</li>
<li>Method: each sentence is scored by itself after the model's start token; total bits are divided by the characters of all sentences. All models were measured with the same script on the same sentences.</li>
<li>The Goldfish tokenizers produced 12 unknown tokens in about 25,700 on these sentences; the Gemma tokenizer produced none.</li>
<li>These measurements ran on a laptop CPU (about two minutes). Nothing was trained.</li>
</ul>
<p class="files">Files: <code>scripts/eval_flores.py</code>, <code>Tamil_model_new/stats/flores/</code>, <code>configs/train_manifest.json</code> (results block)</p>
</section>

<section class="step">
<h2>8. Release</h2>
<p class="lead">The model, its configuration and the full records are public.</p>
<div class="tablebox"><table>
<tr><th>Where</th><th>What</th></tr>
<tr><td>Hugging Face</td><td><a href="https://huggingface.co/pgopalan/Tamil_base_model_100m">pgopalan/Tamil_base_model_100m</a>: weights, <code>config.json</code>, tokenizer files, model card, manifests, curves</td></tr>
<tr><td>GitHub</td><td><a href="https://github.com/ponyta3/Nulliglot/tree/main/Praveen_model">ponyta3/Nulliglot, folder Praveen_model</a>: scripts, statistics, manifests, history</td></tr>
<tr><td>Manifests</td><td><code>configs/train_manifest.json</code> and <code>configs/data_manifest.json</code>, in the same layout as the reference models' manifests, with a results block added</td></tr>
</table></div>
<h3>Licence</h3>
<ul>
<li>Model weights and configuration: CC BY 4.0.</li>
<li>Tokenizer files: Google's, copied unchanged from <code>google/gemma-3-1b-pt</code>, under the Gemma Terms of Use. No Gemma weights are loaded.</li>
<li>Training text: FineWeb-2, ODC-By 1.0.</li>
</ul>
<h3>Checks</h3>
<ul>
<li>The SHA-256 of the weights on Hugging Face equals the local file (<code>4236e000…0798</code>).</li>
<li>The model loads from Hugging Face without a login.</li>
<li>The laptop, GitHub and both Hopper folders are compared by checksum after every step.</li>
</ul>
<h3>Not started</h3>
<ul><li>Malayalam, Hindi and Urdu will be built the same way with the learning rate 8e-4. They have not been trained yet.</li></ul>
</section>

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
document.documentElement.classList.add('js');
const tabs=[...document.querySelectorAll('.flow button')], steps=[...document.querySelectorAll('.step')];
let cur=0;
function show(i,scroll){cur=i;tabs.forEach((b,j)=>b.setAttribute('aria-selected',j===i));steps.forEach((s,j)=>s.classList.toggle('on',j===i));
 document.getElementById('prev').disabled=i===0;document.getElementById('next').disabled=i===steps.length-1;
 if(i===4)drawCharts();
 if(scroll&&window.matchMedia('(max-width:860px)').matches)document.getElementById('panel').scrollIntoView({behavior:'smooth'});
 history.replaceState(null,'','#step'+(i+1));}
tabs.forEach((b,i)=>b.addEventListener('click',()=>show(i,true)));
document.getElementById('prev').onclick=()=>show(cur-1,true);document.getElementById('next').onclick=()=>show(cur+1,true);
document.addEventListener('keydown',e=>{if(e.target.closest('.flow')){if(e.key==='ArrowDown'&&cur<steps.length-1){show(cur+1);tabs[cur].focus();e.preventDefault()}if(e.key==='ArrowUp'&&cur>0){show(cur-1);tabs[cur].focus();e.preventDefault()}}});

const tip=document.getElementById('tip'), NS='http://www.w3.org/2000/svg';
function el(n,a,t){const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(t!=null)e.textContent=t;return e}
function line(id,pts,name,dec){
 const box=document.getElementById(id);box.textContent='';
 const W=720,H=250,m={l:52,r:60,t:10,b:30},xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);
 const x0=0,x1=12207;let lo=Math.min(...ys),hi=Math.max(...ys);const pad=(hi-lo)*.08;lo-=pad;hi+=pad;
 const X=v=>m.l+(v-x0)/(x1-x0)*(W-m.l-m.r),Y=v=>H-m.b-(v-lo)/(hi-lo)*(H-m.t-m.b);
 const s=el('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':name+' by training step'});
 const step=(hi-lo)/4;for(let i=0;i<=4;i++){const v=lo+step*i;s.append(el('line',{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),stroke:'var(--grid)'}),el('text',{x:m.l-8,y:Y(v)+4,'text-anchor':'end','font-size':12,fill:'var(--muted)'},v.toFixed(dec)))}
 for(const v of [0,2000,4000,6000,8000,10000,12000])s.append(el('text',{x:X(v),y:H-8,'text-anchor':'middle','font-size':12,fill:'var(--muted)'},v.toLocaleString('en-US')));
 s.append(el('text',{x:W-m.r,y:H-8,'text-anchor':'start','font-size':12,fill:'var(--muted)',dx:26},'step'));
 s.append(el('path',{d:pts.map((p,i)=>(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join(''),fill:'none',stroke:'var(--accent)','stroke-width':2,'stroke-linejoin':'round'}));
 const last=pts[pts.length-1];s.append(el('circle',{cx:X(last[0]),cy:Y(last[1]),r:4,fill:'var(--accent)',stroke:'var(--surface)','stroke-width':2}),el('text',{x:X(last[0])+8,y:Y(last[1])+4,'font-size':12.5,'font-weight':600,fill:'var(--text)'},last[1].toFixed(dec)));
 const cross=el('line',{y1:m.t,y2:H-m.b,stroke:'var(--muted)','stroke-dasharray':'3 3',visibility:'hidden'}),dot=el('circle',{r:4.5,fill:'var(--accent)',stroke:'var(--surface)','stroke-width':2,visibility:'hidden'});
 const hit=el('rect',{x:m.l,y:m.t,width:W-m.l-m.r,height:H-m.t-m.b,fill:'transparent'});s.append(cross,dot,hit);
 hit.addEventListener('pointermove',e=>{const r=s.getBoundingClientRect(),vx=x0+((e.clientX-r.left)/r.width*W-m.l)/(W-m.l-m.r)*(x1-x0);
  let b=pts[0];for(const p of pts)if(Math.abs(p[0]-vx)<Math.abs(b[0]-vx))b=p;
  cross.setAttribute('x1',X(b[0]));cross.setAttribute('x2',X(b[0]));cross.setAttribute('visibility','visible');dot.setAttribute('cx',X(b[0]));dot.setAttribute('cy',Y(b[1]));dot.setAttribute('visibility','visible');
  tip.textContent=`step ${b[0].toLocaleString('en-US')}: ${name.toLowerCase()} ${b[1].toFixed(dec)}`;tip.style.display='block';
  tip.style.left=Math.min(e.clientX+14,window.innerWidth-tip.offsetWidth-8)+'px';tip.style.top=(e.clientY-34)+'px'});
 hit.addEventListener('pointerleave',()=>{cross.setAttribute('visibility','hidden');dot.setAttribute('visibility','hidden');tip.style.display='none'});
 box.append(s)}
let drawn=false;
function drawCharts(){if(drawn)return;drawn=true;line('c1',D.train,'Training loss',2);line('c2',D.val.map(p=>[p[0],p[1]]),'Validation loss',2);line('c3',D.val.map(p=>[p[0],p[2]]),'Validation perplexity',1)}
function bars(id,rows,max){const b=document.getElementById(id);for(const [lab,v,ours] of rows){const l=document.createElement('div');l.className='lab'+(ours?' ours-l':'');l.textContent=lab;
 const t=document.createElement('div');t.className='track';const f=document.createElement('div');f.className='fill'+(ours?' ours':'');f.style.width=(v/max*100)+'%';t.append(f);
 const n=document.createElement('div');n.textContent=v.toFixed(3);if(ours)n.style.fontWeight=600;b.append(l,t,n)}}
bars('b1',[['Goldfish Tamil 5mb',1.881],['Goldfish Tamil 10mb',1.790],['Our Tamil model',1.467,1],['Goldfish Tamil 100mb',1.435],['Goldfish Tamil 1000mb',1.280]],2);
bars('b2',[['Tamil',1.467,1],['English',3.421],['Hindi',4.950],['Urdu',6.062],['Malayalam',6.179]],6.5);
const h=parseInt((location.hash.match(/step(\d)/)||[])[1]);show(h>=1&&h<=steps.length?h-1:0);
</script>
</body>
</html>
"""
open(out, "w", encoding="utf-8").write(HTML.replace("__DATA__", json.dumps(data, separators=(",", ":"))))
print("written:", out, f"({len(data['train'])} training points, {len(data['val'])} validation points)")

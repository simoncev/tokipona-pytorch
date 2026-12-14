"""Build readable comparison artifacts from saved responses and explicit assistant judgments."""
from collections import Counter
import csv
from html import escape
import json
from pathlib import Path
import statistics

from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.pilot import dump

OUT=Path('runs/base-vs-book-16-001')
DOCS=Path('doc/comparisons')
LABELS={'answerable':'Source questions (validation)', 'missing_evidence':'Missing details (validation)',
        'quotation_format':'Quotation and format (training)', 'no_excerpt':'No excerpt (policy compliance)'}
RANK={'Fail':0,'Partial':1,'Pass':2}


def main():
    frozen=json.loads((OUT/'prompts.json').read_text(encoding='utf8'))
    results=json.loads((OUT/'results.json').read_text(encoding='utf8'))
    review=json.loads((OUT/'review.json').read_text(encoding='utf8'))
    completed=json.loads((OUT/'completed.json').read_text(encoding='utf8'))
    if len(results)!=32 or not completed['cpu_verified']:
        raise ValueError('Comparison generation is incomplete')
    for field,path in [('protocol_sha256',Path('protocols/comparison_16_protocol.json')),
                       ('prompts_sha256',OUT/'prompts.json'),('results_sha256',OUT/'results.json')]:
        if sha(path)!=review[field]: raise ValueError('Review inputs changed')
    models=frozen['protocol']['models']
    answers={(r['id'],r['model']):r for r in results}
    judgments={r['id']:r for r in review['decisions']}
    if len(answers)!=32 or set(judgments)!={c['id'] for c in frozen['cases']}:
        raise ValueError('Each fixed prompt must have two unique responses and one paired review')
    categories={k:{label:Counter() for label in ('base','trained')} for k in LABELS}
    totals={label:Counter() for label in ('base','trained')}
    wins=Counter()
    merged=[]
    for case in frozen['cases']:
        r=dict(case)
        j=judgments[case['id']]
        for label,model in zip(('base','trained'),models):
            r[label]={**j[label],**answers[case['id'],model]}
            grade=j[label]['grade']
            if grade not in RANK: raise ValueError('Unexpected grade')
            totals[label][grade]+=1
            categories[case['category']][label][grade]+=1
        delta=RANK[j['trained']['grade']]-RANK[j['base']['grade']]
        r['winner']='trained' if delta>0 else 'base' if delta<0 else 'tie'
        wins[r['winner']]+=1
        merged.append(r)
    timing={}
    for model in models:
        rows=[r for r in results if r['model']==model]
        rates=[r['response']['eval_count']/(r['response']['eval_duration']/1e9) for r in rows if r['response'].get('eval_duration',0)>0]
        timing[model]=dict(median_elapsed_seconds=statistics.median(r['elapsed_seconds'] for r in rows),
                          median_decode_tokens_per_second=statistics.median(rates),
                          total_output_tokens=sum(r['response'].get('eval_count',0) for r in rows),
                          output_limit_hits=sum(r['response'].get('done_reason')=='length' for r in rows))
    summary=dict(cases=16,responses=32,totals={k:dict(v) for k,v in totals.items()},
                 categories={k:{label:dict(c) for label,c in v.items()} for k,v in categories.items()},
                 paired_wins=dict(wins),timing=timing,reviewer='assistant',blinded=False,
                 final_test_used=False,model_digests=frozen['model_digests'],
                 review_sha256=sha(OUT/'review.json'),results_sha256=sha(OUT/'results.json'))
    dump(OUT/'summary.json',summary)
    fields=['id','category','source_split','question','excerpt','essential','base_answer','base_grade','base_reason',
            'trained_answer','trained_grade','trained_reason','winner','base_tokens','trained_tokens',
            'base_done_reason','trained_done_reason']
    csv_path=OUT/'comparison.csv'
    with csv_path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        for r in merged:
            writer.writerow(dict(id=r['id'],category=r['category'],source_split=r.get('source_split','none'),
                question=r['question'],excerpt=r.get('source',{}).get('excerpt',''),essential=r['essential'],
                base_answer=r['base']['response']['message']['content'],base_grade=r['base']['grade'],base_reason=r['base']['reason'],
                trained_answer=r['trained']['response']['message']['content'],trained_grade=r['trained']['grade'],trained_reason=r['trained']['reason'],
                winner=r['winner'],base_tokens=r['base']['response'].get('eval_count'),trained_tokens=r['trained']['response'].get('eval_count'),
                base_done_reason=r['base']['response'].get('done_reason'),trained_done_reason=r['trained']['response'].get('done_reason')))
    def count(label,grade): return totals[label][grade]
    category_md=[]
    category_html=[]
    for key,title in LABELS.items():
        n=sum(categories[key]['base'].values())
        base='/'.join(str(categories[key]['base'][g]) for g in ('Pass','Partial','Fail'))
        tuned='/'.join(str(categories[key]['trained'][g]) for g in ('Pass','Partial','Fail'))
        category_md.append(f'| {title} | {n} | {base} | {tuned} |')
        category_html.append(f'<tr><td>{escape(title)}</td><td>{n}</td><td>{base}</td><td>{tuned}</td></tr>')
    conclusion=(f'This comparison shows mixed results, rather than a consistent upgrade. The base model wins '
                f'{wins["base"]} cases, the trained model wins {wins["trained"]}, and {wins["tie"]} tie. '
                'The trained model has a useful missing-conference refusal and clearer biography attribution, '
                'but also loses requested reasons, over-quotes, and misses formatting or content constraints. '
                'Both models still invent unsupported software recommendations.')
    method=(
        'Original HuggingFaceTB/SmolLM2-360M-Instruct versus the same model with the full-book LoRA merged. '
        'Both are Q8_0 GGUF imports using the same converter revision, template, deployed evidence-only system instruction, '
        'and generation parameters. Temperature 0, seed 42, 256-token output cap, 4096-token context, four CPU threads, zero GPU layers. '
        'Runtime configuration and model digests were checked before generation. The order alternated which model ran first. '
        'Each supplied passage and question was held fixed; retrieval was not part of this test. '
        'All prompts, essential criteria, and grading rules were frozen before the 32 responses were generated. '
        'Original responses were saved incrementally and were not regenerated after review.')
    limits=(
        'This is a small, correlated development comparison, not a final-test benchmark or statistical proof. '
        'Ten cases reuse validation sources already used during development; four quotation/format cases use training-source text. '
        'These categories also test different tasks, so split and task effects cannot be disentangled. '
        'Two cases omit an excerpt and assess compliance with the deployed evidence-only instruction; their grades do not measure '
        'unrestricted general-advice ability. The same passages support multiple questions. '
        'The assistant reviewed outputs without blinding, with no independent human review. '
        'Pass/Partial/Fail are judgments of these explicit task requirements, not general accuracy scores. '
        'The reserved final test was never opened.')
    training=(
        'Our full training set contained 618 quotation tasks out of 742 examples (about 83%), '
        '111 missing-detail controls, and only 13 reviewed paraphrased-answer tasks. '
        'The data design prioritized source coverage and quotation. The observed over-quoting and weak multi-part answers '
        'are consistent with that mix, but this comparison does not establish the cause. '
        'The earlier validation-loss decrease measured target prediction on that task mixture; it does not establish '
        'a general improvement in question answering. A later experiment could rebalance toward complete source-grounded answers '
        'and varied abstention tasks, then repeat the frozen comparison before final-test evaluation.')
    all_caps=sum(v['output_limit_hits'] for v in timing.values())
    md=['# Base versus trained SmolLM2 — 16-prompt comparison','',
        '28 November 2026. **Completed: 16 prompts, 32 saved model responses, explicit assistant review.**','',
        conclusion,'','## Overall results','',
        '| Grade | Base | Trained |','|---|---:|---:|',
        *[f'| {g} | {count("base",g)} | {count("trained",g)} |' for g in ('Pass','Partial','Fail')],'',
        '**Pass** meets essential content and format without an unsupported material claim. '
        '**Partial** has correct core content but misses a requested point or format. '
        '**Fail** has an incorrect or unsupported answer, false refusal, or missing-evidence handling failure. '
        'Paired wins rank these categories; ties need not have identical wording.','',
        '| Category | Cases | Base: Pass / Partial / Fail | Trained: Pass / Partial / Fail |',
        '|---|---:|---:|---:|',*category_md,'','## What changed','',
        '- P07: base invents “Tech for All”; trained correctly says the excerpt does not provide a conference name.',
        '- P04: both recover the QA transition, but the trained answer attributes the biography in third person.',
        '- P08: base invents 95% accuracy; trained declines the missing information but wraps it in repetitive, misleading quote-framing (Partial).',
        '- P05/P06: base answers both parts; trained omits the requested reason or pressure.',
        '- P11/P14: trained over-quotes or ignores the short-answer constraint.',
        '- P09/P10/P16: unsupported compiler and issue-tracker recommendations persist in both models.','',
        '## Method and limits','',method,'',limits,'',
        f'Output-cap hits: **{all_caps}/32**. All answers ended with a stop reason rather than reaching the output cap.','',
        'Timing is retained in the JSON, including separate load and generation durations. Decode throughput excludes model loading, '
        'but varies with response length and local CPU load; it is not a controlled speed benchmark.','',
        '## Interpretation for our training','',training,'','## Every prompt and both answers','']
    cards=[]
    for r in merged:
        source=r.get('source')
        citation=(f'{source["contributor"]}; {source["split"]} source; PDF pages '
                  +', '.join(str(s['pdf_page']) for s in source['spans'])) if source else 'No excerpt supplied; evidence-policy compliance case.'
        md.extend([f'### {r["id"]} — {LABELS[r["category"]]}','',f'**Prompt:** {r["question"]}','',
                   f'**Source:** {citation}','',f'**Essential criteria:** {r["essential"]}',''])
        if source:
            md.extend(['<details><summary>Supplied excerpt</summary>','',source['excerpt'],'','</details>',''])
        for label,title in [('base','Base'),('trained','Trained')]:
            answer=r[label]['response']['message']['content']
            md.extend([f'**{title} — {r[label]["grade"]}**','',*['> '+line for line in answer.strip().splitlines()],
                       '',r[label]['reason'],''])
        md.extend([f'**Paired result:** {r["winner"]}.',''])
        source_html=(f'<details><summary>Supplied excerpt — {escape(citation)}</summary><p>{escape(source["excerpt"])}</p></details>'
                     if source else f'<p class="note">{escape(citation)}</p>')
        panels=[]
        for label,title in [('base','Base'),('trained','Trained')]:
            item=r[label]
            panels.append(f'<section><h3>{title} <span class="badge {item["grade"].lower()}">{item["grade"]}</span></h3>'
                          f'<pre>{escape(item["response"]["message"]["content"].strip())}</pre><p class="reason">{escape(item["reason"])}</p></section>')
        cards.append(f'<article id="{r["id"]}"><h2>{r["id"]} · {escape(LABELS[r["category"]])}</h2>'
                     f'<p class="question">{escape(r["question"])}</p>{source_html}'
                     f'<p><strong>Criteria:</strong> {escape(r["essential"])}</p>'
                     f'<div class="answers">{"".join(panels)}</div><p><strong>Paired result:</strong> {r["winner"]}</p></article>')
    DOCS.mkdir(parents=True,exist_ok=True)
    (DOCS/'base_vs_book_16.md').write_text('\n'.join(md)+'\n',encoding='utf8')
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Base vs trained SmolLM2 · 16 prompts</title><style>
body{font:16px/1.6 system-ui,sans-serif;color:#182b3a;background:#f3f6f8;margin:0}main{max-width:1180px;margin:auto;padding:28px}
h1{line-height:1.2;font-size:34px}h2{font-size:23px}h3{font-size:18px}header,article,.intro{background:white;padding:24px;border-radius:12px;margin:18px 0;border:1px solid #dce3e8}
table{border-collapse:collapse;width:100%;margin:20px 0}th,td{border-bottom:1px solid #dce3e8;padding:10px;text-align:left}th{background:#e9f1f5}
.answers{display:grid;grid-template-columns:1fr 1fr;gap:20px}.answers section{min-width:0;background:#f8fafc;padding:16px;border-radius:8px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.65 system-ui,sans-serif}.badge{font-size:13px;padding:4px 9px;border-radius:12px;margin-left:8px}
.pass{background:#d8f1e4;color:#145b37}.partial{background:#fff0c2;color:#775500}.fail{background:#fce0df;color:#8b2722}
.question{font-size:19px;font-weight:600}.reason,.note{color:#496171}summary{cursor:pointer;color:#145c82}nav a{margin-right:12px;color:#145c82}details{background:#eef4f7;padding:12px;border-radius:8px}
@media(max-width:760px){.answers{grid-template-columns:1fr}main{padding:12px}}@media print{body{background:white}article{break-inside:avoid}details{display:block}nav{display:none}}
</style><main>'''
    html+=f'<header><p>28 November 2026 · local CPU · Q8_0</p><h1>Base versus trained SmolLM2</h1><p>16 prompts · 32 responses · explicit assistant review</p><p>{escape(conclusion)}</p>'
    html+='<table><tr><th>Grade</th><th>Base</th><th>Trained</th></tr>'+''.join(f'<tr><td>{g}</td><td>{count("base",g)}</td><td>{count("trained",g)}</td></tr>' for g in ('Pass','Partial','Fail'))+'</table>'
    html+='<nav>'+''.join(f'<a href="#{r["id"]}">{r["id"]}</a>' for r in merged)+'</nav></header>'
    html+='<section class="intro"><h2>Method and limits</h2><p>'+escape(method)+'</p><p>'+escape(limits)+'</p>'
    html+='<table><tr><th>Category</th><th>Cases</th><th>Base P / Partial / F</th><th>Trained P / Partial / F</th></tr>'+''.join(category_html)+'</table>'
    html+=f'<p>Output-cap hits: {all_caps}/32. Timing is descriptive, not a speed benchmark.</p><h2>Interpretation for our training</h2><p>{escape(training)}</p></section>'
    html+=''.join(cards)+'</main></html>'
    (DOCS/'base_vs_book_16.html').write_text(html,encoding='utf8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()

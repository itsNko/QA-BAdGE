#!/usr/bin/env python3
"""Generate one deterministic Markdown evaluation; Python 3.10+, stdlib only.

No API calls. Inputs are immutable. Agreement uses matched file profiles,
never the three corpus means as if they were three independently rated items.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import random
import re
import statistics as st
import xml.etree.ElementTree as ET
import zipfile

ATTRS = ['Integrity', 'Essentiality', 'Singularity', 'Uniqueness',
         'Completeness', 'Clarity', 'Focus', 'Ubiquity']
MODELS = {'Sol_6.1_High': 'GPT 6.1 Sol High',
          'DeepSeek_v4.1_Flash_High': 'DeepSeek v4.1 Flash High',
          'QWen_3.8_Next_High': 'QWen 3.8 Next (125B) High'}
SKILLS = ['Jev', 'LLM_only']
MEASURES = ATTRS + ['Overall']
SEED = 20261014
REPLICATES = 2000


def avg(x):
    return st.fmean(x)


def var(x):
    return st.variance(x) if len(x) > 1 else None


def fmt(x, digits=3):
    if x is None or not math.isfinite(x):
        return 'NA'
    return f'{x:,.{digits}f}'


def ranks(x):
    # Avoid artificial ordering of mathematically equal rates due to float sums.
    x = [round(v, 12) for v in x]
    order = sorted(range(len(x)), key=x.__getitem__)
    out = [0.] * len(x)
    i = 0
    while i < len(x):
        j = i + 1
        while j < len(x) and x[order[j]] == x[order[i]]:
            j += 1
        for k in order[i:j]:
            out[k] = (i + j + 1) / 2
        i = j
    return out


def rho(x, y):
    a, b = ranks(x), ranks(y)
    a = [v - avg(a) for v in a]
    b = [v - avg(b) for v in b]
    den = math.sqrt(sum(v*v for v in a) * sum(v*v for v in b))
    return sum(u*v for u, v in zip(a, b)) / den if den else None


def icc(columns):
    """Two-way ANOVA absolute agreement, single measurement: ICC(A,1).

    Numerically ICC(2,1); the named models are fixed and not a random sample
    of all LLMs. For model consensus columns the measurement is a run mean.
    """
    n, k = len(columns[0]), len(columns)
    assert n > 1 and k > 1 and all(len(c) == n for c in columns)
    grand = avg([v for c in columns for v in c])
    rows = [avg(t) for t in zip(*columns)]
    means = [avg(c) for c in columns]
    msr = k * sum((v-grand)**2 for v in rows) / (n-1)
    msc = n * sum((v-grand)**2 for v in means) / (k-1)
    mse = sum((columns[j][i]-rows[i]-means[j]+grand)**2
              for i in range(n) for j in range(k)) / ((n-1)*(k-1))
    den = msr + (k-1)*mse + k*(msc-mse)/n
    return (msr-mse)/den if abs(den) > 1e-12 else None


def fleiss(columns):
    """Unweighted Fleiss kappa for binary or nominal item labels."""
    n, k = len(columns[0]), len(columns)
    levels = sorted(set(v for c in columns for v in c))
    counts = [[row.count(v) for v in levels] for row in zip(*columns)]
    observed = avg([sum(c*(c-1) for c in row)/(k*(k-1)) for row in counts])
    expected = sum((sum(row[j] for row in counts)/(n*k))**2
                   for j in range(len(levels)))
    return (observed-expected)/(1-expected) if expected < 1 else None


def qkappa(x, y):
    a, b = [round(v) for v in x], [round(v) for v in y]
    observed = avg([(u-v)**2 for u, v in zip(a, b)])
    expected = avg([(u-v)**2 for u in a for v in b])
    return 1-observed/expected if expected else None


def percentile(x, p):
    x = sorted(x)
    t = (len(x)-1)*p
    lo, hi = math.floor(t), math.ceil(t)
    return x[lo]+(x[hi]-x[lo])*(t-lo)


def interval(x, y, strata, tag, metric=rho):
    seed = int.from_bytes(hashlib.sha256(f'{SEED}:{tag}'.encode()).digest()[:8], 'big')
    rng = random.Random(seed)
    groups = [[i for i, s in enumerate(strata) if s == label] for label in sorted(set(strata))]
    values = []
    for _ in range(REPLICATES):
        ii = [rng.choice(g) for g in groups for _ in g]
        v = metric([x[i] for i in ii], [y[i] for i in ii])
        if v is not None and math.isfinite(v):
            values.append(v)
    return (f'[{fmt(percentile(values, .025))}, {fmt(percentile(values, .975))}] '
            f'({len(values)}/{REPLICATES})') if values else f'NA (0/{REPLICATES})'


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |',
                      '| ' + ' | '.join('---' for _ in headers) + ' |'] +
                     ['| ' + ' | '.join(str(v).replace('|', '\\|') for v in row) + ' |' for row in rows])


def csv_rows(text, key):
    rows = list(csv.DictReader(io.StringIO(text)))
    indexed = {r[key]: r for r in rows}
    if len(indexed) != len(rows):
        raise ValueError(f'Duplicate CSV key {key}')
    return indexed


def number(text):
    m = re.fullmatch(r'([\d.,]+)([km]?)', text.strip(), re.I)
    if not m:
        raise ValueError(text)
    return float(m[1].replace(',', '')) * {'': 1, 'k': 1000, 'm': 1000000}[m[2].lower()]


def duration(text):
    return sum(float(v)*{'h': 3600, 'm': 60, 's': 1, 'min': 60}[u]
               for v, u in re.findall(r'(\d+(?:\.\d+)?)\s*(min|h|m|s)\b', text))


def usage(path):
    text = path.read_text()
    out = {k: None for k in ['input', 'output', 'cached', 'cache_write', 'wall', 'api', 'cost']}
    def last(pattern):
        found = re.findall(pattern, text, re.M)
        return found[-1] if found else None
    if path.suffix == '.md':
        for k, label in [('input', 'Input'), ('output', 'Output'), ('cached', 'Cached')]:
            v = last(r'^\s*'+label+r' tokens:\s*([\d,]+)\s*$')
            out[k] = number(v) if v is not None else None
        v = last(r'^\s*Duration:\s*([^\n]+)')
        out['wall'] = duration(v) if v else None
        v = last(r'^\s*Est\. cost:\s*\$([\d.]+)')
        out['cost'] = float(v) if v else None
    else:
        v = last(r'^\s*[^\n:]+:\s*([\d.,km]+) input,\s*([\d.,km]+) output,\s*([\d.,km]+) cache read,\s*([\d.,km]+) cache write')
        if v:
            for k, value in zip(['input', 'output', 'cached', 'cache_write'], v):
                out[k] = number(value)
        for k, label in [('wall', 'wall'), ('api', 'API')]:
            v = last(r'Total duration \('+label+r'\):\s*([^\n]+)')
            out[k] = duration(v) if v else None
        v = last(r'Total cost:\s*\$([\d.]+)')
        out['cost'] = float(v) if v else None
    # Only the executed Jev result, never prepare estimates or repeated prose.
    out['jev_chat_cost'] = last(r'Jev: [\d,]+ call\(s\)[^\n]*?\(\$([\d.]+)\)')
    out['jev_chat_cost'] = float(out['jev_chat_cost']) if out['jev_chat_cost'] else None
    return out


def jev_records(data):
    found = {}
    def visit(x):
        if isinstance(x, dict):
            if all(k in x for k in ['id', 'question', 'samples_ok', 'band']):
                if x['id'] in found and found[x['id']]['band'] != x['band']:
                    raise ValueError('Conflicting copies of Jev item '+x['id'])
                found[x['id']] = x
            for v in x.values():
                visit(v)
        elif isinstance(x, list):
            for v in x:
                visit(v)
    visit(data)
    return found


def jev_items(data):
    # Role choices retain a band and mean probability vector, not p_samples.
    return {key: item['band'] for key, item in jev_records(data).items()}


def pair_index(data):
    return {item['id']: (feature['path'], item) for feature in data['features']
            for item in feature['items'] if item['question'] == 'duplicate'}


def xlsx_cells(data):
    """Read original reviewer cells without external spreadsheet dependencies."""
    ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    z = zipfile.ZipFile(io.BytesIO(data))
    strings = [''.join(t.text or '' for t in node.findall('.//s:t', ns))
               for node in ET.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
    out = {}
    for cell in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//s:c', ns):
        value = cell.find('s:v', ns)
        if cell.get('t') == 's':
            out[cell.get('r')] = strings[int(value.text)]
        elif cell.get('t') == 'inlineStr':
            out[cell.get('r')] = ''.join(t.text or '' for t in cell.findall('.//s:t', ns))
        else:
            out[cell.get('r')] = value.text if value is not None else ''
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--human-mode', choices=['rank', 'exploratory'], default='exploratory')
    args = parser.parse_args()
    root = args.root.resolve()
    analysis_name = Path(__file__).resolve().parent.name
    output = args.output or root/analysis_name/'evaluation.md'
    inputs = root/analysis_name/'inputs'
    sources = {}
    def read(path):
        b = path.read_bytes()
        sources[path.relative_to(root).as_posix()] = hashlib.sha256(b).hexdigest()
        return b
    def read_external(path):
        b = path.read_bytes()
        sources['../'+path.relative_to(root.parent).as_posix()] = hashlib.sha256(b).hexdigest()
        return b
    human = {who: csv_rows(read(inputs/f'human_{who}.csv').decode('utf-8-sig'), 'rating_id') for who in ['A', 'B']}
    key = csv_rows(read(inputs/'calibration_key.csv').decode('utf-8-sig'), 'rating_id')
    gold = csv_rows(read(inputs/'gold_selection.csv').decode('utf-8-sig'), 'item_id')
    read(inputs/'human_rubric.md')
    packet = read(inputs/'calibration_packet.md').decode().replace('\r\n', '\n')
    sections = {m[1]: m[2] for m in re.finditer(r'^## (R\d{3})\s+\([^\n]+\)\n(.*?)(?=^## R\d{3}|\Z)', packet, re.M|re.S)}
    archive_path = root.parent/'Deininger_et_Slany_2026-features_sample_50.zip'
    # Also accept the original, pre-packaging directory layout via --root.
    if not archive_path.is_file():
        archive_path = root/'features_sample_50.zip'
    archive_bytes = read_external(archive_path) if archive_path.parent == root.parent else read(archive_path)
    archive = zipfile.ZipFile(io.BytesIO(archive_bytes))
    manifest = csv_rows(archive.read('features_sample_50/sample_manifest.csv').decode(), 'rating_id')
    ids = sorted(manifest)
    assert len(ids) == 9 and sum(int(r['scenario_count']) for r in manifest.values()) == 50
    canonical = {}
    for rid in ids:
        row = manifest[rid]
        b = archive.read('features_sample_50/'+row['feature_file'])
        assert hashlib.sha256(b).hexdigest() == row['sha256'], rid
        raw = json.loads(read(inputs/'raw'/(key[rid]['hash']+'.json')))
        assert all(row[k] == key[rid][k] == raw[k] for k in ['input_id', 'input_type'])
        section = sections[rid]
        gherkin = re.search(r'\*\*Generated Gherkin to rate:\*\*\n\n````gherkin\n(.*?)\n````', section, re.S)[1]
        assert gherkin == raw['output_text'].strip() == b.decode().strip(), rid
        canonical[rid] = b.decode().splitlines()
    runs = {}
    identities = None
    for folder in sorted(root.glob('deininger-*')):
        m = re.fullmatch(r'deininger-(.+)-(Jev|LLM_only)-run_([123])', folder.name)
        if not m:
            continue
        model, skill, run = m[1], m[2], int(m[3])
        assert model in MODELS
        d = json.loads(read(folder/'qabage.json'))
        assert d['run']['scope'] == 'per-file' and d['run']['literals'] == 'exclude'
        ff = {Path(f['path']).stem: f for f in d['features']}
        assert sorted(ff) == ids and len({f['suite'] for f in ff.values()}) == 9
        rates = {a: [] for a in ATTRS}
        binary = {a: [] for a in ATTRS}
        identity = []
        for rid in ids:
            f = ff[rid]
            assert len(f['scenarios']) == int(manifest[rid]['scenario_count'])
            assert len({s['sid'] for s in f['scenarios']}) == len(f['scenarios'])
            for s in f['scenarios']:
                lines = canonical[rid]
                assert lines[s['line']-1].strip().split(':', 1)[1].strip() == s['title']
                for step in s['steps']:
                    assert lines[step['line']-1].strip() == step['kw']+' '+step['text']
                identity.append((rid, s['line'], s['title']))
            assert not f.get('cross_file_items')
            for a in ATTRS:
                assert all(isinstance(s['verdicts'][a]['violated'], bool) for s in f['scenarios'])
                values = [int(not s['verdicts'][a]['violated']) for s in f['scenarios']]
                measure = f['measures'][a]
                assert measure['satisfied'] == sum(values) and measure['assessed'] == len(values)
                rates[a].append(100*sum(values)/len(values))
                binary[a].extend(values)
        if identities is None:
            identities = identity
        assert identity == identities
        rates['Overall'] = [avg(row) for row in zip(*(rates[a] for a in ATTRS))]
        chats = sorted([*folder.glob('*.md'), *folder.glob('*.txt')])
        assert len(chats) == 1, folder
        read(chats[0])
        u = usage(chats[0])
        j = d['run'].get('jev')
        if j:
            assert j['items'] == j['correct']+j['violated']+j['undecided']+j['unanswered_items']
            assert j['items_for_llm'] == d['run']['llm_items']
            if u['jev_chat_cost'] is not None:
                assert abs(j['cost_usd']-u['jev_chat_cost']) <= .00006
        records = jev_records(d) if j else {}
        if j:
            assert len(records) == j['items']
        runs[(model, skill, run)] = dict(rates=rates, binary=binary, usage=u, meta=d['run'], jev=j,
                                       raw={key: item['band'] for key, item in records.items()},
                                       records=records, data=d, folder=folder.name)
    assert set(runs) == set(itertools.product(MODELS, SKILLS, [1, 2, 3])), 'Expected all 18 runs'
    groups = {(m, s): [runs[(m, s, r)] for r in [1, 2, 3]] for m in MODELS for s in SKILLS}
    consensus = {(m, s): {a: [avg(t) for t in zip(*(r['rates'][a] for r in rr))] for a in MEASURES}
                 for (m, s), rr in groups.items()}
    strata = [key[r]['input_type'] for r in ids]
    text = []
    def add(s):
        text.append(s)
    def section(title, description, headers, rows):
        add('## '+title+'\n\n'+description+'\n\n'+table(headers, rows))
    add('# Deininger: repeated-run stability, model agreement and human comparison')
    add('Three named LLMs × two skills × three repetitions = **18 completed runs**, on the same nine feature files and 50 scenarios. All models use High thinking; QWen is QWen 3.8 Next (125B). “Jev” means the final skill output after deterministic rules, Jev and LLM resolution. “LLM_only” retains deterministic rules and uses the LLM for semantic items. Neither skill name means every verdict came from that evaluator alone.')
    add('### How to read the tables\n\nScores are scenario pass rates in percent. The primary corpus mean gives each file equal weight. “Overall” averages the eight attributes per file and is a descriptive composite without a human counterpart. Variances use the sample denominator n−1 and are in squared percentage points (pp²). Agreement compares **matched file profiles**, not isolated corpus means. NA means undefined or absent; a constant score can agree exactly while ICC and rank correlation are undefined.')
    add('ICC(A,1) measures absolute agreement using a two-way ANOVA; it is numerically the ICC(2,1) formula. Here the named models are a fixed comparison set, so inference is restricted to these models and this corpus. For three-run consensus comparisons, each consensus profile is one measurement; this is not ICC(A,3) reliability of averaging raters. Spearman ρ measures ranking association, not absolute agreement. The choice of ICC model, measurement type and agreement definition follows [Koo and Li](https://pmc.ncbi.nlm.nih.gov/articles/PMC4913118/).')
    # Narrative is derived from the same unrounded data as the tables.
    add('### Main observations\n\n'+ '\n'.join(
        f'- {s}: mean within-file variance of the Overall score across repeats ranges from '
        f'{fmt(min(avg([var(t) for t in zip(*(r["rates"]["Overall"] for r in groups[(m,s)]))]) for m in MODELS))} to '
        f'{fmt(max(avg([var(t) for t in zip(*(r["rates"]["Overall"] for r in groups[(m,s)]))]) for m in MODELS))} pp² across models; '
        f'Overall agreement across the three model consensus profiles is ICC(A,1)={fmt(icc([consensus[(m,s)]["Overall"] for m in MODELS]))}.'
        for s in SKILLS))
    human_a = {a: [float(human['A'][rid]['human_'+a.lower()]) for rid in ids] for a in ['Clarity','Singularity']}
    human_b = {a: [float(human['B'][rid]['human_'+a.lower()]) for rid in ids] for a in ['Clarity','Singularity']}
    add('The model choice affects judgments even when corpus averages look similar. The attribute tables below locate those differences. High repeat agreement describes reliability on this input, not correctness. Jev-assisted agreement also reflects a common Jev evaluator and common deterministic rules.')
    overview=[]
    for s in SKILLS:
        for a in ['Clarity','Singularity']:
            profile=[avg(t) for t in zip(*(consensus[(m,s)][a] for m in MODELS))]
            hmean=[avg(t) for t in zip(human_a[a],human_b[a])]
            overview.append([s,a,fmt(rho(human_a[a],human_b[a])),fmt(rho(profile,human_a[a])),fmt(rho(profile,human_b[a])),fmt(rho(profile,hmean))])
    add('Human agreement is less conclusive: the all-model Clarity correlations fall below the human–human correlation; Singularity depends strongly on which expert is the reference. The detailed intervals are wide and some resamples have undefined correlations because of tied human scores. The following summary uses model means within each skill, not individual runs.\n\n'+table(['Skill','Attribute','Human A–B ρ','Skill–A ρ','Skill–B ρ','Skill–human mean ρ'],overview))
    add('Read [repeat stability](#11-stability-of-the-same-model-and-skill), [resource means](#13-mean-resource-use), [model comparison](#2-agreement-between-models-using-their-three-run-means) and [human comparison](#3-comparison-with-the-two-human-experts) for the three evaluation questions. Detailed tables and source hashes remain in this document.')
    section('1. Run means', 'Each row is one complete evaluation. Attribute means and Overall are equally weighted across nine files; pooled Overall gives all 50 scenarios equal weight.',
            ['Model', 'Skill', 'Run', *ATTRS, 'Overall', 'Pooled Overall'],
            [[MODELS[m], s, r, *[fmt(avg(v['rates'][a])) for a in MEASURES],
              fmt(100*avg([x for a in ATTRS for x in v['binary'][a]]))] for (m,s,r),v in runs.items()])
    rows = []
    for (m,s), rr in groups.items():
        for a in MEASURES:
            cols = [r['rates'][a] for r in rr]
            b = [r['binary'][a] for r in rr] if a in ATTRS else None
            rows.append([MODELS[m], s, a, fmt(avg([avg(c) for c in cols])), fmt(var([avg(c) for c in cols])),
                         fmt(avg([var(t) for t in zip(*cols)])), fmt(icc(cols)),
                         fmt(avg([avg([abs(x-y) for x,y in zip(c,d)]) for c,d in itertools.combinations(cols,2)])),
                         fmt(100*avg([int(len(set(t)) == 1) for t in zip(*b)]), 1) if b else '—',
                         fmt(fleiss(b)) if b else '—'])
    section('1.1 Stability of the same model and skill', 'Three repetitions per row. Var(run mean) detects shifts in the corpus average. Mean file variance detects changing judgments that may cancel in that average. ICC and mean pairwise MAE use nine files. Unanimous scenario % and Fleiss κ use 50 scenario verdicts per attribute; these are descriptive because scenarios share files. Overall has no binary verdict.',
            ['Model', 'Skill', 'Attribute', 'Mean %', 'Var(run mean) pp²', 'Mean file variance pp²', 'ICC(A,1)', 'Pairwise MAE pp', 'Unanimous scenarios %', 'Fleiss κ'], rows)
    rows = []
    for (m,s,r), v in runs.items():
        u = v['usage']
        rows.append([MODELS[m], s, r, *[fmt(u[k], 0) for k in ['input','output','cached']],
                     fmt(u['wall']/60 if u['wall'] is not None else None,2),
                     fmt(u['api']/60 if u['api'] is not None else None,2),fmt(u['cost'],6),
                     fmt(v['jev']['cost_usd'],6) if v['jev'] else '0.000000'])
    section('1.2 Tokens, time and observed charges', 'LLM usage comes from the final chat usage summary. Jev charge is the exact JSON value, cross-checked against executed-call chat lines where available. It excludes self-tests. k/m token displays are rounded approximations. Codex times are reported session durations; Claude wall times can include idle/interaction time. API duration is not available in the Codex summaries. Charges are the tools’ historical estimates, not independently verified invoices; Claude flags unknown-model pricing. Input and cached counters are preserved separately as reported, with no assumption that their definitions match across clients.',
            ['Model','Skill','Run','Input tokens','Output tokens','Cached tokens','Wall/session min','API min','LLM USD','Jev USD'], rows)
    rows = []
    resource_variances=[]
    for (m,s), rr in groups.items():
        summary=[]
        for k in ['input','output','cached','wall','api','cost']:
            values = [r['usage'][k] for r in rr if r['usage'][k] is not None]
            summary.append(fmt(avg(values),6 if k=='cost' else 2) + f' ({len(values)}/3)' if values else 'NA (0/3)')
            resource_variances.append([MODELS[m],s,k,fmt(var(values),6 if k=='cost' else 2)])
        jvalues=[r['jev']['cost_usd'] if r['jev'] else 0 for r in rr]
        totals=[r['usage']['cost']+(r['jev']['cost_usd'] if r['jev'] else 0) for r in rr if r['usage']['cost'] is not None]
        rows.append([MODELS[m],s,*summary,fmt(avg(jvalues),6)+' (3/3)',fmt(avg(totals),6)+f' ({len(totals)}/3)' if totals else 'NA'])
    section('1.3 Mean resource use', 'Cells show mean (observed runs/3). Means use observed runs only; no zero is substituted for missing usage. GPT Sol + Jev has two LLM usage summaries. Total cost adds LLM and Jev charges within the same observed run before averaging. Times are seconds. Session cost comparisons across clients are provisional because billing and token definitions differ. Claude reports zero cache writes; Codex’s extracted summaries omit that counter.',
            ['Model','Skill','Input tokens','Output tokens','Cached tokens','Wall/session s','API s','LLM USD','Jev USD','Total USD'],rows)
    add('<details>\n<summary>Resource-use sample variances (tokens², seconds² or USD²)</summary>\n\n'+table(['Model','Skill','Resource','Variance'],resource_variances)+'\n\n</details>')
    rows = []
    for (m,s,r), v in runs.items():
        j = v['jev']
        if j:
            rows.append([MODELS[m],r,j['calls'],j['failed_calls'],j['items'],j['correct'],j['violated'],j['correct']+j['violated'],j['undecided'],j['items_for_llm'],j['input_tokens'],fmt(j['wall_seconds'],2),fmt(j['cost_usd'],6)])
    section('1.4 Jev processing and LLM handoff', 'Counts refer to bounded questions, not feature files or scenarios. Jev-decided = correct + violated. Undecided includes diagnostic role checks and moot provider checks that do not require LLM resolution; section 4.1 reconciles every run. Every run has 135 rule items. LLM_only reports 2,677 LLM items per run. Jev has three samples per call; those internal samples are distinct from the three independent skill runs.',
            ['Model','Run','Calls','Failed calls','Items','Correct','Violated','Decided','Undecided','Sent to LLM','Jev input tokens','Jev seconds','Jev USD'], rows)
    rows = []
    for m in MODELS:
        for metric in ['items','correct','violated','decided','undecided','items_for_llm','calls','failed_calls','input_tokens','wall_seconds','cost_usd']:
            values = [(v['jev']['correct']+v['jev']['violated']) if metric=='decided' else v['jev'][metric] for v in groups[(m,'Jev')]]
            rows.append([MODELS[m],metric,fmt(avg(values),6 if metric=='cost_usd' else 2),fmt(var(values),6 if metric=='cost_usd' else 2)])
    add('<details>\n<summary>1.5 Mean Jev work and variance</summary>\n\nThree observed runs for every row. Across all Jev runs, LLM semantic-item reduction is '+fmt(100*(1-avg([v['meta']['llm_items'] for v in runs.values() if v['jev']])/2677),2)+'%. This measures question volume, not total token or elapsed-time savings.\n\n'+table(['Model','Metric','Mean','Sample variance'],rows)+'\n\n</details>')
    rows = []
    for label, rr in [(MODELS[m],groups[(m,'Jev')]) for m in MODELS]+[('All nine Jev runs',[v for v in runs.values() if v['jev']])]:
        common = sorted(set.intersection(*(set(v['raw']) for v in rr)))
        cols = [[v['raw'][i] for i in common] for v in rr]
        rows.append([label,len(rr),len(common),fmt(100*avg([int(len(set(t))==1) for t in zip(*cols)]),2),fmt(fleiss(cols))])
    section('1.6 Jev decisions before LLM resolution', 'Nominal agreement on all 2,677 original correct/violated/undecided bands, matched by item ID. This includes 184 diagnostic role records, which retain bands and mean probability vectors but not per-sample scalar p_samples. The earlier report incorrectly excluded those roles by requiring p_samples; the export itself was complete for bands. This evaluates Jev question decisions, not a separate Jev-only scenario score. The nine-run row pools repeated Jev execution associated with all three LLM groups, not nine independent Jev models.',
            ['Run group','Runs','Common exported questions','Unanimous band %','Fleiss κ'],rows)
    rows = []
    for s in SKILLS:
        for a in MEASURES:
            cols = [consensus[(m,s)][a] for m in MODELS]
            rows.append([s,a,fmt(avg([avg(c) for c in cols])),fmt(var([avg(c) for c in cols])),fmt(avg([var(t) for t in zip(*cols)])),fmt(icc(cols))])
    section('2. Agreement between models using their three-run means', 'First average each model’s three runs within each file and attribute. Then compare the three model profiles. Var(model mean) is variance of their corpus averages; mean file variance measures model differences within matched files. Averaging repetitions can increase agreement; this table evaluates the mean-output protocol, while section 1 evaluates single-run stability.',
            ['Skill','Attribute','Mean %','Var(model mean) pp²','Mean file variance pp²','ICC(A,1)'],rows)
    rows = []
    for s in SKILLS:
        for m,n in itertools.combinations(MODELS,2):
            for a in MEASURES:
                x,y = consensus[(m,s)][a],consensus[(n,s)][a]
                delta = [u-v for u,v in zip(x,y)]
                rows.append([s,MODELS[m]+' vs '+MODELS[n],a,fmt(rho(x,y)),fmt(icc([x,y])),fmt(avg([abs(d) for d in delta])),fmt(avg(delta)),fmt(var(delta))])
    section('2.1 Which models judge alike?', 'All model pairs, based on matched nine-file consensus profiles. Bias = first model − second model. Var(difference) measures how the model gap changes across files, in addition to its average shift.',
            ['Skill','Model pair','Attribute','Spearman ρ','ICC(A,1)','MAE pp','Bias pp','Var(difference) pp²'],rows)
    rows = []
    for m in [*MODELS,'Across models']:
        for a in MEASURES:
            x,y = (consensus[(m,'Jev')][a],consensus[(m,'LLM_only')][a]) if m in MODELS else (
                [avg(t) for t in zip(*(consensus[(n,'Jev')][a] for n in MODELS))],
                [avg(t) for t in zip(*(consensus[(n,'LLM_only')][a] for n in MODELS))])
            delta=[u-v for u,v in zip(x,y)]
            rows.append([MODELS.get(m,m),a,fmt(avg(x)),fmt(avg(y)),fmt(avg(delta)),fmt(var(delta)),fmt(rho(x,y)),fmt(icc([x,y])),fmt(avg([abs(d) for d in delta]))])
    section('2.2 Difference between skills', 'Jev minus LLM_only after averaging repetitions. Across models gives each model equal weight; no run-number pairing across skills is assumed.',
            ['Model','Attribute','Jev mean %','LLM_only mean %','Bias pp','Var(difference) pp²','Spearman ρ','ICC(A,1)','MAE pp'],rows)
    profiles = {MODELS[m]+' / '+s: consensus[(m,s)] for m in MODELS for s in SKILLS}
    for s in SKILLS:
        profiles['All models / '+s] = {a:[avg(t) for t in zip(*(consensus[(m,s)][a] for m in MODELS))] for a in MEASURES}
    profiles['Both skills / all models'] = {a:[avg(t) for t in zip(*(profiles['All models / '+s][a] for s in SKILLS))] for a in MEASURES}
    add('## 3. Comparison with the two human experts\n\nThe primary conceptual comparisons are QABAGE Clarity ↔ human clarity and QABAGE Singularity ↔ human singularity. Clarity overlaps partially and Singularity is the closest conceptual match; neither has identical scoring rules. Human completeness concerns source coverage, while QABAGE Completeness concerns internal references and starting state, so it has no validated human agreement comparison. Relevance, coverage and hallucination counts also have no QABAGE counterpart. Focus overlaps one aspect of human clarity and is not separately rated; no synthetic mapping is introduced for the other attributes. No Overall QABAGE–human quality agreement is computed.')
    hu = {who:{a:[float(human[who][rid]['human_'+a.lower()]) for rid in ids] for a in ['Clarity','Singularity']} for who in ['A','B']}
    hu['A+B mean'] = {a:[avg(t) for t in zip(hu['A'][a],hu['B'][a])] for a in ['Clarity','Singularity']}
    rows=[]
    for a in ['relevance','clarity','completeness','singularity']:
        x=[float(human['A'][rid]['human_'+a]) for rid in ids]
        y=[float(human['B'][rid]['human_'+a]) for rid in ids]
        rows.append([a,fmt(avg(x)),fmt(avg(y)),fmt(var(x)),fmt(var(y)),fmt(var([u-v for u,v in zip(x,y)])),fmt(rho(x,y)),fmt(icc([x,y])),fmt(avg([abs(u-v) for u,v in zip(x,y)])),fmt(qkappa(x,y))])
    section('3.1 Human–human baseline', 'Nine selected files, native 1–5 scale. Variances are rating-points². Quadratic weighted Cohen κ uses the original integer dimension ratings. Human–human agreement is a reference, not a mathematical ceiling on model–human agreement.',
            ['Dimension','A mean','B mean','A variance','B variance','Var(A−B)','Spearman ρ','ICC(A,1)','MAE','Weighted κ'],rows)
    rows=[]
    for label, profile in profiles.items():
        for a in ['Clarity','Singularity']:
            base=rho(hu['A'][a],hu['B'][a])
            for who in hu:
                x,y=profile[a],hu[who][a]
                val=rho(x,y)
                rows.append([label,a,who,fmt(val),fmt(val-base) if val is not None and base is not None else 'NA',interval(x,y,strata,label+a+who)])
    section('3.2 Model and skill means versus each expert', 'Primary comparison: Spearman rank correlation on nine matched files. Δρ subtracts the human A–B correlation for the same dimension; it is a descriptive difference, not a significance test. All-model skill profiles average nine runs; both-skills profile averages all 18. A+B mean is a consensus reference, not an independent third expert. 95% percentile intervals use a paired bootstrap stratified by input type (2,000 replicates); parentheses give defined/attempted replicates. These small-sample diagnostics do not reproduce the constrained original sampling design.',
            ['Model / skill','Attribute','Human reference','Spearman ρ','Δρ vs A–B','95% bootstrap interval'],rows)
    if args.human_mode == 'exploratory':
        rows=[]
        for label,profile in profiles.items():
            for a in ['Clarity','Singularity']:
                x=[1+4*v/100 for v in profile[a]]
                baseline=icc([hu['A'][a],hu['B'][a]])
                for who in hu:
                    y=hu[who][a]; delta=[u-v for u,v in zip(x,y)]; value=icc([x,y])
                    baseline_variance=var([u-v for u,v in zip(hu['A'][a],hu['B'][a])])
                    rows.append([label,a,who,fmt(avg(x)),fmt(var(x)),fmt(var(y)),fmt(var(delta)),fmt(var(delta)-baseline_variance),fmt(avg(delta)),fmt(avg([abs(d) for d in delta])),fmt(value),fmt(value-baseline) if value is not None and baseline is not None else 'NA',fmt(qkappa(x,y))])
        section('3.3 Exploratory absolute agreement after scale conversion', '**Exploratory only:** transform each file pass rate p to 1 + 4p/100. This aligns numeric endpoints without validating equivalence to anchored human ratings. Variances are now rating-points². ΔVar subtracts the variance of A−B differences; ΔICC subtracts A–B ICC for the same dimension. These are descriptive gaps without significance claims. Weighted κ rounds both transformed scores and human consensus to 1–5 integers using Python ties-to-even; rounding loses information. Do not interpret these values as validation of a human proxy.',
                ['Model / skill','Attribute','Human','Converted mean','Model variance','Human variance','Var(difference)','ΔVar vs A–B','Bias','MAE','ICC(A,1)','ΔICC vs A–B','Weighted κ'],rows)
    excluded=[rid for rid in ids if key[rid]['input_id'] in gold]
    keep=[i for i,rid in enumerate(ids) if rid not in excluded]
    rows=[]
    for label,profile in profiles.items():
        for a in ['Clarity','Singularity']:
            for who in hu:
                x,y=[profile[a][i] for i in keep],[hu[who][a][i] for i in keep]
                val=rho(x,y); full=rho(profile[a],hu[who][a])
                rows.append([label,a,who,len(keep),fmt(val),fmt(val-full) if val is not None and full is not None else 'NA'])
    section('3.4 Sensitivity to previous gold-authoring exposure', 'Exclude '+', '.join(excluded)+' because its source appears in the saved gold selection, indicating previous reference-authoring exposure by the annotators. Report the change in rank correlation on the remaining files; this is a sensitivity analysis, not a second independent dataset.',
            ['Model / skill','Attribute','Human','Files','Spearman ρ','Change from full sample'],rows)
    section('4. Matched corpus and provenance', 'The ZIP sampling manifest is present and its nine file SHA-256 values match the archived sampled features. Those features match the paper packet and saved raw outputs. All 18 exports match scenario titles and steps at recorded source lines, and their final verdict counts reproduce exported aggregates. Exports lack original input hashes, so this establishes exported-content identity rather than attesting every analyzed input byte. The archived sampling script specifies a constrained, seeded design; a default seed does not prove the seed used for the historical invocation.',
            ['Rating ID','Input type','Source item','Scenarios','Previously in gold'],
            [[rid,key[rid]['input_type'],key[rid]['input_id'],manifest[rid]['scenario_count'],'yes' if rid in excluded else 'no'] for rid in ids])
    add('## 4.1 Audit of provenance, retained records and handoff\n\nThe original exports and chats predate this comparison. The 184-record omission was an error in this analysis extractor: it required p_samples even though role questions use mean probability vectors. That error has been corrected; all 2,677 bands per Jev run are now included. It did not alter the scenario-rate tables. The directory was subsequently renamed to analysis; the generator now follows its containing directory instead of hardcoding initial_analysis.')
    rows=[]
    for (m,s,r),v in runs.items():
        if not v['jev']:
            continue
        records=list(v['records'].values())
        diagnostic=[i for i in records if i['band']=='undecided' and i['question']=='role']
        moot=[i for i in records if i['band']=='undecided' and i.get('moot')]
        routed=[i for i in records if i.get('needs_llm')]
        assert len(diagnostic)+len(moot)+len(routed)==v['jev']['undecided']
        assert len(routed)==v['jev']['items_for_llm']
        for i in moot:
            parent=v['records'][f"{i['fid']}:{i['sid']}:{i['step']}:unstated_starting_state"]
            assert i['question']=='establishes' and parent['band']=='correct'
        rows.append([MODELS[m],r,len(records),sum(i['question']=='role' for i in records),len(diagnostic),len(moot),len(routed),v['jev']['undecided']])
    add('The undecided items not routed to the LLM are accounted for exactly. Diagnostic roles are retained with a low-confidence flag and do not decide the main rule-based Integrity verdict. Moot establishes questions ask whether another scenario supplies a starting state; when the parent confidently says no unstated state is needed, that provider check cannot affect Completeness and is pruned. They are neither lost nor silently resolved by the LLM. The exact skipped count ranges from 7 to 10.\n\n'+table(['Model','Run','Retained Jev records','All role records','Undecided diagnostic roles','Undecided moot providers','Sent to LLM','Total undecided'],rows))
    add('The routing policy is explicit in [decide.py](../../../qabage-gherkin-jev/scripts/decide.py) (finalize and prune_dependent), and [aggregate.py](../../../qabage-gherkin-jev/scripts/aggregate.py) excludes moot providers from state-establishment findings. This is expected behavior, but a blanket statement that the LLM resolves every undecided question would be inaccurate.')
    rows=[]
    for (m,s,r),v in runs.items():
        for item in v['records'].values():
            if item['samples_failed']:
                rows.append([MODELS[m],r,item['id'],item['call_id'],item['samples_ok'],item['samples_failed'],item.get('p_samples',item.get('probabilities')),item['band'],item['decided_by']])
    add('### Failed Jev call\n\nGPT Sol + Jev run 3 has one failed **call sample**, containing five questions for R043.feature (F07). Each question retains two successful samples, so all 2,677 questions have an answer and unanswered_items remains zero. The duplicate and title questions were confidently correct; three provider questions were confidently violated (does_not_establish), so none of these five required LLM fallback. This follows finalize: use the successful samples; only zero-success questions are marked unanswered. The failure exception and sample ordinal were not retained in the final export and cannot be recovered from the chat summary.\n\n'+table(['Model','Run','Question ID','Call ID','Successful samples','Failed samples','Retained probabilities','Band','Final evaluator'],rows))
    add('The [run-3 chat](../deininger-Sol_6.1_High-Jev-run_3/codex-session-01a139a7-0fd6-7fd2-9b8c-6309dedd6d13.md) reports the failure and explicitly says every item received a successful answer. A failed call is not the same unit as a failed question or an unanswered item.')
    rows=[]
    for (m,s,r),v in runs.items():
        if s!='LLM_only':
            continue
        d=v['data']
        wrong=[sc for f in d['features'] for sc in f['scenarios'] if 'jev' in sc['verdicts']['Ubiquity']['decided_by']]
        actual=sorted({i['decided_by'] for suite in d['suites'] for i in suite['pairs']})
        assert actual==['llm']
        llm={i['id']:i for f in d['features'] for i in f['items'] if i['decided_by']=='llm'}
        llm.update({i['id']:i for suite in d['suites'] for i in suite['pairs'] if i['decided_by']=='llm'})
        rows.append([MODELS[m],r,len(wrong),', '.join(actual),len(llm),sum(not i.get('reason') for i in llm.values())])
    add('### Ubiquity evaluator labels and the scope of traceability\n\nEvery LLM-only Deininger run contains passing Ubiquity verdicts incorrectly attributed to Jev. The supplied LLM aggregator hardcoded ["jev"] for the no-violation branch; the hybrid aggregator contained the same fallback. This pre-existing metadata bug does not change pass/fail scores. The local generators have been corrected to derive that branch’s evaluator list from the recorded suite term-pair decisions, or rule if there are no pairs. Historical JSON/Excel exports remain unchanged as evidence; the corrected attribution for the affected LLM-only verdicts is llm, supported by their retained suite pairs. Fresh exports made with the corrected code will carry that provenance.\n\n'+table(['Model','Run','Incorrect Jev scenario labels','Actual term-pair evaluator','LLM item records','LLM records without reasons'],rows))
    add('There is also a real limit to the broader “every decision traces to a rule, a probability or a reason” claim. LLM-only is configured with reasons=defects; passing labels, diagnostic roles and establishes checks need not have reasons. All have retained labels/evaluators, but a label alone is not a probability or an explanation. The honest claim is: exported decisions retain rule evidence, Jev band/probability evidence, or LLM labels with reasons where required by the policy. A stronger all-decision explanation guarantee requires a prospective logging change; absent reasons cannot be reconstructed as historical evidence.')
    # Audit duplicate differences; LLM disagreement is not a reference label.
    corpus_groups={'Deininger':{'LLM':[runs[('DeepSeek_v4.1_Flash_High','LLM_only',r)]['data'] for r in [1,2,3]],
                               'Jev':[runs[('DeepSeek_v4.1_Flash_High','Jev',r)]['data'] for r in [1,2,3]]}}
    peer=root.parent/'Wautelet_et_al._2023'
    if peer.is_dir():
        cg={'LLM':[],'Jev':[]}
        for folder in sorted(peer.iterdir()):
            if not folder.is_dir() or 'deepseek' not in folder.name.lower():
                continue
            paths=sorted(folder.glob('qabage*.json'))
            if len(paths)==1:
                cg['Jev' if 'jev' in folder.name.lower() else 'LLM'].append(json.loads(read_external(paths[0])))
        if all(len(v)==3 for v in cg.values()):
            corpus_groups['QABAGE-v2']=cg
    labels={}
    map_path=peer/'analysis'/'metrics.json'
    label_path=peer/'analysis'/'inputs'/'Data.xlsx'
    if map_path.is_file() and label_path.is_file() and 'QABAGE-v2' in corpus_groups:
        mapping=json.loads(read_external(map_path))['reviewers']['mapping']
        cells=xlsx_cells(read_external(label_path))
        labels={(v['file'],v['sid']):(int(n),cells.get('H'+n,''),v['similarity']) for n,v in mapping.items()}
    rows=[]
    for corpus,cg in corpus_groups.items():
        indexed={s:[pair_index(d) for d in dd] for s,dd in cg.items()}
        common=sorted(set.intersection(*(set(d) for dd in indexed.values() for d in dd)))
        for iid in common:
            positives={s:sum(bool(d[iid][1]['flagged']) for d in dd) for s,dd in indexed.items()}
            if positives['LLM']>=2 and positives['Jev']<2:
                path,item=indexed['Jev'][0][iid]
                human_label='No Uniqueness labels'
                if corpus=='QABAGE-v2' and labels:
                    la,lb=labels[(path,item['sid'])],labels[(path,item['sid_b'])]
                    human_label=f"Data.xlsx H{la[0]}={la[1]}, H{lb[0]}={lb[1]} (mapped title/body similarity {la[2]}, {lb[2]})"
                rows.append([corpus,path,iid,f"{positives['LLM']}/3",f"{positives['Jev']}/3",item.get('p'),item['band'],human_label])
    add('### Uniqueness: confirmed disagreements and what remains unvalidated\n\nThese pairs are flagged by DeepSeek LLM-only in at least two runs but not by the DeepSeek hybrid majority. The shown Jev probability and band are from hybrid run 1; all three hybrid decisions are counted. The pair questions exist in both skills: these cases are evaluator disagreements, not missing pair candidates. Confident correct bands bypass LLM review, which explains why changing the answering LLM cannot repair these particular hybrid outcomes.\n\n'+table(['Corpus','Feature','Pair','LLM-only duplicate votes','Hybrid duplicate votes','Run-1 P(duplicate)','Run-1 band','Reviewer evidence'],rows))
    add('The other QABAGE corpus supplies reviewer Uniqueness labels for the two displayed additional pairs; the saved row mapping uses title/body similarity, not a direct pair annotation. Deininger has no reviewer Uniqueness labels, so duplicate recall against its experts cannot be calculated. The current disagreements are candidate errors, not a held-out improvement result. No duplicate thresholds or prompts were tuned to these examples. A prospective improvement should be frozen using a development set, then compared on separate, independently annotated held-out pairs, reporting duplicate precision and recall as well as LLM workload. These already-inspected examples cannot serve as an untouched holdout.')
    add('### Human rubric alignment\n\nThe often-quoted Singularity κ≈0.069 is **human A versus human B** on the nine Deininger whole-output ratings, not QABAGE-versus-human agreement. Low agreement and ceiling-heavy scores make this a weak reference, but that statistic alone does not establish the cause or prove all validation impossible. The paper rubric asks one behavior per scenario; the QABAGE implementation separately evaluates multi-purpose events, chained When/Then blocks and separable Then results. Essentiality also has its own action-count rules. Align and pilot those constructs before collecting new QABAGE labels; keep the original paper labels unchanged and restrict the present comparison to the correspondences already disclosed. New labels should identify scenario/step/pair units, support a verdict with cited text, and distinguish distinct outcomes, data-only duplicates and meaningful precondition differences. Independently blinded agreement should be assessed before adjudication. Completeness source coverage must remain separate from QABAGE internal completeness.')
    add('### Limits on interpretation\n\nThree repeats describe observed stability; they cannot establish strict determinism or guarantee future behavior. File averaging can hide scenario-level disagreement, which is why section 1 also reports verdict agreement. Shared deterministic rules and, in the Jev skill, a shared Jev model can increase agreement independently of LLM similarity. Historical Ubiquity provenance errors are audited above and are not evidence of billed Jev calls. All score calculations use final verdicts rather than provenance labels. Jev-band diagnostics now include every exported question. Human validation remains limited to two partially corresponding constructs, nine outputs and high human scores with ties. No significance tests, universal model ranking or cross-attribute reliability claim is made.')
    add('### Reproduce this single report\n\n```sh\npython3 evaluation/'+root.name+'/'+analysis_name+'/evaluate_all_runs.py\n```\n\nPython 3.10+ and the standard library suffice. Paths resolve relative to the script, so an absolute script path works from any directory. `--root` accepts another Deininger directory; `--output` changes the Markdown destination; `--human-mode rank` omits the exploratory converted-scale table. The script reads JSON verdicts and CSV reviewer ratings, scans `.md` and `.txt` chats, validates joins and counts, computes all tables, and writes only one Markdown file. The optional other-corpus audit reads sibling QABAGE-v2 DeepSeek exports and reviewer mapping/Data.xlsx when present. It does not modify inputs or regenerate legacy artifacts. All arithmetic uses unrounded counts; tables round only at presentation. Bootstrap seed is '+str(SEED)+'. No clock timestamp or machine-specific path is embedded, so identical available inputs, options and Python behavior yield identical output bytes.')
    sources[analysis_name+'/evaluate_all_runs.py'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    add('<details>\n<summary>Input and generator SHA-256</summary>\n\n'+table(['Relative path','SHA-256'],sorted(sources.items()))+'\n\n</details>')
    output.write_text('\n\n'.join(text)+'\n',encoding='utf-8')
    print(f'Generated {output}: {len(runs)} runs, {len(ids)} matched files, 50 scenarios.')


if __name__ == '__main__':
    main()

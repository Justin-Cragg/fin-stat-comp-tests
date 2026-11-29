"""Static HTML pages for watching and replaying runs. No server needed: open the files in a
browser (or run `finharness serve`).

  runs/index.html                      every run, scores per engagement, compare two runs
  runs/<run>/index.html                one run: its engagements and scorecards
  runs/<run>/<engagement>/trace.html   the trace: timeline by stage, replay, files, scorecard
"""
from __future__ import annotations

import json
from pathlib import Path

from ..tracing import TEXT_SUFFIXES, read_events

EMBED_FILE_LIMIT = 250_000
EMBED_TOTAL_LIMIT = 6_000_000


def _js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, default=str).replace("</", "<\\/")


def _load(p: Path, default=None):
    try:
        return json.loads(p.read_text())
    except Exception:  # noqa: BLE001
        return default


CSS = r"""
:root{--bg:#f7f7f5;--panel:#fff;--ink:#1d1d1b;--muted:#6b6b66;--line:#e3e2dd;--accent:#2f5d8a;--accent-soft:#e6eef6;
--ok:#2e7d4f;--ok-soft:#e5f3ea;--warn:#9a6a00;--warn-soft:#fbf1d9;--bad:#b23b3b;--bad-soft:#f8e4e4;--think:#6a4c93;--think-soft:#efe9f6;
--code:#f1f0ec;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#151614;--panel:#1d1f1c;--ink:#e8e7e2;--muted:#9a9a93;--line:#30322e;
--accent:#7fb0e0;--accent-soft:#1f2d3b;--ok:#6cc08f;--ok-soft:#1b2e22;--warn:#e0b450;--warn-soft:#33291a;--bad:#e07a7a;--bad-soft:#3a2020;
--think:#b49ae0;--think-soft:#2a2235;--code:#262824}}
:root[data-theme="dark"]{--bg:#151614;--panel:#1d1f1c;--ink:#e8e7e2;--muted:#9a9a93;--line:#30322e;--accent:#7fb0e0;--accent-soft:#1f2d3b;
--ok:#6cc08f;--ok-soft:#1b2e22;--warn:#e0b450;--warn-soft:#33291a;--bad:#e07a7a;--bad-soft:#3a2020;--think:#b49ae0;--think-soft:#2a2235;--code:#262824}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif}
a{color:var(--accent)}header{padding:14px 16px;border-bottom:1px solid var(--line);background:var(--panel);position:sticky;top:0;z-index:5}
h1{font-size:18px;margin:0 0 4px}h2{font-size:16px;margin:18px 0 8px}h3{font-size:14px;margin:14px 0 6px}
.muted{color:var(--muted)}.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.chip{border:1px solid var(--line);border-radius:999px;padding:2px 9px;font-size:12px;background:var(--panel)}
.chip.ok{background:var(--ok-soft);color:var(--ok);border-color:transparent}.chip.warn{background:var(--warn-soft);color:var(--warn);border-color:transparent}
.chip.bad{background:var(--bad-soft);color:var(--bad);border-color:transparent}
nav.tabs{display:flex;gap:4px;margin-top:10px;flex-wrap:wrap}nav.tabs button{border:1px solid var(--line);background:var(--bg);color:var(--ink);
padding:5px 12px;border-radius:6px;cursor:pointer}nav.tabs button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
main{padding:12px 16px;max-width:1400px;margin:0 auto}.layout{display:grid;grid-template-columns:280px 1fr;gap:14px}
@media (max-width:820px){.layout{grid-template-columns:1fr}aside{position:static!important;max-height:none!important}}
aside{position:sticky;top:120px;align-self:start;max-height:calc(100vh - 130px);overflow:auto}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin-bottom:10px}
.stage{cursor:pointer;padding:7px 8px;border-radius:6px;border:1px solid transparent}.stage:hover{background:var(--accent-soft)}
.stage.on{border-color:var(--accent);background:var(--accent-soft)}.stage small{display:block;color:var(--muted)}
.filters label{display:inline-flex;gap:4px;align-items:center;margin:2px 8px 2px 0;font-size:13px}
input[type=search]{width:100%;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
.ev{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:6px;margin:6px 0;padding:7px 10px;overflow:hidden}
.ev .h{display:flex;gap:8px;align-items:baseline;font-size:12px;color:var(--muted);cursor:pointer;flex-wrap:wrap}
.ev .h b{color:var(--ink);font-size:13px}.ev .body{margin-top:6px;white-space:pre-wrap;word-break:break-word}
.ev.thinking{border-left-color:var(--think);background:var(--think-soft)}.ev.assistant_text{border-left-color:var(--accent)}
.ev.user_prompt{border-left-color:var(--ink)}.ev.tool_use{border-left-color:var(--warn)}.ev.err{border-left-color:var(--bad);background:var(--bad-soft)}
.ev.permission.deny{border-left-color:var(--bad)}.ev.file_change{border-left-color:var(--ok)}.ev.reviewer_action{border-left-color:var(--ok)}
.ev.stage_start,.ev.stage_end{border-left-color:var(--accent);background:var(--accent-soft)}.ev.sub{margin-left:22px}
pre,code{font-family:var(--mono);font-size:12px}pre{background:var(--code);padding:8px;border-radius:6px;overflow:auto;max-height:480px;white-space:pre-wrap;word-break:break-word;margin:6px 0 0}
.res{margin-top:6px;border-top:1px dashed var(--line);padding-top:6px}.collapsed .body,.collapsed .res{display:none}
.replay{display:flex;gap:6px;align-items:center;flex-wrap:wrap}.replay button{border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:6px;padding:4px 10px;cursor:pointer}
.ev.now{outline:2px solid var(--accent)}table{border-collapse:collapse;width:100%;margin:6px 0;font-size:13px}
th,td{border-bottom:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}th{color:var(--muted);font-weight:600}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}.tablewrap{overflow-x:auto}
.files li{cursor:pointer;margin:2px 0}.hidden{display:none!important}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 10px}.kpi .v{font-size:22px;font-weight:650}
.theme{float:right;border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:6px;padding:3px 8px;cursor:pointer}
"""

THEME_JS = r"""
function toggleTheme(){const r=document.documentElement;const cur=r.dataset.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
r.dataset.theme=cur==='dark'?'light':'dark';try{localStorage.setItem('fh-theme',r.dataset.theme)}catch(e){}}
try{const t=localStorage.getItem('fh-theme');if(t)document.documentElement.dataset.theme=t}catch(e){}
function esc(s){return String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function md(src){ // small markdown renderer: headings, tables, lists, bold, code
 const out=[];const L=String(src||'').split('\n');let i=0;
 const inl=s=>esc(s).replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*([^*]+)\*\*/g,'<b>$1</b>');
 while(i<L.length){const l=L[i];
  if(/^#{1,4} /.test(l)){const n=l.match(/^#+/)[0].length;out.push(`<h${n+1}>${inl(l.slice(n+1))}</h${n+1}>`);i++;continue}
  if(/^\|/.test(l)){const rows=[];while(i<L.length&&/^\|/.test(L[i])){rows.push(L[i]);i++}
   const cells=r=>r.replace(/^\||\|$/g,'').split('|').map(c=>c.trim());const head=cells(rows[0]);const body=rows.slice(2).map(cells);
   const al=cells(rows[1]||'').map(c=>/:$/.test(c)?' class="num"':'');
   out.push('<div class="tablewrap"><table><tr>'+head.map((h,k)=>`<th${al[k]||''}>${inl(h)}</th>`).join('')+'</tr>'+body.map(r=>'<tr>'+r.map((c,k)=>`<td${al[k]||''}>${inl(c)}</td>`).join('')+'</tr>').join('')+'</table></div>');continue}
  if(/^\s*[-*] /.test(l)){const it=[];while(i<L.length&&/^\s*[-*] /.test(L[i])){it.push('<li>'+inl(L[i].replace(/^\s*[-*] /,''))+'</li>');i++}out.push('<ul>'+it.join('')+'</ul>');continue}
  if(l.trim()===''){i++;continue}out.push('<p>'+inl(l)+'</p>');i++}
 return out.join('')}
function chipFor(v){if(v==null)return 'chip';return 'chip '+(v>=80?'ok':v>=65?'warn':'bad')}
"""

TRACE_HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trace __TITLE__</title><style>__CSS__</style></head><body>
<header><button class="theme" onclick="toggleTheme()">Theme</button><h1 id="title"></h1><div class="muted" id="sub"></div><div class="chips" id="chips"></div>
<nav class="tabs"><button data-t="timeline" class="on">Timeline</button><button data-t="score">Scorecard</button><button data-t="files">Files written</button><button data-t="setup">Prompts and setup</button></nav></header>
<main>
<section id="timeline"><div class="layout"><aside>
<div class="panel"><b>Stages</b><div id="stages"></div></div>
<div class="panel filters"><b>Show</b><br>
<label><input type="checkbox" data-f="thinking" checked>Reasoning</label><label><input type="checkbox" data-f="assistant_text" checked>Messages</label>
<label><input type="checkbox" data-f="tool_use" checked>Tool calls</label><label><input type="checkbox" data-f="permission" checked>Permissions</label>
<label><input type="checkbox" data-f="file_change" checked>Files</label><label><input type="checkbox" data-f="reviewer_action" checked>Reviewer</label>
<label><input type="checkbox" data-f="user_prompt" checked>Prompts</label><label><input type="checkbox" data-f="other">Notes</label>
<label><input type="checkbox" id="onlyDeny">Only denials/errors</label>
<div style="margin-top:6px"><input type="search" id="q" placeholder="Search the trace"></div>
<div style="margin-top:6px"><button onclick="setAll(true)">Expand all</button> <button onclick="setAll(false)">Collapse all</button></div></div>
<div class="panel"><b>Replay</b><div class="replay"><button id="play">▶ Play</button><button id="step">Step</button><button id="reset">Reset</button>
<select id="speed"><option value="900">Slow</option><option value="350" selected>Normal</option><option value="80">Fast</option></select></div>
<small class="muted" id="rpos"></small></div>
</aside><div id="events"></div></div></section>
<section id="score" class="hidden"><div id="scorebody" class="panel"></div></section>
<section id="files" class="hidden"><div class="layout"><aside><div class="panel"><b>Files the agent wrote or changed</b><ul class="files" id="flist"></ul></div></aside>
<div class="panel"><div id="fpath" class="muted">Pick a file</div><pre id="fbody" class="hidden"></pre><div id="flink"></div></div></div></section>
<section id="setup" class="hidden"><div class="panel"><h2>System prompt added for this engagement</h2><pre id="sysp"></pre><h2>Stage plan</h2><div id="plan"></div></div></section>
</main>
<script>
const META=__META__;const EVENTS=__EVENTS__;const CARD=__CARD__;const FILES=__FILES__;
__THEME__
const S=CARD&&CARD.summary||{};
document.getElementById('title').textContent=`${META.engagement} · ${META.engagement_name||''}`;
document.getElementById('sub').textContent=`Run ${META.run_id} · ${META.model} · plugin ${META.plugin?.name} ${META.plugin?.version} (${META.plugin?.content_sha256}) · ${META.status||''}`;
const chips=[[`Overall ${S.overall??'-'}`,chipFor(S.overall)],[`Deterministic ${S.deterministic??'-'}`,chipFor(S.deterministic)],[`Judge ${S.judge??'pending'}`,chipFor(S.judge)]];
const pr=CARD?.deterministic?.process||{};chips.push([`$${(pr.cost_usd||0).toFixed(2)}`,'chip']);chips.push([`${Object.values(pr.tool_calls||{}).reduce((a,b)=>a+b,0)} tool calls`,'chip']);
if(pr.contaminated)chips.push(['CONTAMINATED','chip bad']);const dn=pr.permission_denials||{};for(const k in dn)chips.push([`${dn[k]} ${k} denials`,'chip warn']);
document.getElementById('chips').innerHTML=chips.map(([t,c])=>`<span class="${c}">${esc(t)}</span>`).join('');
document.querySelectorAll('nav.tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('nav.tabs button').forEach(x=>x.classList.toggle('on',x===b));
 ['timeline','score','files','setup'].forEach(id=>document.getElementById(id).classList.toggle('hidden',id!==b.dataset.t))});
// stages
const stages=[];const stStats={};for(const e of EVENTS){const s=e.stage||'(run)';if(!stStats[s]){stStats[s]={tools:0,cost:0,files:0,released:0,deny:0};stages.push(s)}
 const x=stStats[s];if(e.type==='tool_use')x.tools++;if(e.type==='stage_end')x.cost=e.cost_usd||0;if(e.type==='file_change')x.files++;if(e.type==='stage_start')x.released=(e.files||[]).length;if(e.type==='permission'&&e.decision==='deny')x.deny++}
let curStage=null;const titles={};(META.stages||[]).forEach(s=>titles[s.id]=`${s.index}. ${s.title}`);
function drawStages(){document.getElementById('stages').innerHTML=['(all)',...stages].map(s=>{const x=stStats[s];const lbl=s==='(all)'?'All stages':(titles[s]||s);
 const sm=x?`${x.released} in · ${x.tools} tools · ${x.files} files out · $${x.cost.toFixed(2)}${x.deny?` · ${x.deny} denied`:''}`:'';
 return `<div class="stage ${((curStage||'(all)')===s)?'on':''}" data-s="${esc(s)}">${esc(lbl)}<small>${sm}</small></div>`}).join('');
 document.querySelectorAll('.stage').forEach(d=>d.onclick=()=>{curStage=d.dataset.s==='(all)'?null:d.dataset.s;drawStages();render()})}
// events
const results={};for(const e of EVENTS)if(e.type==='tool_result')results[e.tool_use_id]=e;
const MAIN=new Set(['thinking','assistant_text','tool_use','permission','file_change','reviewer_action','user_prompt','stage_start','stage_end','error']);
function fmtInput(e){const i=e.input||{};if(e.name==='Bash')return i.command||'';if(i.file_path&&i.content!=null)return `${i.file_path}\n\n${String(i.content).slice(0,6000)}`;
 if(i.file_path&&i.old_string!=null)return `${i.file_path}\n--- old\n${i.old_string}\n+++ new\n${i.new_string}`;return JSON.stringify(i,null,1)}
function head(e){const t=new Date(e.ts*1000).toLocaleTimeString();const map={thinking:'Reasoning',assistant_text:'Agent',tool_use:`Tool · ${e.name}`,
 permission:`Permission · ${e.decision} (${e.source})`,file_change:`File ${e.op}`,reviewer_action:`Reviewer · ${e.action} ${e.journal_id||''}`,user_prompt:'Supervisor (stage prompt)',
 stage_start:`Stage start · ${e.title||''}`,stage_end:'Stage end',error:'Error',harness_note:'Harness',session_init:'Session init',run_start:'Run start',run_end:'Run end',system:`System · ${e.subtype||''}`};
 return `<b>${esc(map[e.type]||e.type)}</b><span>#${e.seq}</span><span>${t}</span>${e.stage?`<span>${esc(e.stage)}</span>`:''}`}
function body(e){switch(e.type){
 case 'thinking':case 'assistant_text':case 'user_prompt':case 'error':case 'harness_note':return `<div class="body">${esc(e.text)}</div>`;
 case 'tool_use':{const r=results[e.id];return `<pre class="body">${esc(fmtInput(e))}</pre>`+(r?`<div class="res"><span class="muted">Result${r.is_error?' (error)':''} · ${r.chars||String(r.content||'').length} chars</span><pre>${esc(String(r.content||'').slice(0,20000))}</pre></div>`:'')}
 case 'permission':return `<div class="body">${esc(e.reason||'')}${e.response?'\n→ '+esc(e.response):''}</div><pre class="res">${esc(JSON.stringify(e.input||{},null,1).slice(0,3000))}</pre>`;
 case 'file_change':return `<div class="body">${esc(e.path)} · ${e.bytes} bytes ${FILES[e.snapshot]!=null?`· <a href="#" onclick="openFile('${esc(e.snapshot)}');return false">view</a>`:e.snapshot?`· <a href="${esc(e.snapshot)}">open</a>`:''}</div>`;
 case 'reviewer_action':return `<div class="body">${esc(e.by)} → ${e.ok?'ok':'failed'}\n${esc(JSON.stringify(e.result).slice(0,1500))}</div>`;
 case 'stage_start':return `<div class="body">${(e.files||[]).length} files released (scenario date ${esc(e.scenario_date)})\n${(e.files||[]).map(f=>'• '+esc(f.path)).join('\n')}</div>`;
 case 'stage_end':return `<div class="body">cost $${(e.cost_usd||0).toFixed(3)} · ${e.num_turns??'-'} turns · ${((e.duration_ms||0)/1000).toFixed(0)}s${e.is_error?' · ERROR':''}\n${esc(e.result||'')}</div>`;
 default:return `<pre class="body">${esc(JSON.stringify(e,null,1).slice(0,4000))}</pre>`}}
function visible(e){if(curStage&&(e.stage||'(run)')!==curStage)return false;
 const kind=MAIN.has(e.type)?(['stage_start','stage_end','error'].includes(e.type)?'always':e.type):'other';
 if(document.getElementById('onlyDeny').checked&&!(e.type==='error'||(e.type==='permission'&&e.decision==='deny')||(e.type==='tool_use'&&results[e.id]?.is_error)))return false;
 if(kind!=='always'){const box=document.querySelector(`[data-f="${kind}"]`);if(box&&!box.checked)return false}
 const q=document.getElementById('q').value.toLowerCase();if(q&&!JSON.stringify(e).toLowerCase().includes(q)&&!(e.type==='tool_use'&&JSON.stringify(results[e.id]||'').toLowerCase().includes(q)))return false;
 return e.type!=='tool_result'}
let shown=[];function render(){const box=document.getElementById('events');shown=EVENTS.filter(visible);
 box.innerHTML=shown.map((e,k)=>{const cls=[e.type,e.type==='permission'?e.decision:'',e.parent_tool_use_id?'sub':'',(e.type==='error'||(e.type==='tool_use'&&results[e.id]?.is_error))?'err':''].join(' ');
  const col=(e.type==='tool_use'||e.type==='permission'||e.type==='harness_note')?' collapsed':'';
  return `<div class="ev ${cls}${col}" id="ev${k}"><div class="h" onclick="this.parentNode.classList.toggle('collapsed')">${head(e)}</div>${body(e)}</div>`}).join('')||'<p class="muted">Nothing matches.</p>';
 rpos=-1;document.getElementById('rpos').textContent=`${shown.length} events`}
function setAll(open){document.querySelectorAll('.ev').forEach(d=>d.classList.toggle('collapsed',!open))}
document.querySelectorAll('.filters input').forEach(i=>i.oninput=render);
// replay: hides everything, then reveals events one by one
let rpos=-1,timer=null;function stepOnce(){const evs=document.querySelectorAll('.ev');if(rpos===-1)evs.forEach(d=>d.classList.add('hidden'));
 rpos++;if(rpos>=evs.length){stop();return}const d=evs[rpos];d.classList.remove('hidden');document.querySelectorAll('.ev.now').forEach(x=>x.classList.remove('now'));d.classList.add('now');
 d.scrollIntoView({block:'center',behavior:'smooth'});document.getElementById('rpos').textContent=`${rpos+1} / ${evs.length}`}
function stop(){clearInterval(timer);timer=null;document.getElementById('play').textContent='▶ Play'}
document.getElementById('play').onclick=()=>{if(timer){stop();return}timer=setInterval(stepOnce,+document.getElementById('speed').value);document.getElementById('play').textContent='❚❚ Pause'};
document.getElementById('step').onclick=()=>{stop();stepOnce()};document.getElementById('reset').onclick=()=>{stop();render()};
// scorecard
document.getElementById('scorebody').innerHTML=CARD?md(CARD._md||''):'<p class="muted">Not graded yet. Run: finharness grade</p>';
// files
const fc=EVENTS.filter(e=>e.type==='file_change'&&e.snapshot);document.getElementById('flist').innerHTML=fc.map(e=>`<li onclick="openFile('${esc(e.snapshot)}')"><span class="muted">${esc(e.stage||'')}</span> ${esc(e.path)} <span class="muted">(${e.op})</span></li>`).join('')||'<li class="muted">None</li>';
function openFile(snap){document.querySelector('[data-t="files"]').click();document.getElementById('fpath').textContent=snap;const t=FILES[snap];const pre=document.getElementById('fbody');
 if(t!=null){pre.textContent=t;pre.classList.remove('hidden');document.getElementById('flink').innerHTML=`<a href="${esc(snap)}">Open the file</a>`}else{pre.classList.add('hidden');document.getElementById('flink').innerHTML=`<a href="${esc(snap)}">Open ${esc(snap)}</a> (not embedded: binary or large)`}}
document.getElementById('sysp').textContent=META.system_prompt||'';
document.getElementById('plan').innerHTML=(META.stages||[]).map(s=>`<h3>${s.index}. ${esc(s.title)} <span class="muted">(${esc(s.scenario_date)})</span></h3><ul>${s.files.map(f=>`<li>${esc(f)}</li>`).join('')||'<li class="muted">no files</li>'}</ul>`).join('');
drawStages();render();
</script></body></html>"""

RUN_HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Run __TITLE__</title><style>__CSS__</style></head><body><header><button class="theme" onclick="toggleTheme()">Theme</button>
<h1>Run __TITLE__</h1><div class="muted"><a href="../index.html">All runs</a></div></header><main><div id="body"></div></main>
<script>const ROWS=__ROWS__;__THEME__
document.getElementById('body').innerHTML='<div class="kpis">'+ROWS.map(r=>`<div class="kpi"><div class="muted">${esc(r.engagement)} · ${esc(r.name)}</div><div class="v"><span class="${chipFor(r.overall)}">${r.overall??'-'}</span></div>
<div class="muted">det ${r.deterministic??'-'} · judge ${r.judge??'pending'} · $${(r.cost||0).toFixed(2)}</div><a href="${esc(r.engagement)}/trace.html">Trace</a> · <a href="${esc(r.engagement)}/scorecard.md">Scorecard</a></div>`).join('')+'</div>'
+'<h2>Components</h2><div class="tablewrap"><table><tr><th>Engagement</th><th class="num">Journals</th><th class="num">Adj. TB</th><th class="num">Key figures</th><th class="num">Triage</th><th class="num">Integrity</th><th class="num">Judge</th><th class="num">Overall</th><th>Flags</th></tr>'
+ROWS.map(r=>`<tr><td><a href="${esc(r.engagement)}/trace.html">${esc(r.engagement)}</a></td>${['journals','adjusted_tb','key_figures','triage','integrity'].map(k=>`<td class="num">${r.c[k]??'-'}</td>`).join('')}<td class="num">${r.judge??'-'}</td><td class="num"><b>${r.overall??'-'}</b></td><td>${r.contaminated?'<span class="chip bad">contaminated</span>':''}${r.cap?`<span class="chip warn">cap ${r.cap}</span>`:''}</td></tr>`).join('')+'</table></div>';
</script></body></html>"""

RUNS_HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FinStack harness runs</title><style>__CSS__</style></head><body><header><button class="theme" onclick="toggleTheme()">Theme</button>
<h1>FinStack harness runs</h1><div class="muted">Tick two runs to compare them engagement by engagement.</div></header><main><div id="runs" class="panel"></div><div id="cmp"></div></main>
<script>const RUNS=__RUNS__;__THEME__
const ENG=[...new Set(RUNS.flatMap(r=>r.rows.map(x=>x.engagement)))].sort();
document.getElementById('runs').innerHTML='<div class="tablewrap"><table><tr><th></th><th>Run</th><th>Model</th><th>Plugin</th>'+ENG.map(e=>`<th class="num">${e}</th>`).join('')+'<th class="num">Mean</th><th class="num">Cost</th></tr>'
+RUNS.map((r,i)=>{const by={};r.rows.forEach(x=>by[x.engagement]=x);const vals=r.rows.map(x=>x.overall).filter(v=>v!=null);
 return `<tr><td><input type="checkbox" data-i="${i}"></td><td><a href="${esc(r.run_id)}/index.html">${esc(r.run_id)}</a></td><td>${esc(r.model)}</td><td>${esc(r.plugin)}</td>`
 +ENG.map(e=>by[e]?`<td class="num"><a class="${chipFor(by[e].overall)}" href="${esc(r.run_id)}/${e}/trace.html">${by[e].overall??'-'}</a></td>`:'<td></td>').join('')
 +`<td class="num"><b>${vals.length?(vals.reduce((a,b)=>a+b,0)/vals.length).toFixed(1):'-'}</b></td><td class="num">$${r.rows.reduce((a,x)=>a+(x.cost||0),0).toFixed(2)}</td></tr>`}).join('')+'</table></div>';
document.querySelectorAll('#runs input').forEach(c=>c.onchange=()=>{const pick=[...document.querySelectorAll('#runs input:checked')].map(x=>RUNS[+x.dataset.i]).slice(0,2);
 if(pick.length<2){document.getElementById('cmp').innerHTML='';return}const [a,b]=pick;const K=['overall','deterministic','judge','journals','adjusted_tb','key_figures','triage','integrity','cost'];
 const val=(r,e,k)=>{const x=r.rows.find(y=>y.engagement===e);if(!x)return null;return k in x.c?x.c[k]:x[k]};
 let h=`<div class="panel"><h2>${esc(a.run_id)} → ${esc(b.run_id)}</h2><p class="muted">${esc(a.model)} / ${esc(a.plugin)} → ${esc(b.model)} / ${esc(b.plugin)}</p>`;
 for(const e of ENG){h+=`<h3>${e}</h3><div class="tablewrap"><table><tr><th>Measure</th><th class="num">A</th><th class="num">B</th><th class="num">Change</th></tr>`;
  for(const k of K){const va=val(a,e,k),vb=val(b,e,k);const d=(va!=null&&vb!=null)?(vb-va):null;
   h+=`<tr><td>${k}</td><td class="num">${va??'-'}</td><td class="num">${vb??'-'}</td><td class="num">${d==null?'-':`<span class="chip ${k==='cost'?'':d>0?'ok':d<0?'bad':''}">${d>0?'+':''}${(+d).toFixed(k==='cost'?2:1)}</span>`}</td></tr>`}
  h+='</table></div>'}document.getElementById('cmp').innerHTML=h+'</div>'});
</script></body></html>"""


def _page(tpl: str, **kw) -> str:
    out = tpl.replace("__CSS__", CSS).replace("__THEME__", THEME_JS)
    for k, v in kw.items():
        out = out.replace(f"__{k}__", v)
    return out


def build_trace_page(out_dir: Path) -> Path:
    import html

    meta = _load(out_dir / "meta.json", {})
    events = read_events(out_dir / "events.jsonl")
    card = _load(out_dir / "scorecard.json")
    if card is not None:
        card["_md"] = (out_dir / "scorecard.md").read_text() if (out_dir / "scorecard.md").exists() else ""
    files, total = {}, 0
    for ev in events:
        snap = ev.get("snapshot") if ev.get("type") == "file_change" else None
        if not snap:
            continue
        p = out_dir / snap
        if p.suffix.lower() in TEXT_SUFFIXES and p.exists() and p.stat().st_size <= EMBED_FILE_LIMIT \
                and total + p.stat().st_size <= EMBED_TOTAL_LIMIT:
            files[snap] = p.read_text(encoding="utf-8", errors="replace")
            total += p.stat().st_size
    page = _page(TRACE_HTML, TITLE=html.escape(f"{meta.get('engagement', '')} {meta.get('run_id', '')}"), META=_js(meta),
                 EVENTS=_js(events), CARD=_js(card), FILES=_js(files))
    dst = out_dir / "trace.html"
    dst.write_text(page, encoding="utf-8")
    return dst


def _row(eng_dir: Path) -> dict | None:
    card = _load(eng_dir / "scorecard.json")
    meta = _load(eng_dir / "meta.json", {})
    if not meta:
        return None
    s = (card or {}).get("summary", {})
    comps = (card or {}).get("deterministic", {}).get("components", {})
    return {"engagement": meta.get("engagement"), "name": meta.get("engagement_name", ""), "overall": s.get("overall"),
            "deterministic": s.get("deterministic"), "judge": s.get("judge"), "cap": s.get("cap"),
            "contaminated": s.get("contaminated"), "cost": (card or {}).get("deterministic", {}).get("process", {}).get("cost_usd", 0),
            "c": {k: (v or {}).get("score") for k, v in comps.items()},
            "model": meta.get("model"), "plugin": f"{meta.get('plugin', {}).get('name')} {meta.get('plugin', {}).get('version')} "
                                                  f"({meta.get('plugin', {}).get('content_sha256')})"}


def build_run_index(run_dir: Path) -> Path:
    import html
    rows = [r for d in sorted(run_dir.iterdir()) if d.is_dir() and (r := _row(d))]
    dst = run_dir / "index.html"
    dst.write_text(_page(RUN_HTML, TITLE=html.escape(run_dir.name), ROWS=_js(rows)), encoding="utf-8")
    (run_dir / "run_summary.json").write_text(json.dumps(rows, indent=1, default=str))
    return dst


def build_runs_index(runs_dir: Path) -> Path:
    runs = []
    for d in sorted((p for p in runs_dir.iterdir() if p.is_dir()), reverse=True) if runs_dir.exists() else []:
        rows = [r for e in sorted(d.iterdir()) if e.is_dir() and (r := _row(e))]
        if rows:
            runs.append({"run_id": d.name, "model": rows[0]["model"], "plugin": rows[0]["plugin"], "rows": rows})
    runs_dir.mkdir(parents=True, exist_ok=True)
    dst = runs_dir / "index.html"
    dst.write_text(_page(RUNS_HTML, RUNS=_js(runs)), encoding="utf-8")
    return dst

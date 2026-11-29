"""The review page: the statements as they will print, where every number opens its trace."""
from __future__ import annotations

import html
import json

from .store import Engagement, num

PAGE = r"""<title>__TITLE__</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:wght@400;600&display=swap">
<style>
/* Layout: statements on the left as printed pages, trace and review tools in a sticky panel on the right */
:root{--bg:#eef2f1;--surface:#ffffff;--fg:#15211f;--muted:#5b6b68;--line:#d6dfdd;--accent:#1d6b58;--accent-soft:#e0efe9;
--warn:#9a5b00;--warn-soft:#fbefdc;--bad:#b3261e;--bad-soft:#fbe4e2;--chg:#3b4fb8;--chg-soft:#e6e9fb;
--paper:#ffffff;--paper-ink:#1b1f24;--f-body:"Inter",system-ui,sans-serif;--f-num:"IBM Plex Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0f1716;--surface:#16211f;--fg:#e3ecea;--muted:#93a6a2;--line:#2a3a37;--accent:#5cc3a6;--accent-soft:#17332c;--warn:#f0b35a;--warn-soft:#3a2a12;--bad:#f2867e;--bad-soft:#3d1a18;--chg:#9aa8ff;--chg-soft:#1f2547;--paper:#fbfaf7;--paper-ink:#1b1f24;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0f1716;--surface:#16211f;--fg:#e3ecea;--muted:#93a6a2;--line:#2a3a37;--accent:#5cc3a6;--accent-soft:#17332c;--warn:#f0b35a;--warn-soft:#3a2a12;--bad:#f2867e;--bad-soft:#3d1a18;--chg:#9aa8ff;--chg-soft:#1f2547;--paper:#fbfaf7;--paper-ink:#1b1f24;color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--fg);font-family:var(--f-body);font-size:14px;line-height:1.5;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:20px 60px}
header.top{max-width:1320px;margin:0 auto 14px;display:flex;flex-wrap:wrap;gap:10px 18px;align-items:baseline;justify-content:space-between}
header.top h1{font-size:1.25rem;margin:0}
.meta{color:var(--muted);font-size:.85rem}
.summary{display:flex;flex-wrap:wrap;gap:8px}
.pill{font-size:.75rem;font-weight:600;padding:2px 9px;border-radius:99px;background:var(--line);color:var(--fg);white-space:nowrap}
.pill.pass{background:var(--accent-soft);color:var(--accent)}.pill.fail{background:var(--bad-soft);color:var(--bad)}
.pill.pending,.pill.explained{background:var(--warn-soft);color:var(--warn)}.pill.chg{background:var(--chg-soft);color:var(--chg)}
.layout{max-width:1320px;margin:0 auto;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,440px);gap:16px;align-items:start}
@media (max-width:900px){.layout{grid-template-columns:minmax(0,1fr)}}
.doc{background:var(--paper);color:var(--paper-ink);border-radius:10px;padding:8px 28px;border:1px solid var(--line);min-width:0;overflow-x:auto}
.doc [data-fig]{cursor:pointer;border-radius:3px}
.doc [data-fig]:hover{background:#e0efe9}
.doc [data-fig].sel{outline:2px solid #1d6b58;background:#e0efe9}
.doc [data-fig].moved{color:#3b4fb8;font-weight:600}
.doc [data-fig].flag{box-shadow:inset 0 -2px 0 #b3261e}
.side{position:sticky;top:env(safe-area-inset-top,0px);max-height:calc(100vh - 20px);overflow:auto;background:var(--surface);border:1px solid var(--line);border-radius:10px;min-width:0}
.tabs{display:flex;flex-wrap:wrap;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--surface);z-index:1}
.tabs button{font:inherit;font-size:.82rem;border:0;background:none;color:var(--muted);padding:10px 12px;cursor:pointer;border-bottom:2px solid transparent}
.tabs button[aria-selected="true"]{color:var(--fg);border-bottom-color:var(--accent);font-weight:600}
.tabs button:focus-visible,.drill:focus-visible,.crumbs button:focus-visible{outline:2px solid var(--accent)}
.pane{padding:14px;display:flex;flex-direction:column;gap:14px}
h5{margin:0 0 6px;font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:600}
.big{font-family:var(--f-num);font-size:1.4rem;font-variant-numeric:tabular-nums}
.crumbs{display:flex;flex-wrap:wrap;gap:2px;align-items:center;font-size:.8rem}
.crumbs button{font:inherit;background:none;border:0;color:var(--accent);cursor:pointer;padding:2px 4px;border-radius:4px;text-align:left}
.crumbs .here{font-weight:600;padding:2px 4px}.crumbs .sep{color:var(--muted)}
.grp{display:flex;flex-direction:column;gap:5px}
.drill{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;width:100%;text-align:left;font:inherit;color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:7px 10px;cursor:pointer}
.drill:hover{border-color:var(--accent)}
.drill .amt{font-family:var(--f-num);font-variant-numeric:tabular-nums;white-space:nowrap}
.drill .sub{grid-column:1/-1;font-size:.76rem;color:var(--muted)}
.card{border:1px solid var(--line);border-radius:8px;padding:9px 11px;display:flex;flex-direction:column;gap:3px;font-size:.85rem}
.mono{font-family:var(--f-num);font-size:.85em}
table.t{border-collapse:collapse;width:100%;font-size:.82rem}
table.t td,table.t th{padding:5px 6px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
table.t th{font-size:.7rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
table.t td.n{text-align:right;font-family:var(--f-num);white-space:nowrap}
.chk{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 8px;align-items:start;font-size:.84rem}
.chk .d{color:var(--muted);font-size:.78rem}
.chkrow{cursor:pointer}
.empty{color:var(--muted)}
.filter{display:flex;flex-wrap:wrap;gap:6px}
.filter button{font:inherit;font-size:.78rem;border:1px solid var(--line);background:var(--surface);color:var(--fg);border-radius:99px;padding:3px 10px;cursor:pointer}
.filter button[aria-pressed="true"]{background:var(--accent);color:var(--surface);border-color:var(--accent)}
__FS_CSS__
</style>
<header class="top">
  <div><h1>__CLIENT__ · financial statements review</h1><div class="meta">__META__</div></div>
  <div class="summary" id="summary"></div>
</header>
<div class="layout">
  <main class="doc" id="doc">__DOC__</main>
  <aside class="side">
    <div class="tabs" role="tablist">
      <button role="tab" data-tab="trace" aria-selected="true">Trace</button>
      <button role="tab" data-tab="checks" aria-selected="false">Checks</button>
      <button role="tab" data-tab="changes" aria-selected="false">Changes</button>
      <button role="tab" data-tab="journals" aria-selected="false">Journals</button>
      <button role="tab" data-tab="docs" aria-selected="false">Documents</button>
    </div>
    <div class="pane" id="pane"></div>
  </aside>
</div>
<script>
const DATA=__DATA__;
const F=DATA.figures,K=DATA.links,TB=DATA.tb,SL=DATA.sl,JL=DATA.jl,JN=DATA.journals,DOCS=DATA.docs,REC=DATA.recons;
const fmt=v=>{v=Math.sign(v)*Math.round(Math.abs(v));if(!v)return "-";const s=Math.abs(v).toLocaleString("en-NZ");return v<0?"("+s+")":s};
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let tab="trace",path=[],period="cy",jfilter="all";
const moved=new Set((DATA.changes&&DATA.changes.moved||[]).map(m=>m.figure_id));
const flagged=new Set(DATA.checks.filter(c=>c.status==="fail"&&c.figure_id).map(c=>c.figure_id));
document.querySelectorAll("[data-fig]").forEach(el=>{
  const id=el.dataset.fig;if(el.dataset.period==="cy"&&moved.has(id))el.classList.add("moved");
  if(flagged.has(id))el.classList.add("flag");
  el.tabIndex=0;el.setAttribute("role","button");
  const go=()=>{period=el.dataset.period;path=[{t:"fig",id}];setTab("trace");sel(id)};
  el.addEventListener("click",go);el.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();go()}});
});
function sel(id){document.querySelectorAll(".doc [data-fig].sel").forEach(e=>e.classList.remove("sel"));
  document.querySelectorAll(`.doc [data-fig="${CSS.escape(id)}"][data-period="${period}"]`).forEach(e=>e.classList.add("sel"))}
function summary(){const c={pass:0,fail:0,pending:0,explained:0};DATA.checks.forEach(x=>c[x.status]=(c[x.status]||0)+1);
  document.getElementById("summary").innerHTML=`<span class="pill pass">${c.pass} pass</span><span class="pill fail">${c.fail} fail</span><span class="pill pending">${c.pending} pending</span><span class="pill explained">${c.explained} explained</span>`+(moved.size?`<span class="pill chg">${moved.size} figures moved since ${esc(DATA.prev_run||"")}</span>`:"")}
function setTab(t){tab=t;document.querySelectorAll(".tabs button").forEach(b=>b.setAttribute("aria-selected",b.dataset.tab===t));render()}
document.querySelectorAll(".tabs button").forEach(b=>b.onclick=()=>setTab(b.dataset.tab));
function docCard(id,ver,ref){const fam=DOCS[id];if(!fam)return "";const vs=fam.versions;
  return `<div class="card"><div><b class="mono">${esc(id)}</b> ${esc(fam.family)}</div>${ref?`<div class="mono">${esc(ver)} · ${esc(ref)}</div>`:""}
  <div class="mono" style="font-size:.75rem;color:var(--muted)">${esc((vs.find(v=>v.version===ver)||vs[vs.length-1]).file)}</div>
  ${vs.map(v=>`<div><span class="pill ${v.status==="current"?"pass":v.status==="rejected"?"fail":""}">${esc(v.version)} ${esc(v.status)}</span> <span style="color:var(--muted);font-size:.78rem">received ${esc(v.received)}${v.reason?" · "+esc(v.reason):""}</span></div>`).join("")}</div>`}
const KIND={figure:"Made up of",figure_neg:"Made up of",tb:"Trial balance accounts",journal:"Journals",schedule:"Schedule rows",note:"Note disclosure",recon:"Reconciling differences"};
function child(l){const k=l.child_kind;
  if(k==="figure"||k==="figure_neg"||k==="note"){const f=F[l.child_id];return {label:f?f.label:l.child_id,sub:k==="note"?"Note "+(DATA.note_no[(f&&f.statement||"").slice(5)]||"")+" · open":(f?f.kind.replace("_"," "):"")+" · open",node:{t:"fig",id:l.child_id}}}
  if(k==="tb"){const t=TB[l.child_id];return {label:`${t.entity} ${t.account} ${t.account_name}`,sub:`${t.doc_id} ${t.version} · ${t.src_ref}`,node:{t:"tb",id:l.child_id}}}
  if(k==="schedule"){const s=SL[l.child_id];return {label:s.description,sub:`${s.category} · ${s.entity} · ${s.doc_id} ${s.version} · ${s.src_ref}`,node:{t:"sl",id:l.child_id}}}
  if(k==="journal"){const j=JL[l.child_id];return {label:`${j.journal_id} ${j.entity} ${j.account}`,sub:`${j.type.replace("_"," ")} · ${j.reason}`,node:{t:"jn",id:j.journal_id}}}
  if(k==="recon"){const r=REC[l.child_id]||{};return {label:"Unreconciled difference",sub:`${r.entity||""} · schedule vs TB`,node:null}}
  return {label:l.child_id,sub:k,node:null}}
function nodeLabel(n){if(n.t==="fig")return (F[n.id]||{}).label||n.id;if(n.t==="tb")return TB[n.id].account+" "+TB[n.id].account_name;if(n.t==="sl")return SL[n.id].description;if(n.t==="jn")return n.id;return n.id}
function trace(){
  if(!path.length)return `<p class="empty">Click any number in the statements to see what it is made of, the source documents, and how it changed.</p>`;
  const n=path[path.length-1];
  let h=`<div class="crumbs">${path.map((p,i)=>i===path.length-1?`<span class="here">${esc(nodeLabel(p))}</span>`:`<button data-i="${i}">${esc(nodeLabel(p))}</button><span class="sep">›</span>`).join("")}</div>`;
  if(n.t==="fig"){const f=F[n.id];if(!f)return h+"<p>Not found</p>";
    h+=`<div><h5>${esc(f.kind.replace("_"," "))} · ${period==="cy"?"current year":"prior year"}</h5><div class="big">${fmt(f[period])}</div>
    <div style="color:var(--muted);font-size:.82rem">PY ${fmt(f.py)}${f.prev!==null&&f.prev!==undefined&&Math.round(f.prev)!==Math.round(f.cy)?` · <span class="pill chg">was ${fmt(f.prev)} in ${esc(DATA.prev_run)}</span>`:""}</div></div>`;
    if(period==="py"){h+=`<div class="card">Prior year figure from ${esc(DATA.py_source)}. ${f.has_py?"":"<b>No prior year figure loaded.</b>"}</div>`}
    const ls=(K[n.id]||[]);const groups={};ls.forEach(l=>{
      if(l.child_kind==="note"){const nt=F[l.child_id];const nid=(nt&&nt.statement||"").slice(5);const g="Note "+(DATA.note_no[nid]||"")+" "+(DATA.note_titles[nid]||"");
        if(groups[g])return;groups[g]=(K[l.child_id]||[]).filter(x=>Math.round(x.amount)!==0||true);return}
      const g=KIND[l.child_kind]||l.child_kind;(groups[g]=groups[g]||[]).push(l)});
    for(const [g,items] of Object.entries(groups)){const tot=items.reduce((s,l)=>s+l.amount,0);
      h+=`<div class="grp"><h5>${esc(g)} · ${fmt(tot)}</h5>${items.map((l,i)=>{const c=child(l);return `<button class="drill" data-node='${esc(JSON.stringify(c.node))}'><span>${esc(c.label)}</span><span class="amt">${fmt(l.amount)}</span><span class="sub">${esc(c.sub)}</span></button>`}).join("")}</div>`}
    const cs=DATA.checks.filter(c=>c.figure_id===n.id);if(cs.length)h+=`<div><h5>Checks</h5><div class="chk">${cs.map(c=>`<span class="pill ${c.status}">${c.status}</span><div>${esc(c.description)}<div class="d">${esc(c.detail)}</div></div>`).join("")}</div></div>`;
    const rs=Object.values(REC).filter(r=>(DATA.note_lines[r.note_id]||[]).includes(n.id)||r.statement_line===n.id);
    if(rs.length)h+=`<div><h5>Reconciliations</h5><table class="t"><tr><th>Entity</th><th class="n">TB</th><th class="n">Schedule</th><th class="n">Diff</th><th></th></tr>${rs.map(r=>`<tr><td>${esc(r.entity)} <span class="mono">${esc(r.doc_ref)}</span></td><td class="n">${fmt(r.tb_balance)}</td><td class="n">${fmt(r.schedule_total)}</td><td class="n">${fmt(r.difference)}</td><td><span class="pill ${r.status}">${esc(r.status)}</span></td></tr>`).join("")}</table></div>`;
    const ch=(DATA.changes&&DATA.changes.moved||[]).find(m=>m.figure_id===n.id);
    if(ch)h+=`<div><h5>What changed since ${esc(DATA.prev_run)}</h5><table class="t">${ch.causes.map(c=>`<tr><td>${esc(c.source)}</td><td class="n">${fmt(c.change)}</td></tr>`).join("")||"<tr><td>Derived from other figures</td></tr>"}</table></div>`;
    const docs=new Set();const walk=(id,seen)=>{if(seen.has(id))return;seen.add(id);(K[id]||[]).forEach(l=>{if(l.child_kind==="tb")docs.add(TB[l.child_id].doc_id+"|"+TB[l.child_id].version);else if(l.child_kind==="schedule")docs.add(SL[l.child_id].doc_id+"|"+SL[l.child_id].version);else if(l.child_kind==="journal"){const ev=JN[JL[l.child_id].journal_id].evidence;if(DOCS[ev])docs.add(ev+"|"+DOCS[ev].current)}else if(["figure","figure_neg","note"].includes(l.child_kind))walk(l.child_id,seen)})};walk(n.id,new Set());
    if(docs.size)h+=`<div><h5>All source documents behind this number</h5><div class="grp">${[...docs].sort().map(d=>{const [id,v]=d.split("|");return docCard(id,v,"")}).join("")}</div></div>`;
  }
  if(n.t==="tb"){const t=TB[n.id];h+=`<div><h5>Trial balance line</h5><div class="big">${fmt(t.balance)}</div><div style="color:var(--muted);font-size:.82rem">Debit positive, as in the client's TB</div></div><div><h5>Source document</h5>${docCard(t.doc_id,t.version,t.src_ref)}</div>`;
    const other=Object.values(TB).filter(x=>x.entity===t.entity&&x.account===t.account&&x.line_id!==t.line_id);
    if(DATA.tb_history[t.entity+"|"+t.account])h+=`<div><h5>This account in every TB version</h5><table class="t">${DATA.tb_history[t.entity+"|"+t.account].map(x=>`<tr><td class="mono">${esc(x.doc_id)} ${esc(x.version)}</td><td>${esc(x.status)}</td><td class="n">${fmt(x.balance)}</td></tr>`).join("")}</table></div>`}
  if(n.t==="sl"){const s=SL[n.id];h+=`<div><h5>Schedule row</h5><div class="big">${fmt(s.amount)}</div><div>${esc(s.description)} · ${esc(s.category)}</div></div><div><h5>Source document</h5>${docCard(s.doc_id,s.version,s.src_ref)}</div>`}
  if(n.t==="jn"){const j=JN[n.id];h+=`<div><h5>${esc(j.journal_type.replace("_"," "))} journal</h5><div class="big">${esc(j.journal_id)}</div><div>${esc(j.reason)}</div></div>
    <div class="card"><div>Status <span class="pill ${j.status==="approved"||j.status==="reported"?"pass":"pending"}">${esc(j.status)}</span></div><div>Raised by ${esc(j.raised_by)} on ${esc(j.raised_on)}</div><div>Approved by ${esc(j.approved_by||"-")}${j.second_approver?" and "+esc(j.second_approver):""} ${esc(j.approved_on||"")}</div>${j.journal_type==="correcting"?`<div>Reported to client: ${esc(j.reported_to_client||"not yet")}</div>`:""}</div>
    <div><h5>Lines</h5><table class="t"><tr><th>Entity</th><th>Account</th><th class="n">Debit</th><th class="n">Credit</th></tr>${j.lines.map(l=>`<tr><td>${esc(l.entity)}</td><td>${esc(l.account)} ${esc(l.name||"")}</td><td class="n">${l.amount>0?fmt(l.amount):""}</td><td class="n">${l.amount<0?fmt(-l.amount):""}</td></tr>`).join("")}</table></div>
    ${DOCS[j.evidence]?`<div><h5>Evidence</h5>${docCard(j.evidence,DOCS[j.evidence].current,"")}</div>`:`<div class="card">Evidence: ${esc(j.evidence)}</div>`}`}
  return h}
function checks(){const order={fail:0,pending:1,explained:2,pass:3};const cs=[...DATA.checks].sort((a,b)=>order[a.status]-order[b.status]||a.area.localeCompare(b.area));
  const so=DATA.signoffs||[];
  return `<div><h5>Sign-offs</h5>${so.length?`<table class="t">${so.map(s=>`<tr><td class="mono">${esc(s.section)}</td><td>${esc(s.by)} ${esc(s.on)} (${esc(s.run.split("_")[0])})</td><td><span class="pill ${s.fingerprint?"pass":"fail"}">${s.fingerprint?"current":"cleared: changed since"}</span></td></tr>`).join("")}</table>`:"<p class='empty'>No sign-offs yet.</p>"}</div><div class="chk">${cs.map((c,i)=>`<span class="pill ${c.status}">${c.status}</span><div class="${c.figure_id?"chkrow":""}" data-fig-go="${esc(c.figure_id)}"><b>${esc(c.area)}</b> · ${esc(c.description)}<div class="d">${esc(c.detail)}</div></div>`).join("")}</div>`}
function changes(){const c=DATA.changes;if(!c)return `<p class="empty">This is the first version. Changes appear from the next run.</p>`;
  return `<div class="card">Comparing <b>${esc(c.from)}</b> to <b>${esc(c.to)}</b></div>
  ${c.documents.length?`<div><h5>New or changed documents</h5><table class="t">${c.documents.map(d=>`<tr><td class="mono">${esc(d.doc_id)} ${esc(d.version)}</td><td>${esc(d.family)}</td><td><span class="pill ${d.status==="current"?"pass":d.status==="rejected"?"fail":""}">${esc(d.status)}</span></td></tr>`).join("")}</table></div>`:""}
  ${c.journals.length?`<div><h5>New or changed journals</h5><table class="t">${c.journals.map(j=>`<tr><td class="mono">${esc(j.journal_id)}</td><td>${esc(j.reason)}</td><td>${esc(j.status)}</td></tr>`).join("")}</table></div>`:""}
  <div><h5>Figures that moved</h5>${c.moved.length?`<div class="grp">${c.moved.map(m=>`<button class="drill" data-node='${esc(JSON.stringify({t:"fig",id:m.figure_id}))}'><span>${esc(m.label)}</span><span class="amt">${fmt(m.old)} → ${fmt(m.new)}</span><span class="sub">${esc(m.figure_id)} · ${m.causes.map(x=>esc(x.source)+" "+fmt(x.change)).join("; ")||"derived"}</span></button>`).join("")}</div>`:"<p class='empty'>No figures moved.</p>"}</div>`}
function journals(){const types=["all","correcting","client_late","presentation","elimination"];
  const js=Object.values(JN).filter(j=>jfilter==="all"||j.journal_type===jfilter);
  return `<div class="filter">${types.map(t=>`<button data-jf="${t}" aria-pressed="${t===jfilter}">${t.replace("_"," ")}</button>`).join("")}</div>
  <div class="grp">${js.map(j=>`<button class="drill" data-node='${esc(JSON.stringify({t:"jn",id:j.journal_id}))}'><span>${esc(j.journal_id)} ${esc(j.reason)}</span><span class="amt">${fmt(j.total)}</span><span class="sub">${esc(j.journal_type.replace("_"," "))} · ${esc(j.status)}${j.approved_by?" · approved by "+esc(j.approved_by):""}</span></button>`).join("")||"<p class='empty'>No journals.</p>"}</div>`}
function docsTab(){return `<div class="grp">${Object.keys(DOCS).sort().map(id=>docCard(id,DOCS[id].current,"")).join("")}</div>`}
function render(){const p=document.getElementById("pane");
  p.innerHTML=tab==="trace"?trace():tab==="checks"?checks():tab==="changes"?changes():tab==="journals"?journals():docsTab();
  p.querySelectorAll(".crumbs button").forEach(b=>b.onclick=()=>{path=path.slice(0,+b.dataset.i+1);render()});
  p.querySelectorAll(".drill").forEach(b=>{const nd=JSON.parse(b.dataset.node||"null");if(!nd){b.disabled=true;return}
    b.onclick=()=>{if(tab!=="trace"){path=[nd];setTab("trace")}else{path.push(nd);render()}if(nd.t==="fig")sel(nd.id)}});
  p.querySelectorAll("[data-fig-go]").forEach(d=>{if(!d.dataset.figGo)return;d.onclick=()=>{period="cy";path=[{t:"fig",id:d.dataset.figGo}];setTab("trace");sel(d.dataset.figGo);
    const el=document.querySelector(`.doc [data-fig="${CSS.escape(d.dataset.figGo)}"]`);if(el)el.scrollIntoView({block:"center",behavior:"smooth"})}});
  p.querySelectorAll("[data-jf]").forEach(b=>b.onclick=()=>{jfilter=b.dataset.jf;render()});
}
summary();
const start=DATA.start&&F[DATA.start]?DATA.start:null;if(start){path=[{t:"fig",id:start}];sel(start)}
render();
</script>
"""


def build_page(eng: Engagement, run: str, result: dict, doc_html: str, checks: list[dict],
               changes: dict | None, prev_run: str | None, start: str = "bs.ar") -> str:
    """Build the interactive review page for one run.

    The page shows the statements as they will print, with every number
    clickable to open its trace down to TB lines, journals, schedule rows and
    source documents. Side tabs list the checks, what changed since the
    previous run, the journals and the documents. All the data the page needs
    is embedded as JSON, so it works as a single self-contained file.

    Args:
        eng: The engagement.
        run: Run folder name.
        result: Build result from ``build.build``.
        doc_html: Rendered statements from ``render.render``.
        checks: All check rows for the run.
        changes: Change report from the previous run, or None.
        prev_run: Previous run folder name, or None for the first run.
        start: Figure ID whose trace is open when the page loads.

    Returns:
        str: The page HTML.
    """
    prof = eng.profile()
    figs = {f["figure_id"]: f for f in result["figures"]}
    prev = {}
    if prev_run:
        prev = {f["figure_id"]: num(f["cy"]) for f in eng.read("figures") if f["run"] == prev_run}
    links: dict[str, list] = {}
    for l in result["links"]:
        links.setdefault(l["figure_id"], []).append({"child_id": l["child_id"], "child_kind": l["child_kind"],
                                                     "amount": l["amount"]})
    used = {l["child_id"] for l in result["links"]}
    tb_all = eng.read("tb_lines")
    tb = {l["line_id"]: {**l, "balance": num(l["balance"])} for l in tb_all if l["line_id"] in used}
    sl = {l["line_id"]: {**l, "amount": num(l["amount"])} for l in eng.read("schedule_lines") if l["line_id"] in used}
    docs_rows = eng.read("documents")
    status = {(d["doc_id"], d["version"]): d["status"] for d in docs_rows}
    hist: dict[str, list] = {}
    for l in tb_all:
        hist.setdefault(f"{l['entity']}|{l['account']}", []).append(
            {"doc_id": l["doc_id"], "version": l["version"], "balance": num(l["balance"]),
             "status": status.get((l["doc_id"], l["version"]), "")})
    hist = {k: v for k, v in hist.items() if len(v) > 1}
    names = {(l["entity"], l["account"]): l["account_name"] for l in tb_all}
    adj = eng.read("adjustments")
    al = eng.read("adjustment_lines")
    journals = {}
    for j in adj:
        journals[j["journal_id"]] = {**j, "total": num(j["total"]),
                                     "lines": [{"entity": l["entity"], "account": l["account"], "amount": num(l["amount"]),
                                                "name": names.get((l["entity"], l["account"]), "")}
                                               for l in al if l["journal_id"] == j["journal_id"]]}
    jl = {}
    for l in result["leaves"]:
        if l["kind"] == "journal":
            jl[l["id"]] = {"journal_id": l["journal"], "entity": l["entity"], "account": f"{l['account']} {l['name']}",
                           "type": l["jtype"], "reason": l["reason"]}
    docs = {}
    for d in docs_rows:
        fam = docs.setdefault(d["doc_id"], {"family": d["family"], "versions": [], "current": d["version"]})
        fam["versions"].append({k: d[k] for k in ("version", "status", "received", "reason", "file")})
        if d["status"] == "current":
            fam["current"] = d["version"]
    recons = {}
    for r in result["recons"]:
        recons[r["recon_id"]] = {**r}
    note_lines: dict[str, list] = {}
    for f in result["figures"]:
        if f["statement"].startswith("note."):
            note_lines.setdefault(f["statement"][5:], []).append(f["figure_id"])
    for n in result["notes"]:
        sls = (n.get("statement_line") or "").split("|")
        note_lines.setdefault(n["note_id"], []).extend(sls)
    note_no = {n["note_id"]: i for i, n in enumerate(result["notes"], 2)}
    data = {
        "figures": {k: {"label": v["label"], "kind": v["kind"], "cy": v["cy"], "py": v["py"], "statement": v["statement"],
                        "has_py": v.get("has_py", False), "prev": prev.get(k) if prev_run else None}
                    for k, v in figs.items()},
        "links": links, "tb": tb, "sl": sl, "jl": jl, "journals": journals, "docs": docs, "recons": recons,
        "checks": checks, "changes": changes, "prev_run": prev_run.split("_")[0] if prev_run else None,
        "tb_history": hist, "note_lines": note_lines, "note_no": note_no,
        "note_titles": {n["note_id"]: n["title"] for n in result["notes"]},
        "py_source": "00_prior_year/py_figures.csv (from last year's signed statements)", "start": start,
        "signoffs": eng.read("signoffs"),
    }
    css = eng.path("05_template", "style.css").read_text(encoding="utf-8")
    meta = (f"Balance date {prof['balance_date']} · {prof['framework']} · version {run.split('_')[0]} "
            f"({run}) · {len(prof['entities'])} entit{'y' if len(prof['entities']) == 1 else 'ies'}")
    page = (PAGE.replace("__TITLE__", html.escape(f"{prof['client']} FY{prof['year']} Review"))
            .replace("__CLIENT__", html.escape(prof["client"])).replace("__META__", html.escape(meta))
            .replace("__FS_CSS__", css).replace("__DOC__", doc_html)
            .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    return page

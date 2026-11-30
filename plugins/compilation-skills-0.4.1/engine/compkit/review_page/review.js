/* Review page. DATA is embedded by review.py. Nothing here writes to the engagement: review points and journal
   decisions (approve or reject) are kept in this browser until the reviewer exports them, and `points import`
   loads the file into the register. */
const F=DATA.figures,K=DATA.links,TB=DATA.tb,SL=DATA.sl,JL=DATA.jl,JN=DATA.journals,DOCS=DATA.docs,REC=DATA.recons,NOTES=DATA.notes;
const fmt=v=>{if(v===null||v===undefined||v==="")return "";v=Number(v);v=Math.sign(v)*Math.round(Math.abs(v));if(!v)return "-";const s=Math.abs(v).toLocaleString("en-NZ");return v<0?"("+s+")":s};
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const today=()=>{const d=new Date();return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")};
const uid=()=>(window.crypto&&crypto.randomUUID)?crypto.randomUUID():Date.now().toString(36)+Math.random().toString(36).slice(2);
const node=o=>esc(JSON.stringify(o));
const PENDING=new Set(["proposed","awaiting second approval","draft"]);
const sameName=(a,b)=>String(a||"").toLowerCase().replace(/\s+/g," ").trim()===String(b||"").toLowerCase().replace(/\s+/g," ").trim();
let rejectOpen=null;
let tab="trace",path=[],period="cy",jfilter="all",pfilter="live",scope=null,base=DATA.base,form=null,replyTo=null,focusBlock=null;
if(base&&!DATA.compare[base])base=null;

/* ---------- reviewer's drafts, kept in this browser ---------- */
const LS="fsreview:"+DATA.key;
let local={reviewer:"",points:[],replies:[],clears:[],decisions:[]};
try{Object.assign(local,JSON.parse(localStorage.getItem(LS)||"{}"))}catch(e){}
function saveLocal(){try{localStorage.setItem(LS,JSON.stringify(local))}catch(e){}}
(function dropImported(){const pp=new Set(DATA.points.map(p=>p.page_id).filter(Boolean)),rr=new Set(DATA.replies.map(r=>r.page_id).filter(Boolean));
  const closed=new Set(DATA.points.filter(p=>p.status==="cleared"||p.status==="withdrawn").map(p=>p.point_id));
  local.points=local.points.filter(p=>!pp.has(p.page_id));local.replies=local.replies.filter(r=>!rr.has(r.page_id));
  local.clears=local.clears.filter(c=>!closed.has(c.point_id));
  local.decisions=(local.decisions||[]).filter(d=>{const j=JN[d.journal_id];return j&&PENDING.has(j.status)&&!(j.status==="awaiting second approval"&&sameName(j.approved_by,d.by))});
  saveLocal()})();
/* ---------- journal decisions ---------- */
function decisionOf(jid){return local.decisions.find(d=>d.journal_id===jid)}
function stale(d){const j=JN[d.journal_id];return !!(j&&j.page_hash&&d.lines_hash!==j.page_hash)}
function pendingJournals(){return Object.values(JN).filter(j=>PENDING.has(j.status))}
function canDecide(j){if(!PENDING.has(j.status))return "";if(!local.reviewer)return "Add your name on the Points tab first.";
  if(sameName(j.raised_by,local.reviewer))return "You raised this journal, so someone else approves it.";
  if(j.status==="awaiting second approval"&&sameName(j.approved_by,local.reviewer))return "You gave the first approval. A different person gives the second.";return ""}
function decideJournal(jid,decision,reason){const j=JN[jid];const why=canDecide(j);if(why){toast(why);return false}
  if(decision==="reject"&&!String(reason||"").trim()){toast("Give a reason for rejecting it.");return false}
  local.decisions=local.decisions.filter(d=>d.journal_id!==jid);
  local.decisions.push({page_id:uid(),journal_id:jid,decision,reason:String(reason||"").trim(),lines_hash:j.page_hash||"",status_seen:j.status,
    run:DATA.run,on:today(),by:local.reviewer});
  saveLocal();summary();render();toast((decision==="approve"?"Approval":"Rejection")+" of "+jid+" saved in this browser. Export your review to send it.");return true}
function decisionCard(j){if(!PENDING.has(j.status))return "";const d=decisionOf(j.journal_id);const why=canDecide(j);
  const need=j.status==="awaiting second approval"?"This journal is above materiality and needs a second approver.":j.status==="draft"?"":"This journal needs a reviewer's approval before it is in the statements.";
  if(j.status==="draft")return `<div class="card decide"><div>Draft: the preparer completes this year's amounts before it can be approved.</div></div>`;
  if(d)return `<div class="card decide ${d.decision}"><div><span class="pill ${d.decision==="approve"?"pass":"fail"}">${d.decision==="approve"?"You approved":"You rejected"}</span> on ${esc(d.on)} · not sent yet</div>
    ${d.reason?`<div>${esc(d.reason)}</div>`:""}${stale(d)?`<div class="pill fail">The journal changed after you decided. Decide again.</div>`:""}
    <div class="note-s">Export your review to send this to the preparer.</div><div class="row"><button class="mini" data-undecide="${esc(j.journal_id)}">Undo</button></div></div>`;
  return `<div class="card decide"><div>${need}</div>${why?`<div class="note-s">${esc(why)}</div>`:""}
    <div class="row"><button class="btn primary" data-approve="${esc(j.journal_id)}" ${why?"disabled":""}>Approve</button><button class="btn quiet" data-reject-open="${esc(j.journal_id)}" ${why?"disabled":""}>Reject</button></div>
    ${rejectOpen===j.journal_id?`<textarea id="rejtext" placeholder="Why is it rejected?" aria-label="Reason for rejecting"></textarea><div class="row"><button class="btn primary" data-reject-save="${esc(j.journal_id)}">Reject journal</button><button class="btn quiet" data-reject-cancel="1">Cancel</button></div>`:""}</div>`}
function nLocal(){return local.points.length+local.replies.length+local.clears.length+local.decisions.length}
function toast(msg){const t=document.createElement("div");t.className="toast";t.textContent=msg;document.body.appendChild(t);setTimeout(()=>t.remove(),3200)}
function allPoints(){
  const reg=DATA.points.map(p=>({...p,draft:false,replies:[...DATA.replies.filter(r=>r.point_id===p.point_id).sort((a,b)=>a.seq-b.seq),
    ...local.replies.filter(r=>r.point===p.point_id).map(r=>({...r,draft:true}))],clearing:local.clears.some(c=>c.point_id===p.point_id)}));
  const drafts=local.points.map(p=>({...p,point_id:"",status:"draft",draft:true,replies:local.replies.filter(r=>r.point===p.page_id).map(r=>({...r,draft:true}))}));
  return [...drafts,...reg]}
const isLive=p=>p.status==="open"||p.status==="responded"||p.status==="draft";

/* ---------- comparison with an earlier version ---------- */
const cmp=()=>base?DATA.compare[base]:null;
const vinfo=t=>DATA.versions.find(v=>v.tag===t)||{tag:t,label:"",date:""};
(function versions(){const s=$("#base");const vs=DATA.versions.slice(0,-1).reverse();
  if(!vs.length){$("#cmpwrap").hidden=true;return}
  s.innerHTML=vs.map((v,i)=>`<option value="${esc(v.tag)}">${esc(v.tag)} · ${esc(v.label||"run")} · ${esc(v.date)}${i===0?" (previous)":""}</option>`).join("");
  s.value=base||"";s.onchange=()=>{base=s.value;marks();summary();render()}})();

/* ---------- what the panels show for the selection ---------- */
const scopeKey=()=>scope?scope.k+":"+scope.id:null;
const S=()=>scope?DATA.scope[scopeKey()]||{figs:[],notes:[],checks:[],journals:[],docs:[]}:null;
function scopeLabel(){if(!scope)return "";if(scope.k==="note"){const n=NOTES[scope.id]||{};return `Note ${n.no||""} ${n.title||scope.id}`}return (F[scope.id]||{}).label||scope.id}
function inScope(){const s=S();if(!s)return null;return {figs:new Set(s.figs),notes:new Set(s.notes),checks:new Set(s.checks.map(i=>DATA.checks[i].check_id)),
  journals:new Set(s.journals),docs:new Set(s.docs),secs:new Set(s.notes.map(n=>"note-"+n))}}
function blockScope(id,z){const [sec,kind,fig]=String(id).split(":");return (fig&&z.figs.has(fig))||z.secs.has(sec)}
function pointIn(p,z){if(!z)return true;const a=p.anchor_id;switch(p.anchor_kind){
  case "fig":return z.figs.has(a);case "note":return z.notes.has(a);case "block":return blockScope(a,z);case "check":return z.checks.has(a);
  case "journal":return z.journals.has(a);case "doc":return z.docs.has(a);case "tb":return !!TB[a]&&z.docs.has(TB[a].doc_id);case "sl":return !!SL[a]&&z.docs.has(SL[a].doc_id);
  default:return false}}
const checksIn=()=>{const s=S();return s?s.checks.map(i=>DATA.checks[i]):DATA.checks};
const journalsIn=()=>{const s=S();return s?s.journals.map(j=>JN[j]).filter(Boolean):Object.values(JN)};
const docsIn=()=>{const s=S();return s?s.docs:Object.keys(DOCS).sort()};
function changesIn(){const c=cmp();if(!c)return null;const z=inScope();
  const st=c.structure||{};const keep=(xs,f)=>z?(xs||[]).filter(f):(xs||[]);
  return {moved:keep(c.moved,m=>z.figs.has(m.figure_id)),py_moved:keep(c.py_moved,m=>z.figs.has(m.figure_id)),
    text:keep(c.text,t=>(t.fig&&z.figs.has(t.fig))||z.secs.has(t.sec)),
    notes_added:keep(st.notes_added,n=>z.notes.has(n.nid)),notes_removed:keep(st.notes_removed,n=>z.notes.has(n.nid)),
    notes_renumbered:keep(st.notes_renumbered,n=>z.notes.has(n.nid)),lines_added:keep(st.lines_added,l=>z.figs.has(l.fig)),
    lines_removed:keep(st.lines_removed,l=>z.figs.has(l.fig)),note_refs_changed:keep(st.note_refs_changed,l=>z.figs.has(l.fig)),
    checks:keep(c.checks,x=>z.checks.has(x.check_id)),documents:keep(c.documents,d=>z.docs.has(d.doc_id)),
    journals:keep(c.journals,j=>z.journals.has(j.journal_id))}}
const nChanges=ch=>ch?ch.moved.length+ch.py_moved.length+ch.text.length+ch.notes_added.length+ch.notes_removed.length+ch.notes_renumbered.length
  +ch.lines_added.length+ch.lines_removed.length+ch.note_refs_changed.length+ch.checks.length+ch.documents.length+ch.journals.length:0;
const pointsIn=()=>{const z=inScope();return allPoints().filter(p=>pointIn(p,z))};

/* ---------- marks in the statements ---------- */
const flagged=new Set(DATA.checks.filter(c=>c.status==="fail"&&c.figure_id).map(c=>c.figure_id));
function marks(){
  $$(".doc .moved,.doc .txtchg,.doc .haspt").forEach(e=>e.classList.remove("moved","txtchg","haspt"));
  const c=cmp();
  if(c){const mv=new Set(c.moved.map(m=>m.figure_id));$$('.doc [data-fig][data-period="cy"]').forEach(e=>{if(mv.has(e.dataset.fig))e.classList.add("moved")});
    c.text.forEach(t=>{if(t.id&&t.kind!=="section_added"){const e=document.querySelector(`.doc [data-block="${CSS.escape(t.id)}"]`);if(e){e.classList.add("txtchg");e.title="Wording changed since "+base}}})}
  allPoints().filter(isLive).forEach(p=>{let els=[];
    if(p.anchor_kind==="fig")els=$$(`.doc [data-fig="${CSS.escape(p.anchor_id)}"]`);
    else if(p.anchor_kind==="block")els=$$(`.doc [data-block="${CSS.escape(p.anchor_id)}"]`);
    else if(p.anchor_kind==="note"){const h=document.querySelector(`#note-${CSS.escape(p.anchor_id)} [data-block]`);if(h)els=[h]}
    els.forEach(e=>e.classList.add("haspt"))})}
function sel(){
  $$(".doc .sel").forEach(e=>e.classList.remove("sel"));$$(".doc .nsel").forEach(e=>e.classList.remove("nsel"));
  if(!scope)return;
  if(scope.k==="fig")$$(`.doc [data-fig="${CSS.escape(scope.id)}"][data-period="${period}"]`).forEach(e=>e.classList.add("sel"));
  else{const n=document.getElementById("note-"+scope.id);if(n)n.classList.add("nsel");
    const no=(NOTES[scope.id]||{}).no;$$(`.doc td.noteref[data-note-ref="${CSS.escape(String(no))}"]`).forEach(e=>e.classList.add("sel"))}}
function goDoc(sel_){const e=document.querySelector(sel_);if(e){e.scrollIntoView({block:"center",behavior:"smooth"});e.classList.remove("flash");void e.offsetWidth;e.classList.add("flash")}}

/* ---------- selection ---------- */
function selectFig(id,per){period=per||"cy";path=[{t:"fig",id}];scope={k:"fig",id};setTab("trace");sel()}
function selectNote(nid){if(!NOTES[nid])return;path=[{t:"note",id:nid}];scope={k:"note",id:nid};setTab("trace");sel()}
function clearScope(){scope=null;path=[];sel();render()}
function setTab(t){tab=t;$$(".tabs button").forEach(b=>b.setAttribute("aria-selected",b.dataset.tab===t));render()}
$$(".tabs button").forEach(b=>b.onclick=()=>setTab(b.dataset.tab));
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!form&&scope&&!/TEXTAREA|INPUT|SELECT/.test(document.activeElement.tagName))clearScope()});
$$(".doc [data-fig]").forEach(el=>{
  if(flagged.has(el.dataset.fig))el.classList.add("flag");
  el.tabIndex=0;el.setAttribute("role","button");
  const go=e=>{e.stopPropagation();selectFig(el.dataset.fig,el.dataset.period)};
  el.addEventListener("click",go);el.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();go(e)}})});
$$(".doc td.noteref").forEach(el=>{const nid=DATA.note_by_no[el.dataset.noteRef];if(!nid)return;
  el.tabIndex=0;el.setAttribute("role","button");el.title="Show how this ties to note "+el.dataset.noteRef;
  const go=e=>{e.stopPropagation();selectNote(nid)};el.addEventListener("click",go);
  el.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();go(e)}})});
// note headings: which statement lines refer to the note
Object.entries(NOTES).forEach(([nid,n])=>{const div=document.getElementById("note-"+nid);if(!div)return;const h=div.querySelector("h3");if(!h)return;
  const refs=[...new Set([...n.lines.filter(l=>F[l]&&DATA.line_note[l]===nid),...Object.keys(DATA.line_note).filter(l=>DATA.line_note[l]===nid)])];
  const bar=document.createElement("div");bar.className="refby";
  bar.innerHTML=(refs.length?`<span>Referenced by</span>${refs.map(l=>`<button type="button" data-l="${esc(l)}">${esc(F[l].label)}</button>`).join("")}`:"")+
    `<button type="button" data-tie="1">Tie-out</button>`;
  h.after(bar);bar.querySelectorAll("[data-l]").forEach(b=>b.onclick=()=>{selectFig(b.dataset.l,"cy");goDoc(`.doc [data-fig="${CSS.escape(b.dataset.l)}"][data-period="cy"]`)});
  bar.querySelector("[data-tie]").onclick=()=>selectNote(nid)});
// wording: hover to raise a point, click a changed block to see what changed
(function blocks(){const doc=$("#doc"),btn=$("#cbtn");let cur=null;
  doc.addEventListener("mouseover",e=>{const b=e.target.closest("[data-block]");if(!b||b===cur||!doc.contains(b))return;cur=b;
    const r=b.getBoundingClientRect(),d=doc.getBoundingClientRect();btn.style.top=(r.top-d.top+doc.scrollTop+2)+"px";btn.hidden=false});
  doc.addEventListener("mouseleave",()=>{btn.hidden=true;cur=null});
  btn.onclick=e=>{e.stopPropagation();if(!cur)return;const id=cur.dataset.block,sec=id.split(":")[0];
    openForm({kind:"block",id,label:(DATA.sections[sec]||sec)+": "+cur.textContent.trim().replace(/\s+/g," ").slice(0,90)})};
  doc.addEventListener("click",e=>{if(e.target.closest("[data-fig],td.noteref,.refby,.cbtn"))return;const b=e.target.closest("[data-block].txtchg");
    if(b){focusBlock=b.dataset.block;setTab("changes")}})})();

/* ---------- summary pills ---------- */
function summary(){const c={pass:0,fail:0,pending:0,explained:0};DATA.checks.forEach(x=>c[x.status]=(c[x.status]||0)+1);
  const all=cmp();const live=allPoints().filter(isLive).length;
  $("#summary").innerHTML=`<span class="pill pass">${c.pass} pass</span><span class="pill fail">${c.fail} fail</span><span class="pill pending">${c.pending} pending</span><span class="pill explained">${c.explained} explained</span>`
   +(all?`<span class="pill chg">${all.moved.length} figures moved, ${all.text.length+["notes_added","notes_removed","notes_renumbered"].reduce((n,k)=>n+((all.structure||{})[k]||[]).length,0)} wording and note changes since ${esc(base)}</span>`:"")
   +`<span class="pill open">${live} review point${live===1?"":"s"} open</span>`
   +(()=>{const pj=pendingJournals().filter(j=>j.status!=="draft");const dn=pj.filter(j=>decisionOf(j.journal_id)).length;
     return pj.length?`<button class="pill pending jbtn" id="jneed" type="button">${pj.length} journal${pj.length===1?"":"s"} need${pj.length===1?"s":""} approval${dn?` · ${dn} decided here`:""}</button>`:""})();
  const jn=$("#jneed");if(jn)jn.onclick=()=>{jfilter="needs";setTab("journals")};
  const n=nLocal();$("#export").textContent=n?`Export review (${n})`:"Export review"}

/* ---------- shared pieces ---------- */
function docCard(id,ver,ref){const fam=DOCS[id];if(!fam)return "";const vs=fam.versions;
  return `<div class="card"><div class="row"><span><b class="mono">${esc(id)}</b> ${esc(fam.family)}</span><button class="mini" data-pt='${node({kind:"doc",id,label:id+" "+fam.family})}'>Raise point</button></div>${ref?`<div class="mono">${esc(ver)} · ${esc(ref)}</div>`:""}
  <div class="mono" style="font-size:.75rem;color:var(--muted)">${esc((vs.find(v=>v.version===ver)||vs[vs.length-1]).file)}</div>
  ${vs.map(v=>`<div><span class="pill ${v.status==="current"?"pass":v.status==="rejected"?"fail":""}">${esc(v.version)} ${esc(v.status)}</span> <span class="note-s">received ${esc(v.received)}${v.reason?" · "+esc(v.reason):""}</span></div>`).join("")}</div>`}
const KIND={figure:"Made up of",figure_neg:"Made up of",tb:"Trial balance accounts",journal:"Journals",schedule:"Schedule rows",note:"Note disclosure",note_tie:"Agrees to the note",recon:"Reconciling differences"};
const noteOf=fid=>{const f=F[fid];return f&&f.statement.startsWith("note.")?f.statement.slice(5):null};
function child(l){const k=l.child_kind;
  if(k==="figure"||k==="figure_neg"||k==="note"||k==="note_tie"){const f=F[l.child_id];const nid=noteOf(l.child_id);
    return {label:f?f.label:l.child_id,sub:(nid?"Note "+((NOTES[nid]||{}).no||"")+" "+((NOTES[nid]||{}).title||""):(f?f.kind.replace(/_/g," "):""))+" · open",node:{t:"fig",id:l.child_id}}}
  if(k==="tb"){const t=TB[l.child_id];if(!t)return {label:l.child_id,sub:"TB line",node:null};return {label:`${t.entity} ${t.account} ${t.account_name}`,sub:`${t.doc_id} ${t.version} · ${t.src_ref}`,node:{t:"tb",id:l.child_id}}}
  if(k==="schedule"){const s=SL[l.child_id];if(!s)return {label:l.child_id,sub:"schedule row",node:null};return {label:s.description,sub:`${s.category} · ${s.entity} · ${s.doc_id} ${s.version} · ${s.src_ref}`,node:{t:"sl",id:l.child_id}}}
  if(k==="journal"){const j=JL[l.child_id];if(!j)return {label:l.child_id,sub:"journal",node:null};return {label:`${j.journal_id} ${j.entity} ${j.account}`,sub:`${String(j.type).replace("_"," ")} · ${j.reason}`,node:{t:"jn",id:j.journal_id}}}
  if(k==="recon"){const r=REC[l.child_id]||{};return {label:"Unreconciled difference",sub:`${r.entity||""} · schedule vs TB`,node:null}}
  return {label:l.child_id,sub:k,node:null}}
function nodeLabel(n){if(n.t==="fig")return (F[n.id]||{}).label||n.id;if(n.t==="note")return "Note "+((NOTES[n.id]||{}).no||"")+" "+((NOTES[n.id]||{}).title||n.id);
  if(n.t==="tb")return TB[n.id]?TB[n.id].account+" "+TB[n.id].account_name:n.id;if(n.t==="sl")return SL[n.id]?SL[n.id].description:n.id;return n.id}
const drill=(nd,label,amt,sub)=>`<button class="drill" data-node='${nd?node(nd):"null"}'><span>${esc(label)}</span><span class="amt">${amt}</span>${sub!==undefined?`<span class="sub">${sub}</span>`:""}</button>`;
const chkList=cs=>cs.length?`<div class="chk">${cs.map(c=>`<span class="pill ${c.status}">${c.status}</span><div class="${c.figure_id?"chkrow":""}" data-fig-go="${esc(c.figure_id)}"><b>${esc(c.area)}</b> · ${esc(c.description)}<div class="d">${esc(c.detail)}</div></div><button class="mini" data-pt='${node({kind:"check",id:c.check_id,label:c.area+": "+c.description})}'>Raise point</button>`).join("")}</div>`:"<p class='empty'>No checks.</p>";
const ptBtn=(kind,id,label,extra)=>`<button class="btn quiet" data-pt='${node({kind,id,label,...(extra||{})})}'>Raise a point on this</button>`;
const tok=t=>esc(t).replace(/\{fig:([^}]+)\}/g,(m,id)=>`<span class="tok" title="${esc((F[id]||{}).label||id)}">${F[id]?fmt(F[id].cy):"[figure]"}</span>`);
const diffHtml=d=>d.map(([o,t])=>o==="="?tok(t):o==="-"?`<del>${tok(t)}</del>`:`<ins>${tok(t)}</ins>`).join("");
function pointsMini(z){const ps=allPoints().filter(p=>pointIn(p,z));if(!ps.length)return "";
  return `<div><h5>Review points here · ${ps.filter(isLive).length} open</h5><div class="grp">${ps.map(pointCard).join("")}</div></div>`}

/* ---------- Trace ---------- */
function tieRows(nid){const ts=DATA.ties[nid]||[];if(!ts.length)return "<p class='empty'>No statement line refers to this note.</p>";
  const chip=id=>`<button class="mini" style="color:var(--accent)" data-node='${node({t:"fig",id})}'>${esc((F[id]||{}).label||id)}</button>`;
  return `<div class="grp">${ts.map(t=>{
    const amt=period==="py"?t.py:t.cy,tgt=period==="py"?t.target_py:t.target_cy,d=tgt===null||tgt===undefined?null:Math.round(amt-tgt);
    const st=t.check.status||(d===0?"pass":d===null?"pending":"fail");
    return `<div class="card tie"><div class="tierow"><span class="row">${t.lines.map(chip).join(" + ")}</span><span class="mono">${fmt(amt)}</span></div>
      <div class="tierow"><span class="row"><span class="note-s">agrees to</span> ${t.target?chip(t.target):"<i>nothing in the note</i>"}</span><span class="mono">${tgt===null||tgt===undefined?"":fmt(tgt)}</span></div>
      <div class="row"><span class="pill ${esc(st)}">${d===null?esc(st):d===0?"ties":"differs by "+fmt(d)}</span>${t.check.detail?`<span class="note-s">${esc(t.check.detail)}</span>`:""}</div></div>`}).join("")}</div>`}
function trace(){
  if(!path.length)return `<p class="empty">Click any number in the statements to see what it is made of, the source documents and how it changed, and to narrow every tab to that number. Click a note number to see how the statements tie to the note.</p>`;
  const n=path[path.length-1];const z=inScope();
  let h=`<div class="crumbs">${path.map((p,i)=>i===path.length-1?`<span class="here">${esc(nodeLabel(p))}</span>`:`<button data-i="${i}">${esc(nodeLabel(p))}</button><span class="sep">›</span>`).join("")}</div>`;
  if(n.t==="note"){const nt=NOTES[n.id]||{};
    h+=`<div><h5>Note ${esc(nt.no)} tie-out · ${period==="py"?"prior year":"current year"}</h5><div style="font-size:1.1rem;font-weight:600">${esc(nt.title)}</div></div>
    <div class="row"><button class="btn quiet" data-go-note="${esc(n.id)}">Go to note ${esc(nt.no)}</button>${ptBtn("note",n.id,"Note "+nt.no+" "+nt.title)}</div>
    <div><h5>How the statements tie to the note</h5>${tieRows(n.id)}</div>`;
    const nf=nt.figs.filter(f=>F[f]&&!/^note_movement/.test(F[f].kind)),mv=nt.figs.filter(f=>F[f]&&/^note_movement/.test(F[f].kind));
    if(nf.length)h+=`<div class="grp"><h5>Note figures</h5>${nf.map(f=>drill({t:"fig",id:f},F[f].label,fmt(F[f][period]),esc(F[f].kind.replace(/_/g," "))+" · open")).join("")}</div>`;
    if(mv.length)h+=`<div class="grp"><h5>Movement in carrying amount (current year)</h5>${mv.map(f=>drill({t:"fig",id:f},F[f].label,fmt(F[f].cy))).join("")}</div>`;
    const cs=checksIn();h+=`<div><h5>Checks on this note · ${cs.length}</h5>${chkList(cs)}</div>`+pointsMini(z);
    return h}
  if(n.t==="fig"){const f=F[n.id];if(!f)return h+"<p>Not found</p>";const c=cmp();const was=c&&c.base_cy?c.base_cy[n.id]:undefined;
    h+=`<div><h5>${esc(f.kind.replace(/_/g," "))} · ${period==="cy"?"current year":"prior year"}</h5><div class="big">${fmt(f[period])}</div>
    <div class="note-s">PY ${fmt(f.py)}${was!==undefined&&Math.round(was)!==Math.round(f.cy)?` · <span class="pill chg">was ${fmt(was)} in ${esc(base)}</span>`:c&&was===undefined?` · <span class="pill chg">new since ${esc(base)}</span>`:""}</div></div>
    <div class="row">${ptBtn("fig",n.id,f.label,{period,value:f[period]})}</div>`;
    if(period==="py")h+=`<div class="card"><div>Prior year figure from ${esc(DATA.py_source)}. ${f.has_py?"":"<b>No prior year figure loaded.</b>"}</div></div>`;
    const ln=DATA.line_note[n.id];if(ln&&NOTES[ln]){const t=(DATA.ties[ln]||[]).find(t=>t.lines.includes(n.id));
      h+=`<div class="card"><div class="row"><span>Refers to <b>note ${esc(NOTES[ln].no)}</b> ${esc(NOTES[ln].title)}</span>${t?`<span class="pill ${esc(t.check.status||"")}">${t.check.status==="pass"?"ties":esc(t.check.status||"")}</span>`:""}<button class="mini" style="color:var(--accent)" data-note="${esc(ln)}">Tie-out</button></div>${t&&t.check.detail?`<div class="note-s">${esc(t.check.detail)}</div>`:""}</div>`}
    const ls=(K[n.id]||[]);const groups={};ls.forEach(l=>{
      if(l.child_kind==="note"){const nid=noteOf(l.child_id);const g="Note "+((NOTES[nid]||{}).no||"")+" "+((NOTES[nid]||{}).title||"");
        if(groups[g])return;groups[g]=(K[l.child_id]||[]);return}
      const g=KIND[l.child_kind]||l.child_kind;(groups[g]=groups[g]||[]).push(l)});
    for(const [g,items] of Object.entries(groups)){const tot=items.reduce((s,l)=>s+l.amount,0);
      h+=`<div class="grp"><h5>${esc(g)} · ${fmt(tot)}</h5>${items.map(l=>{const ch=child(l);return drill(ch.node,ch.label,fmt(l.amount),esc(ch.sub))}).join("")}</div>`}
    const cs=checksIn();h+=`<div><h5>Checks on this figure · ${cs.length}</h5>${chkList(cs)}</div>`;
    const rs=Object.values(REC).filter(r=>(NOTES[r.note_id]||{figs:[]}).figs.includes(n.id)||(NOTES[r.note_id]||{lines:[]}).lines.includes(n.id));
    if(rs.length)h+=`<div><h5>Reconciliations</h5><table class="t"><tr><th>Entity</th><th class="n">TB</th><th class="n">Schedule</th><th class="n">Diff</th><th></th></tr>${rs.map(r=>`<tr><td>${esc(r.entity)} <span class="mono">${esc(r.doc_ref)}</span></td><td class="n">${fmt(r.tb_balance)}</td><td class="n">${fmt(r.schedule_total)}</td><td class="n">${fmt(r.difference)}</td><td><span class="pill ${esc(r.status)}">${esc(r.status)}</span></td></tr>`).join("")}</table></div>`;
    const ch=c&&c.moved.find(m=>m.figure_id===n.id);
    if(ch)h+=`<div><h5>What changed since ${esc(base)}</h5><table class="t">${ch.causes.map(x=>`<tr><td>${esc(x.source)}</td><td class="n">${fmt(x.change)}</td></tr>`).join("")||"<tr><td>Derived from other figures</td></tr>"}</table></div>`;
    const ds=S()?S().docs:[];if(ds.length)h+=`<div><h5>Source documents behind this number</h5><div class="grp">${ds.map(d=>docCard(d,DOCS[d].current,"")).join("")}</div></div>`;
    h+=pointsMini(z)}
  if(n.t==="tb"){const t=TB[n.id];h+=`<div><h5>Trial balance line</h5><div class="big">${fmt(t.balance)}</div><div class="note-s">Debit positive, as in the client's TB</div></div><div class="row">${ptBtn("tb",n.id,t.entity+" "+t.account+" "+t.account_name)}</div><div><h5>Source document</h5>${docCard(t.doc_id,t.version,t.src_ref)}</div>`;
    const hs=DATA.tb_history[t.entity+"|"+t.account];
    if(hs)h+=`<div><h5>This account in every TB version</h5><table class="t">${hs.map(x=>`<tr><td class="mono">${esc(x.doc_id)} ${esc(x.version)}</td><td>${esc(x.status)}</td><td class="n">${fmt(x.balance)}</td></tr>`).join("")}</table></div>`}
  if(n.t==="sl"){const s=SL[n.id];h+=`<div><h5>Schedule row</h5><div class="big">${fmt(s.amount)}</div><div>${esc(s.description)} · ${esc(s.category)}</div></div><div class="row">${ptBtn("sl",n.id,s.description)}</div><div><h5>Source document</h5>${docCard(s.doc_id,s.version,s.src_ref)}</div>`}
  if(n.t==="jn"){const j=JN[n.id];if(!j)return h+"<p>Journal not in the register.</p>";
    h+=`<div><h5>${esc(j.journal_type.replace("_"," "))} journal</h5><div class="big">${esc(j.journal_id)}</div><div>${esc(j.reason)}</div></div><div class="row">${ptBtn("journal",j.journal_id,j.journal_id+" "+j.reason)}</div>
    <div class="card"><div>Status <span class="pill ${j.status==="approved"||j.status==="reported"?"pass":"pending"}">${esc(j.status)}</span></div><div>Raised by ${esc(j.raised_by)} on ${esc(j.raised_on)}</div><div>Approved by ${esc(j.approved_by||"-")}${j.second_approver?" and "+esc(j.second_approver):""} ${esc(j.approved_on||"")}</div>${j.journal_type==="correcting"?`<div>Reported to client: ${esc(j.reported_to_client||"not yet")}</div>`:""}</div>${decisionCard(j)}
    <div><h5>Lines</h5><table class="t"><tr><th>Entity</th><th>Account</th><th class="n">Debit</th><th class="n">Credit</th></tr>${j.lines.map(l=>`<tr><td>${esc(l.entity)}</td><td>${esc(l.account)} ${esc(l.name||"")}</td><td class="n">${l.amount>0?fmt(l.amount):""}</td><td class="n">${l.amount<0?fmt(-l.amount):""}</td></tr>`).join("")}</table></div>
    ${DOCS[j.evidence]?`<div><h5>Evidence</h5>${docCard(j.evidence,DOCS[j.evidence].current,"")}</div>`:`<div class="card">Evidence: ${esc(j.evidence)}</div>`}`;
    const hits=Object.entries(K).filter(([fid,ls])=>F[fid]&&F[fid].kind==="statement_line"&&ls.some(l=>l.child_kind==="journal"&&(JL[l.child_id]||{}).journal_id===j.journal_id)).map(([fid])=>fid);
    if(hits.length)h+=`<div class="grp"><h5>Statement lines this journal changes</h5>${hits.map(f=>drill({t:"fig",id:f},F[f].label,fmt(F[f].cy))).join("")}</div>`}
  return h}

/* ---------- Checks ---------- */
function checks(){const order={fail:0,pending:1,explained:2,pass:3};const cs=[...checksIn()].sort((a,b)=>(order[a.status]??4)-(order[b.status]??4)||a.area.localeCompare(b.area));
  const so=DATA.signoffs||[];const c=cmp();const was=c?Object.fromEntries((c.checks||[]).map(x=>[x.check_id,x])):{};
  return `${scope?"":`<div><h5>Sign-offs</h5>${so.length?`<table class="t">${so.map(s=>`<tr><td class="mono">${esc(s.section)}</td><td>${esc(s.by)} ${esc(s.on)} (${esc(s.run.split("_")[0])})</td><td><span class="pill ${s.fingerprint?"pass":"fail"}">${s.fingerprint?"current":"cleared: changed since"}</span></td></tr>`).join("")}</table>`:"<p class='empty'>No sign-offs yet.</p>"}</div>`}
  <div class="chk">${cs.map(x=>`<span class="pill ${x.status}">${x.status}</span><div class="${x.figure_id?"chkrow":""}" data-fig-go="${esc(x.figure_id)}"><b>${esc(x.area)}</b> · ${esc(x.description)}${was[x.check_id]?` <span class="pill chg">${was[x.check_id].old?"was "+esc(was[x.check_id].old):"new"} in ${esc(base)}</span>`:""}<div class="d">${esc(x.detail)}</div></div><button class="mini" data-pt='${node({kind:"check",id:x.check_id,label:x.area+": "+x.description})}'>Raise point</button>`).join("")||"<p class='empty'>No checks here.</p>"}</div>`}

/* ---------- Changes ---------- */
function changes(){const c=cmp();
  if(!c)return DATA.versions.length<2?`<p class="empty">This is the first version. Changes appear from the next run.</p>`:`<p class="empty">Pick a version to compare with.</p>`;
  const ch=changesIn();const v=vinfo(base);
  let h=`<div class="card"><div>Comparing <b>${esc(base)}</b> (${esc(v.label||"run")}, ${esc(v.date)}) with <b>${esc(DATA.tag)}</b>. Pick another version in <i>Compare to</i> above.</div></div>`;
  const sec=(title,items,body)=>items.length?`<div><h5>${esc(title)} · ${items.length}</h5>${body}</div>`:"";
  h+=sec("Figures that moved",ch.moved,`<div class="grp">${ch.moved.map(m=>drill({t:"fig",id:m.figure_id},m.label,fmt(m.old)+" → "+fmt(m.new),esc(m.figure_id)+" · "+(m.causes.map(x=>esc(x.source)+" "+fmt(x.change)).join("; ")||"derived"))).join("")}</div>`);
  const tx=ch.text;const nw=tx.length+ch.notes_added.length+ch.notes_removed.length+ch.notes_renumbered.length;
  if(nw||!c.text_available)h+=`<div><h5>Wording and notes · ${nw}</h5>${c.text_available?"":"<p class='empty'>The earlier version's statements weren't saved, so wording can't be compared.</p>"}`
    +[...ch.notes_added.map(n=>`<div class="card"><span><span class="pill chg">note added</span> Note ${esc(n.no)} ${esc(n.title)}</span></div>`),
      ...ch.notes_removed.map(n=>`<div class="card"><span><span class="pill fail">note removed</span> Note ${esc(n.no)} ${esc(n.title)}</span></div>`),
      ...ch.notes_renumbered.map(n=>`<div class="card"><span><span class="pill chg">renumbered</span> ${esc(n.title)}: note ${esc(n.old)} is now note ${esc(n.new)}</span></div>`),
      ...tx.map((t,i)=>{const k={changed:"changed",added:"added",removed:"removed",section_added:"new section",section_removed:"section removed"}[t.kind]||t.kind;
        const body=t.kind==="changed"?`<div class="diff">${diffHtml(t.diff)}</div>`:t.kind==="added"?`<div class="diff"><ins>${tok(t.new)}</ins></div>`:t.kind==="removed"?`<div class="diff"><del>${tok(t.old)}</del></div>`:`<div class="note-s">${t.blocks} paragraphs and rows</div>`;
        return `<div class="card${t.id&&t.id===focusBlock?" hl":""}" ${t.id?`data-blk="${esc(t.id)}"`:""}><div class="row"><span class="pill ${t.kind.includes("removed")?"fail":"chg"}">${k}</span><b>${esc(t.sec_title)}</b>${t.id?`<button class="mini" style="color:var(--accent)" data-go-block="${esc(t.id)}">Show</button>`:""}</div>${body}</div>`})].join("")
    +(c.text_available&&!tx.length&&!ch.notes_added.length&&!ch.notes_removed.length&&!ch.notes_renumbered.length?"<p class='empty'>No wording changed here.</p>":"")+`</div>`;
  const lines=[...ch.lines_added.map(l=>["added",l.label,""]),...ch.lines_removed.map(l=>["removed",l.label,""]),...ch.note_refs_changed.map(l=>["note ref",l.label,`note ${l.old||"none"} → ${l.new||"none"}`])];
  h+=sec("Statement lines",lines,`<table class="t">${lines.map(l=>`<tr><td><span class="pill chg">${esc(l[0])}</span></td><td>${esc(l[1])}</td><td>${esc(l[2])}</td></tr>`).join("")}</table>`);
  h+=sec("Prior year comparatives that changed",ch.py_moved,`<p class="note-s">Last year's figures are meant to be fixed: check why these changed.</p><div class="grp">${ch.py_moved.map(m=>drill({t:"fig",id:m.figure_id},m.label,fmt(m.old)+" → "+fmt(m.new),esc(m.figure_id))).join("")}</div>`);
  h+=sec("Checks whose status changed",ch.checks,`<table class="t">${ch.checks.map(x=>`<tr><td>${esc(x.area)}: ${esc(x.description)}</td><td><span class="pill ${esc(x.old)}">${esc(x.old||"new")}</span> → <span class="pill ${esc(x.new)}">${esc(x.new||"gone")}</span></td></tr>`).join("")}</table>`);
  h+=sec("New or changed documents",ch.documents,`<table class="t">${ch.documents.map(d=>`<tr><td class="mono">${esc(d.doc_id)} ${esc(d.version)}</td><td>${esc(d.family)}</td><td><span class="pill ${d.status==="current"?"pass":d.status==="rejected"?"fail":""}">${esc(d.status)}</span></td></tr>`).join("")}</table>`);
  h+=sec("New or changed journals",ch.journals,`<div class="grp">${ch.journals.map(j=>drill({t:"jn",id:j.journal_id},j.journal_id+" "+j.reason,esc(j.status))).join("")}</div>`);
  if(!nChanges(ch))h+=`<p class="empty">Nothing changed ${scope?"for "+esc(scopeLabel()):""} since ${esc(base)}.</p>`;
  return h}

/* ---------- Journals and documents ---------- */
function journals(){const types=["all","needs","correcting","client_late","presentation","elimination"];
  const js=journalsIn().filter(j=>jfilter==="all"||(jfilter==="needs"?PENDING.has(j.status):j.journal_type===jfilter));
  const pj=pendingJournals().filter(j=>j.status!=="draft");
  const intro=pj.length?`<div class="card decide"><div><b>${pj.length} journal${pj.length===1?"":"s"} need${pj.length===1?"s":""} approval.</b> Open a journal to check its lines and evidence, then approve or reject it here. Your decisions stay in this browser until you export your review; the preparer loads the file and the next run includes the approved journals. You can also tell Claude in the chat which journals you approve.</div>
    ${local.reviewer?`<div class="note-s">Deciding as ${esc(local.reviewer)}.</div>`:`<div class="row"><label for="jname" class="note-s">Your name</label><input type="text" id="jname" placeholder="Reviewer's name"></div>`}</div>`:"";
  const tag=j=>{const d=decisionOf(j.journal_id);return d?` · <span class="pill ${d.decision==="approve"?"pass":"fail"}">you ${d.decision==="approve"?"approved":"rejected"}</span>`:""};
  return `${intro}<div class="filter">${types.map(t=>`<button data-jf="${t}" aria-pressed="${t===jfilter}">${t==="needs"?"needs approval":t.replace("_"," ")}</button>`).join("")}</div>
  <div class="grp">${js.map(j=>drill({t:"jn",id:j.journal_id},j.journal_id+" "+j.reason,fmt(j.total),esc(j.journal_type.replace("_"," "))+" · "+esc(j.status)+(j.approved_by?" · approved by "+esc(j.approved_by):"")+tag(j))).join("")||"<p class='empty'>No journals here.</p>"}</div>`}
function docsTab(){const ds=docsIn();return `<div class="grp">${ds.map(id=>docCard(id,DOCS[id].current,"")).join("")||"<p class='empty'>No documents here.</p>"}</div>`}

/* ---------- Review points ---------- */
function anchorBtn(p){const a=p.anchor_id;let nd=null;
  if(p.anchor_kind==="fig"&&F[a])nd={t:"fig",id:a};else if(p.anchor_kind==="note"&&NOTES[a])nd={t:"note",id:a};
  else if(p.anchor_kind==="journal"&&JN[a])nd={t:"jn",id:a};else if(p.anchor_kind==="tb"&&TB[a])nd={t:"tb",id:a};else if(p.anchor_kind==="sl"&&SL[a])nd={t:"sl",id:a};
  const label=esc(p.anchor_label||a||"General");
  if(nd)return `<button class="mini" style="color:var(--accent)" data-node='${node(nd)}'>${label}</button>`;
  if(p.anchor_kind==="block")return `<button class="mini" style="color:var(--accent)" data-go-block="${esc(a)}">${label}</button>`;
  return `<span class="note-s">${label}</span>`}
function pointCard(p){const key=p.point_id||p.page_id;let moved="";
  if(p.anchor_kind==="fig"&&F[p.anchor_id]&&p.anchor_value!==""&&p.anchor_value!==undefined){const now=F[p.anchor_id][p.period||"cy"];if(Math.round(Number(p.anchor_value))!==Math.round(now))moved=`<div><span class="pill chg">was ${fmt(p.anchor_value)} when raised, now ${fmt(now)}</span></div>`}
  const st=p.clearing?"cleared on export":p.status;
  return `<div class="card"><div class="row"><span class="pill ${esc(p.clearing?"cleared":p.status)}">${esc(st)}</span><b class="mono">${esc(p.point_id||"draft")}</b>${anchorBtn(p)}</div>
   <div class="note-s">${esc(p.raised_by||local.reviewer||"")} · ${esc(p.raised_on||"")}${p.run?" · "+esc(String(p.run).split("_")[0]):""}${p.action_ref?" · resolved by "+esc(p.action_ref):""}</div>${moved}
   <div>${esc(p.text)}</div>
   ${p.replies.length?`<div class="thread">${p.replies.map(r=>`<div><div class="who">${esc(r.by||local.reviewer)} · ${esc(String(r.on||"").slice(0,10))}${r.draft?" · <span class='pill draft'>draft</span>":""}</div>${esc(r.text)}</div>`).join("")}</div>`:""}
   ${replyTo===key?`<textarea id="replytext" aria-label="Reply"></textarea><div class="row"><button class="btn primary" data-reply-save="${esc(key)}">Save reply</button><button class="btn quiet" data-reply-cancel="1">Cancel</button></div>`:
   `<div class="row">${p.status!=="cleared"&&p.status!=="withdrawn"?`<button class="mini" data-reply="${esc(key)}">Reply</button>`:""}${!p.draft&&(p.status==="open"||p.status==="responded")&&!p.clearing?`<button class="mini" data-clear="${esc(p.point_id)}">Clear</button>`:""}${p.clearing?`<button class="mini" data-unclear="${esc(p.point_id)}">Undo clear</button>`:""}${p.draft?`<button class="mini" data-del="${esc(p.page_id)}">Delete draft</button>`:""}</div>`}</div>`}
function pointsTab(){const ps=pointsIn().filter(p=>pfilter==="all"||isLive(p));
  const n=nLocal();
  return `<div class="card"><div class="row"><label for="rname" class="note-s">Your name</label><input type="text" id="rname" value="${esc(local.reviewer)}" placeholder="Reviewer's name"></div>
   <div class="note-s">Points you raise and journals you approve or reject here stay in this browser until you export them. Export, then give the file to the preparer, who loads it with <span class="mono">points import</span>; their answers and the journals' new status show here after the next rebuild.</div>
   <div class="row"><button class="btn" data-pt='${node({kind:"general",id:"",label:"General"})}'>Raise a general point</button><button class="btn primary" data-export="1" ${n?"":"disabled"}>Export ${n} change${n===1?"":"s"}</button></div></div>
   <div class="filter"><button data-pf="live" aria-pressed="${pfilter==="live"}">open</button><button data-pf="all" aria-pressed="${pfilter==="all"}">all</button></div>
   <div class="grp">${ps.map(pointCard).join("")||`<p class="empty">No review points${scope?" here":""}.</p>`}</div>`}
function openForm(a){form={kind:a.kind,id:a.id||"",label:a.label||"",period:a.period||(a.kind==="fig"?period:""),value:a.value};render();
  const t=$("#pttext");if(t)t.focus()}
function formHtml(){if(!form)return "";
  return `<div class="card form"><h5>Raise a review point</h5><div><b>${esc(form.label||"General")}</b>${form.kind==="fig"?` <span class="mono">${fmt(form.value)}</span>`:""}</div>
   ${local.reviewer?"":`<input type="text" id="ptname" placeholder="Your name" aria-label="Your name">`}
   <textarea id="pttext" placeholder="What needs answering or fixing?" aria-label="Review point"></textarea>
   <div class="row"><button class="btn primary" id="ptsave">Save point</button><button class="btn quiet" id="ptcancel">Cancel</button></div></div>`}
function savePoint(){const t=($("#pttext")||{}).value||"";const nm=$("#ptname");if(nm&&nm.value.trim()){local.reviewer=nm.value.trim()}
  if(!local.reviewer){toast("Add your name first: points are recorded as yours.");return}
  if(!t.trim()){toast("Write the point first.");return}
  local.points.push({page_id:uid(),anchor_kind:form.kind,anchor_id:form.id,anchor_label:form.label,period:form.period||"",anchor_value:form.value===undefined?"":form.value,
    run:DATA.run,text:t.trim(),raised_on:today(),raised_by:local.reviewer});
  saveLocal();form=null;marks();summary();render();toast("Saved in this browser. Export review points to send it.")}
async function exportPoints(){const n=nLocal();if(!n){toast("Nothing new to export.");return}
  const st=local.decisions.filter(stale);if(st.length){toast(st.map(d=>d.journal_id).join(", ")+" changed after you decided. Decide again before exporting.");setTab("journals");return}
  if(!local.reviewer){toast("Add your name on the Points tab first.");setTab("points");return}
  const by=local.reviewer;
  const out={format:"fs-review-points",version:2,engagement:DATA.client,engagement_key:DATA.key,run:DATA.run,exported_on:new Date().toISOString(),reviewer:by,
    points:local.points.map(p=>({...p,raised_by:p.raised_by||by})),replies:local.replies.map(r=>({...r,by:r.by||by})),clears:local.clears.map(c=>({...c,by:c.by||by})),
    journals:local.decisions.map(d=>({...d,by:d.by||by}))};
  const name=`review_${DATA.client.replace(/[^A-Za-z0-9]+/g,"_")}_${new Date().toISOString().slice(0,16).replace(/[-:T]/g,"")}.json`;
  const text=JSON.stringify(out,null,1);
  try{if(window.showSaveFilePicker){const h=await showSaveFilePicker({suggestedName:name,types:[{description:"Review points",accept:{"application/json":[".json"]}}]});
      const w=await h.createWritable();await w.write(text);await w.close();toast("Saved "+h.name+". Give it to the preparer (or upload it to Claude) to load with points import.");return}}
  catch(e){if(e&&e.name==="AbortError")return}
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type:"application/json"}));a.download=name;document.body.appendChild(a);a.click();
  setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500);toast("Downloaded "+name+". Give it to the preparer (or upload it to Claude) to load with points import.")}
$("#export").onclick=exportPoints;

/* ---------- render ---------- */
function scopebar(){const b=$("#scopebar");
  if(!scope){b.className="scopebar";b.innerHTML=`<span>Whole engagement.</span><span>Click a number or a note reference to narrow every tab to it.</span>`;return}
  const s=S();const ch=changesIn();const ps=pointsIn().filter(isLive).length;
  b.className="scopebar on";
  b.innerHTML=`<span>Showing items for <b>${esc(scopeLabel())}</b></span><span>${s.checks.length} of ${DATA.checks.length} checks · ${s.journals.length} of ${Object.keys(JN).length} journals · ${s.docs.length} of ${Object.keys(DOCS).length} documents${ch?` · ${nChanges(ch)} changes`:""} · ${ps} open points</span><button class="mini" style="color:var(--accent)" id="unscope">Show whole engagement</button>`;
  $("#unscope").onclick=clearScope}
function tabCounts(){const s=S();const ch=changesIn();const lv=pointsIn().filter(isLive).length;
  const ct={checks:s?`${s.checks.length}/${DATA.checks.length}`:"",changes:ch?String(nChanges(ch)):"",journals:s?`${s.journals.length}/${Object.keys(JN).length}`:"",
    docs:s?`${s.docs.length}/${Object.keys(DOCS).length}`:"",points:lv?String(lv):""};
  $$(".tabs button").forEach(b=>{const t=b.dataset.tab;b.dataset.label=b.dataset.label||b.textContent.trim();b.innerHTML=esc(b.dataset.label)+(ct[t]?`<span class="ct">${esc(ct[t])}</span>`:"")})}
function render(){const p=$("#pane");
  p.innerHTML=formHtml()+(tab==="trace"?trace():tab==="checks"?checks():tab==="changes"?changes():tab==="journals"?journals():tab==="docs"?docsTab():pointsTab());
  scopebar();tabCounts();
  p.querySelectorAll(".crumbs button").forEach(b=>b.onclick=()=>{path=path.slice(0,+b.dataset.i+1);const n=path[path.length-1];if(n.t==="fig"||n.t==="note"){scope={k:n.t==="fig"?"fig":"note",id:n.id};sel()}render()});
  p.querySelectorAll("[data-node]").forEach(b=>{const nd=JSON.parse(b.dataset.node||"null");if(!nd){b.disabled=true;return}
    b.onclick=()=>{if(nd.t==="fig"||nd.t==="note")scope={k:nd.t==="fig"?"fig":"note",id:nd.id};
      if(tab!=="trace"){path=[nd];setTab("trace")}else{path.push(nd);render()}sel();
      if(nd.t==="fig")goDoc(`.doc [data-fig="${CSS.escape(nd.id)}"][data-period="${period}"]`)}});
  p.querySelectorAll("[data-fig-go]").forEach(d=>{if(!d.dataset.figGo||!F[d.dataset.figGo])return;d.onclick=()=>{selectFig(d.dataset.figGo,"cy");goDoc(`.doc [data-fig="${CSS.escape(d.dataset.figGo)}"]`)}});
  p.querySelectorAll("[data-note]").forEach(b=>b.onclick=()=>selectNote(b.dataset.note));
  p.querySelectorAll("[data-go-note]").forEach(b=>b.onclick=()=>goDoc("#note-"+CSS.escape(b.dataset.goNote)));
  p.querySelectorAll("[data-go-block]").forEach(b=>b.onclick=()=>goDoc(`.doc [data-block="${CSS.escape(b.dataset.goBlock)}"]`));
  p.querySelectorAll("[data-jf]").forEach(b=>b.onclick=()=>{jfilter=b.dataset.jf;render()});
  p.querySelectorAll("[data-pf]").forEach(b=>b.onclick=()=>{pfilter=b.dataset.pf;render()});
  p.querySelectorAll("[data-pt]").forEach(b=>b.onclick=e=>{e.stopPropagation();openForm(JSON.parse(b.dataset.pt))});
  p.querySelectorAll("[data-export]").forEach(b=>b.onclick=exportPoints);
  const rn=$("#rname");if(rn)rn.onchange=()=>{local.reviewer=rn.value.trim();saveLocal();summary()};
  const sv=$("#ptsave");if(sv)sv.onclick=savePoint;const cn=$("#ptcancel");if(cn)cn.onclick=()=>{form=null;render()};
  p.querySelectorAll("[data-reply]").forEach(b=>b.onclick=()=>{replyTo=b.dataset.reply;render();const t=$("#replytext");if(t)t.focus()});
  p.querySelectorAll("[data-reply-cancel]").forEach(b=>b.onclick=()=>{replyTo=null;render()});
  p.querySelectorAll("[data-reply-save]").forEach(b=>b.onclick=()=>{const t=($("#replytext")||{}).value||"";if(!t.trim())return;
    if(!local.reviewer){toast("Add your name on the Points tab first.");return}
    local.replies.push({page_id:uid(),point:b.dataset.replySave,text:t.trim(),on:today(),by:local.reviewer});saveLocal();replyTo=null;summary();render()});
  p.querySelectorAll("[data-clear]").forEach(b=>b.onclick=()=>{if(!local.reviewer){toast("Add your name on the Points tab first.");return}
    local.clears.push({point_id:b.dataset.clear,on:today(),by:local.reviewer});saveLocal();summary();marks();render()});
  p.querySelectorAll("[data-unclear]").forEach(b=>b.onclick=()=>{local.clears=local.clears.filter(c=>c.point_id!==b.dataset.unclear);saveLocal();summary();render()});
  p.querySelectorAll("[data-approve]").forEach(b=>b.onclick=()=>decideJournal(b.dataset.approve,"approve",""));
  p.querySelectorAll("[data-reject-open]").forEach(b=>b.onclick=()=>{rejectOpen=b.dataset.rejectOpen;render();const t=$("#rejtext");if(t)t.focus()});
  p.querySelectorAll("[data-reject-cancel]").forEach(b=>b.onclick=()=>{rejectOpen=null;render()});
  p.querySelectorAll("[data-reject-save]").forEach(b=>b.onclick=()=>{if(decideJournal(b.dataset.rejectSave,"reject",($("#rejtext")||{}).value||""))rejectOpen=null;render()});
  p.querySelectorAll("[data-undecide]").forEach(b=>b.onclick=()=>{local.decisions=local.decisions.filter(d=>d.journal_id!==b.dataset.undecide);saveLocal();summary();render()});
  const jnm=$("#jname");if(jnm)jnm.onchange=()=>{local.reviewer=jnm.value.trim();saveLocal();summary();render()};
  p.querySelectorAll("[data-del]").forEach(b=>b.onclick=()=>{local.points=local.points.filter(x=>x.page_id!==b.dataset.del);local.replies=local.replies.filter(r=>r.point!==b.dataset.del);saveLocal();marks();summary();render()});
  if(tab==="changes"&&focusBlock){const c=p.querySelector(`[data-blk="${CSS.escape(focusBlock)}"]`);if(c)c.scrollIntoView({block:"center"});focusBlock=null}
}
marks();summary();
if(DATA.start&&F[DATA.start]){scope={k:"fig",id:DATA.start};path=[{t:"fig",id:DATA.start}];sel()}
render();

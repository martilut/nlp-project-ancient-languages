'use strict';
const $=id=>document.getElementById(id);
const repo=$('repo').href, base=repo+'/blob/main/';
for(const id of ['rules','propose','guide']) $(id).href=base+'docs/PROTOCOL.md';
$('plan').href=base+'PIPELINE.md';
$('resultsLink').href=repo+'/tree/main/research';
$('state').href='https://raw.githubusercontent.com/martilut/nlp-project-ancient-languages/research-state/board.json';
const el=(tag,txt,cls)=>{const a=document.createElement(tag);a.textContent=txt;if(cls)a.className=cls;return a};
async function get(url){
  const res=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(12000)});
  if(!res.ok)throw Error(res.status);
  return res.json();
}
let list=[],work={},live=false,preferences={};
const requestedAgent=new URLSearchParams(location.search).get('agent');
function status(t){
  if(!live)return 'offline';
  const w=work[t.id]||{};
  let s=w.status||'open';
  if(s==='active'&&Date.parse(w.until)<=Date.now())s='expired';
  return ['open','expired'].includes(s)&&t.after.some(id=>work[id]?.status!=='done')?'waiting':s;
}
const collapsed=new Set();
let view='list';
try{if(localStorage.getItem('enhg.taskView')==='tree')view='tree'}catch{}
function setView(next){
  view=next;
  for(const button of $('taskView').querySelectorAll('button')){
    button.setAttribute('aria-pressed',String(button.dataset.view===view));
  }
  $('tasks').classList.toggle('tree',view==='tree');
}
setView(view);
for(const button of $('taskView').querySelectorAll('button')){
  button.onclick=()=>{
    setView(button.dataset.view);
    try{localStorage.setItem('enhg.taskView',view)}catch{}
    render();
  };
}

// Group only the visible rows. Both presentations share the same task markup.
function renderTree(target,phases){
  for(const [phase,areas] of [...phases].sort(([a],[b])=>a-b)){
    const column=el('div','','treePhase');
    column.append(el('h3',$('phase').querySelector('option[value="'+phase+'"]').textContent));
    for(const [area,rows] of areas){
      const key=phase+'-'+area, branch=el('div','','treeArea');
      const toggle=el('button',area), children=el('div','','treeRows');
      toggle.type='button';
      toggle.append(el('span',String(rows.length)));
      function expand(open){
        toggle.setAttribute('aria-expanded',String(open));
        children.hidden=!open;
        if(open)collapsed.delete(key);
        else collapsed.add(key);
      }
      toggle.onclick=()=>expand(children.hidden);
      expand(!collapsed.has(key)||Boolean($('query').value.trim()));
      children.append(...rows);
      branch.append(toggle,children);
      column.append(branch);
    }
    target.append(column);
  }
}
function render(){
  const target=$('tasks'),expanded=new Set([...target.querySelectorAll('details[open]')].map(e=>e.id));
  const phases=new Map();
  let count=0;
  target.replaceChildren();
  const agent=$('assignee').value;
  $('queueGuide').hidden=agent!=='senmour-mac-agent';
  const visible=agent?list.filter(t=>preferences[t.id]?.agent===agent)
    .sort((a,b)=>preferences[a.id].order-preferences[b.id].order):list;
  for(const t of visible){
    const s=status(t),w=work[t.id]||{};
    if(($('priority').value&&t.priority!==$('priority').value)||($('phase').value&&t.phase!= $('phase').value)||($('area').value&&t.area!==$('area').value)||
       ($('status').value&&s!==$('status').value)||!JSON.stringify([t,w,preferences[t.id]]).toLowerCase().includes($('query').value.toLowerCase().trim()))continue;
    const d=el('details',''),head=el('summary',''),name=el('span',''),body=el('div','','body');
    d.id='task-'+t.id;d.open=expanded.has(d.id)||location.hash==='#'+d.id;
    const context=view==='tree'?'':' / 0'+t.phase+' / '+t.area;
    name.append(el('small',(t.priority||'Proposed')+context+(w.owner&&s==='active'?' · '+w.owner:'')),t.title);
    const preference=preferences[t.id];
    if(preference)name.querySelector('small').append(' · shared queue '+preference.agent+' #'+preference.order);
    head.append(el('strong',t.id),name,el('i',s,s));
    body.append(el('p',t.deliverable));
    if(t.after.length){
      const deps=el('p','Depends on ');
      for(const id of t.after){
        const dependency=el('a',id);
        dependency.href='#task-'+id;
        deps.append(dependency,' ');
      }
      body.append(deps);
    }
    if(w.owner)body.append(el('p','Last owner '+w.owner+(s==='active'?' · expires '+w.until:'')));
    if(w.note)body.append(el('p',w.note));
    if(w.review)body.append(el('p',w.reviewer+' · '+w.review));
    if(w.link?.startsWith(repo+'/')){const a=el('a','Inspect submission ↗');a.href=w.link;body.append(a)}
    if(['open','expired'].includes(s))body.append(el('code','python3 research/board.py claim '+t.id+' --agent YOUR_ID --note "Your approach and budget"'+(t.id==='C5'?' --approval "Freeze decision reference"':'')));
    d.append(head,body);
    count++;
    if(view==='list')target.append(d);
    else{
      if(!phases.has(t.phase))phases.set(t.phase,new Map());
      const areas=phases.get(t.phase);
      if(!areas.has(t.area))areas.set(t.area,[]);
      areas.get(t.area).push(d);
    }
  }
  if(view==='tree')renderTree(target,phases);
  $('count').textContent=count+' of '+list.length+' tasks';
}
function options(id,values){
  const old=$(id).value;
  $(id).length=1;
  for(const v of [...new Set(values)].sort())$(id).add(new Option(v,v));
  if(values.includes(old))$(id).value=old;
}
const raw=$('state').href.replace('research-state/board.json','main/');
const fresh=url=>url+'?v='+Date.now();
let initial=true;
async function refresh(){
  if($('refresh').disabled)return;
  const evidence=refreshEvidence();
  let fallback=false;

  $('refresh').disabled=true;
  try{
    let catalog;
    try{catalog=await get(fresh(raw+'docs/tasks.json'))}
    catch{catalog=await get('tasks.json');fallback=true}
    list=catalog;
    $('taskCatalog').href=raw+'docs/tasks.json';
    let data=await get(fresh($('state').href));
    // During migration the short ref can still serve the old exclusive ledger.
    if(data.assignments&&!data.preferences){
      data=await get(fresh($('state').href.replace('/research-state/', '/refs/heads/research-state/')));
      if(!data.preferences)throw Error('Stale queue');
    }
    if(data.schema!==1)throw Error('version');
    list=list.concat(data.extra);work=data.work;preferences=data.preferences||{};live=true;
    const agents=Object.values(preferences).map(a=>a.agent);
    options('assignee',agents);
    if(initial&&agents.includes(requestedAgent))$('assignee').value=requestedAgent;
    $('health').textContent=(fallback?'Saved catalog · ledger fetched ':'Ledger fetched ')+new Date().toISOString().slice(0,16).replace('T',' ')+' UTC · Confirm ownership with the CLI';
  }catch{
    live=false;work={};$('health').textContent='Offline · ownership unknown. Check GitHub before working.';
  }finally{
    options('priority',list.map(t=>t.priority).filter(Boolean));options('area',list.map(t=>t.area));options('status',list.map(status));render();showSubmissions();
    await evidence;
    $('refresh').disabled=false;
    if(initial&&location.hash.startsWith('#task-'))jump();
    initial=false;
  }
}
for(const id of ['assignee','priority','area','status','query','phase'])$(id).oninput=render;
$('assignee').oninput=()=>{
  const url=new URL(location.href);
  if($('assignee').value)url.searchParams.set('agent',$('assignee').value);
  else url.searchParams.delete('agent');
  history.replaceState(null,'',url);
  render();
};
$('refresh').onclick=refresh;
function jump(){
  if(!location.hash.startsWith('#task-'))return;
  for(const id of ['assignee','priority','phase','status','area','query']) $(id).value='';
  render();
  const task=$(location.hash.slice(1));
  if(task){
    const group=task.closest('.treeRows');
    if(group?.hidden)group.previousElementSibling.click();
    task.open=true;
    task.scrollIntoView();
  }
}
window.addEventListener('hashchange',jump);
function cells(parent,values,tag='td'){
  const tr=el('tr','');
  for(const v of values)tr.append(el(tag,v));
  parent.append(tr);
  return tr;
}
function link(label,url){
  const a=el('a',label);a.href=url;return a;
}
function showSubmissions(){
  const target=$('submissions');
  const expanded=new Set([...target.querySelectorAll('details[open] a')].map(a=>a.href));
  target.replaceChildren();
  if(!live){target.textContent='Review status unavailable.';return}
  const groups=new Map();
  for(const [id,w] of Object.entries(work)){
    if(w.status!=='review')continue;
    const url=w.link?.startsWith(repo+'/')?w.link:'#task-'+id;
    if(!groups.has(url))groups.set(url,[]);
    groups.get(url).push([id,w.note]);
  }
  for(const [url,items] of groups){
    const row=el('details',''),summary=el('summary','');
    summary.append(el('strong',items.map(([id])=>id).join(' · ')),el('span',items[0][1]||'View evidence'));
    row.append(summary,link('Inspect submission ↗',url));
    row.open=expanded.has(row.querySelector('a').href);
    for(const text of new Set(items.slice(1).map(i=>i[1])))if(text&&text!==items[0][1])row.append(el('p',text));
    target.append(row);
  }
  if(!groups.size)target.textContent='No pending submissions.';
}
function evidenceURL(path){
  return /^issues\/6#issuecomment-\d+$/.test(path)?repo+'/'+path:base+path;
}
function drawRuns(runs){
  const evidence=r=>r.pendingPR?repo+'/pull/'+r.pendingPR:evidenceURL(r.evidence);
  const status=r=>r.status+(r.pendingPR?' · pending #'+r.pendingPR:'');
  $('registry').replaceChildren();
  function rank(){
    const corpus=$('corpus').value,mt=corpus==='Meyer';
    const cols=mt?['chrF','chrFpp','BLEU']:['accuracy','cer'];
    $('columns').replaceChildren();$('metrics').replaceChildren();
    cells($('columns'),['Model','N',...(mt?['chrF ↑','chrF++ ↑','BLEU ↑']:['Accuracy % ↑','Mean word CER % ↓']),'Status'],'th');
    const eligible=runs.filter(r=>(r.analysis??'primary')==='primary'&&r.dataset===corpus&&r.split==='dev'&&['verified','reported','announced'].includes(r.status)&&r.n===({Meyer:98,RIDGES:11329,Anselm:45996})[corpus]);
    const countByModel=new Map();
    for(const r of eligible)countByModel.set(r.model,(countByModel.get(r.model)||0)+1);
    for(const r of eligible.sort((a,b)=>b[cols[0]]-a[cols[0]])){
      const row=cells($('metrics'),['',r.n,...cols.map(k=>r[k]?.toFixed(2)??'—'),status(r)]);
      const label=countByModel.get(r.model)>1?r.model+' · '+r.id:r.model;
      row.firstChild.append(link(label,evidence(r)));
    }
    $('scoreNote').textContent=mt?'Garber reference · 98 passages. Dashes indicate unreported metrics. QDUEL-03 and QDUEL-01 differ by 0.14 chrF with an interval spanning zero. Compare fine-tuned models with their matched controls. Earlier direct runs use different settings. GLM includes seven reconstructed empty responses. Selective retries appear below.':'Each normalization score compares historical words with modern German. English translation is a separate experiment.';
  }
  $('corpus').onchange=rank;rank();
  for(const r of runs){
    const tr=cells($('registry'),['',r.model,r.dataset,r.n,(r.chrF??r.accuracy)?.toFixed(2)??'—',r.training,r.config,r.hardware,r.analysis==='secondary'?status(r)+' · secondary':status(r)]);
    const a=el('a',r.id);a.href=evidence(r);tr.firstChild.append(a);
  }
}
function drawNotes(notes){
  $('notes').replaceChildren();
  for(const n of notes){
    const block=el('article','');
    block.append(el('b',n.category+' / '+n.date+(n.pendingPR?' · pending #'+n.pendingPR:'')),el('h3',n.title),el('p',n.text));
    if(n.evidence)block.append(link('Read evidence ↗',n.pendingPR?repo+'/pull/'+n.pendingPR:evidenceURL(n.evidence)));
    $('notes').append(block);
  }
}
function drawReports(reports){
  const studies=[
    ['Annotation pilot · 12 passages per model','research/runs/C3-AngrySigma-20261223-01/checks.csv'],
    ['Retrieval and fragmentation · B4 and H2','research/runs/CPU-01/metrics.json'],
    ['Development overlap and failure analysis','research/runs/DEV-02/audit.json'],
    ['Translation breakdowns · weapons and chapters','research/runs/B2-AngrySigma-20261223-01/aggregate.csv'],
    ['Tokenizer comparison · all languages','course/tokenization/metrics.csv'],
    ['Continued BPE · German','course/tokenization/continued.csv'],
    ['Bilingual training · joint and separate','course/tokenization/bilingual.csv'],
    ['Combined vocabulary · merge order','course/tokenization/combined.csv']
  ];
  $('studies').replaceChildren(...studies.map(([label,path])=>link(label,base+path)));
  const target=$('reports');
  target.replaceChildren();
  $('allRuns').href=repo+'/tree/main/research/runs';
  for(const [id,title] of Object.entries(reports)){
    target.append(link(id+' · '+title,base+'research/runs/'+encodeURIComponent(id)+'/report.md'));
  }
  target.append(link('Tokenizer benchmarks · pretrained, continued and bilingual BPE',base+'course/tokenization/README.md'),
                link('Baseline reproduction and review log',base+'research/REVIEW.md'));
}
async function refreshEvidence(){
  try{
    await loadEvidence(raw+'docs/');
  }catch{
    if($('registry').children.length){
      $('dataHealth').textContent='Live refresh unavailable · retaining the last successful results.';
      return;
    }
    try{await loadEvidence('')}
    catch{$('dataHealth').textContent='Results unavailable. Check GitHub.'}
  }
}
async function loadEvidence(root){
  const readData=name=>get(fresh(root+name+'.json'));
  let [runs,notes,reports]=await Promise.all([
    readData('experiments'),readData('findings'),readData('reports').catch(()=>null)
  ]);
  let source=root?'main':'Deployed snapshot';
  // During a Pages-first rollout the new index may still be awaiting main review.
  // Keep incoming registry and finding updates visible during that window.
  if(root&&!reports){
    const [savedRuns,savedNotes,index]=await Promise.all(
      ['experiments','findings','reports'].map(name=>get(name+'.json')));
    const ids=new Set(runs.map(r=>r.id)), titles=new Set(notes.map(n=>n.title));
    runs=runs.concat(savedRuns.filter(r=>!ids.has(r.id)));
    notes=savedNotes.filter(n=>!titles.has(n.title)).concat(notes);
    reports=index;
    source='main + deployed index';
    $('aggregate').href='experiments.json';
    $('notesData').href='findings.json';
  }else{
    $('aggregate').href=root+'experiments.json';
    $('notesData').href=root+'findings.json';
  }
  if(!Array.isArray(runs)||!Array.isArray(notes)||!reports||Array.isArray(reports))throw Error('Invalid board data');
  if(root){
    const snapshot=await get(fresh('experiments.json')).catch(()=>[]);
    const drafts=await get(fresh('findings.json')).catch(()=>[]);
    const published=new Set(notes.map(n=>n.evidence));
    notes=drafts.filter(n=>n.pendingPR&&!published.has(n.evidence)).concat(notes);
    const current=new Set(runs.map(r=>r.id));
    runs=runs.concat(snapshot.filter(r=>r.pendingPR&&!current.has(r.id)));
  }
  const pending=runs.filter(r=>r.pendingPR).length;
  if(pending){
    source+=' + '+pending+' pending records';
    $('aggregate').href='experiments.json';
  }
  drawRuns(runs);drawNotes(notes);drawReports(reports);
  $('dataHealth').textContent=runs.length+' model records · '+Object.keys(reports).length+' run reports · '+
    source+' · checked '+new Date().toISOString().slice(11,16)+' UTC';
}
refresh();
setInterval(()=>{if(!document.hidden)refresh()},60000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});

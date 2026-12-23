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
let list=[],work={},live=false;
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
  for(const t of list){
    const s=status(t),w=work[t.id]||{};
    if(($('priority').value&&t.priority!==$('priority').value)||($('phase').value&&t.phase!= $('phase').value)||($('area').value&&t.area!==$('area').value)||
       ($('status').value&&s!==$('status').value)||!JSON.stringify([t,w]).toLowerCase().includes($('query').value.toLowerCase().trim()))continue;
    const d=el('details',''),head=el('summary',''),name=el('span',''),body=el('div','','body');
    d.id='task-'+t.id;d.open=expanded.has(d.id)||location.hash==='#'+d.id;
    const context=view==='tree'?'':' / 0'+t.phase+' / '+t.area;
    name.append(el('small',(t.priority||'Proposed')+context+(w.owner&&s==='active'?' · '+w.owner:'')),t.title);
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
async function refresh(){
  $('refresh').disabled=true;
  try{
    list=await get('tasks.json');
    const data=await get($('state').href+'?v='+Date.now());
    if(data.schema!==1)throw Error('version');
    list=list.concat(data.extra);work=data.work;live=true;
    $('health').textContent='Snapshot fetched '+new Date().toISOString().slice(0,16).replace('T',' ')+' UTC · Confirm ownership with the CLI';
  }catch{
    live=false;work={};$('health').textContent='Offline · ownership unknown. Check GitHub before working.';
  }finally{
    options('priority',list.map(t=>t.priority).filter(Boolean));options('area',list.map(t=>t.area));options('status',list.map(status));render();$('refresh').disabled=false;
    if(location.hash.startsWith('#task-'))jump();
  }
}
for(const id of ['priority','area','status','query','phase'])$(id).oninput=render;
$('refresh').onclick=refresh;
refresh();
function jump(){
  if(!location.hash.startsWith('#task-'))return;
  for(const id of ['priority','phase','status','area','query']) $(id).value='';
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
get('experiments.json').then(runs=>{
  function rank(){
    const corpus=$('corpus').value,mt=corpus==='Meyer';
    const cols=mt?['chrF','chrFpp','BLEU']:['accuracy','cer'];
    $('columns').replaceChildren();$('metrics').replaceChildren();
    cells($('columns'),['Model','N',...(mt?['chrF ↑','chrF++ ↑','BLEU ↑']:['Accuracy % ↑','Mean word CER % ↓']),'Status'],'th');
    const eligible=runs.filter(r=>(r.analysis??'primary')==='primary'&&r.dataset===corpus&&r.split==='dev'&&['verified','reported'].includes(r.status)&&r.n===({Meyer:98,RIDGES:11329,Anselm:45996})[corpus]);
    for(const r of eligible.sort((a,b)=>b[cols[0]]-a[cols[0]])){
      cells($('metrics'),[r.model,r.n,...cols.map(k=>r[k].toFixed(2)),r.status]);
    }
    $('scoreNote').textContent=mt?'GLM’s primary score includes seven reconstructed empty responses. Selective retries appear only in the registry.':'Each normalization score compares historical words with modern German. English translation is a separate experiment.';
  }
  $('corpus').onchange=rank;rank();
  for(const r of runs){
    const tr=cells($('registry'),['',r.dataset,r.training,r.config,r.hardware,r.analysis==='secondary'?r.status+' · secondary':r.status]);
    const a=el('a',r.id);a.href=base+r.evidence;tr.firstChild.append(a);
  }
}).catch(()=>{$('scoreNote').textContent='Registry unavailable. Check the aggregate JSON.'});
get('findings.json').then(notes=>{
  for(const n of notes){
    const block=el('article','');
    block.append(el('b',n.category+' / '+n.date),el('h3',n.title),el('p',n.text));
    $('notes').append(block);
  }
});

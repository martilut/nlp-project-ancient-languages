// Each task has one home. Dependencies and status come from the shared board.
const directions = [
  ['Training', 'Can adaptation improve translation?', [
    ['Compare pretrained models', 'C1 B1 B2 B3'],
    ['Train on Meyer', 'F1 F2 F3'],
    ['Test normalization and tokenization', 'N1 N2 N3 H1 H2 H6'],
    ['Change the training data or vocabulary', 'P5 P6 H3 H4 H5'],
    ['Compare model size and data efficiency', 'S1 S4']
  ]],
  ['Evaluation', 'Do results hold across translators?', [
    ['Find and align independent translations', 'MR1 MR2'],
    ['Score the same outputs against multiple references', 'MR3 MR4'],
    ['Check metrics and translation failures', 'C4 E1'],
    ['Check editorial changes and robustness', 'A5 S2']
  ]],
  ['Interpretation', 'Does the fencing action survive?', [
    ['Check who moves, where and when', 'C3'],
    ['Test retrieval and attribution', 'B4 P7'],
    ['Investigate ambiguous terms and readings', 'P3 P4 P8'],
    ['Test transfer to unfamiliar texts', 'P9']
  ]],
  ['Sources & controls', 'What evidence can we trust?', [
    ['Check alignment and phrase reuse', 'A1 A2 A4'],
    ['Verify additional witnesses and weapons', 'A6 A7 P1 P2'],
    ['Establish comparable benchmarks', 'C2 A3']
  ]],
  ['Deliverables', 'What can we conclude?', [
    ['Freeze the test with human approval', 'C5'],
    ['Submit the course project', 'C6'],
    ['Synthesize the paper', 'S3']
  ]]
];

function syncExpand(){
  const closed=$('mapTree').querySelector('details:not([open])');
  $('mapExpand').textContent=closed?'Expand all':'Collapse all';
}

function renderRoadmap(){
  const tree=$('mapTree'), focus=$('mapFocus'), phase=$('mapPhase').value;
  const expanded=new Set([...tree.querySelectorAll('details[open]')].map(d=>d.id));
  const eligible=list.filter(t=>!phase||String(t.phase)===phase);
  const remaining=new Map(eligible.map(t=>[t.id,t]));
  tree.replaceChildren();
  focus.replaceChildren();
  const link=(id,label)=>{
    const a=el('a',label);
    a.href='#task-'+id;
    return a;
  };
  if(!live)focus.append(el('span','Offline · live additions and assignments unavailable'));
  else{
    const ready=['F1','MR1','MR3','F2','F3','H1','H2','P5','H4','P3']
      .map(id=>remaining.get(id)).filter(t=>t&&status(t)==='open').slice(0,3);
    focus.append(el('b',ready.length?'Start in parallel':'Explore the questions'));
    for(const t of ready)focus.append(link(t.id,t.id+' · '+({
      F1:'Train on Meyer',MR1:'Find a second translation',MR3:'Build the scorer'
    }[t.id]||t.title)));
  }
  function branch([name,question,groups],index){
    const card=el('details','', 'branch'), head=el('summary',''), content=el('div','','twigs');
    card.id='direction-'+index;
    card.open=expanded.has(card.id);
    let count=0,done=0;
    for(const [label,ids] of groups){
      const group=el('div','','twig');
      for(const id of ids.split(' ')){
        const t=remaining.get(id);
        if(!t)continue;
        remaining.delete(id);
        const state=status(t);
        count++;
        if(state==='done')done++;
        const row=link(id,'');
        row.append(el('strong',id),el('span',t.title),el('i',state,state));
        const meta=el('small',t.phase===1?'Course':'Paper');
        if(t.after.length)meta.append(' · Requires '+t.after.join(', '));
        row.children[1].append(meta);
        group.append(row);
      }
      if(group.childElementCount){
        content.append(el('h4',label),group);
      }
    }
    if(!count)return;
    const heading=el('span','');
    heading.append(el('small',name),el('span',question,'question'),
      el('span',count+' tasks'+(live?' · '+done+' done':''),'mapProgress'));
    head.append(heading);
    card.append(head,content);
    card.ontoggle=syncExpand;
    tree.append(card);
  }
  directions.forEach(branch);
  if(remaining.size)branch(['Additional work','What else should we test?',[
    ['New proposals',[...remaining.keys()].join(' ')]
  ]],directions.length);
  $('mapCount').textContent=eligible.length+' tasks · Select a question, then a task for details';
  $('mapExpand').hidden=!eligible.length;
  syncExpand();
}

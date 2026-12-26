/* Node 20+ offline smoke test with a minimal document tree. No browser required. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const out=process.argv[2], html=fs.readFileSync(out+'/index.html','utf8');
class Element {
  constructor(){this.style={};this.children=[];this.value=''}
  append(...a){this.children.push(...a)}
  add(x){this.append(x)}
  replaceChildren(...a){this.children=a}
}
const ids=new Map(Array.from(html.matchAll(/ id="(\w+)"/g),m=>[m[1],new Element()]));
const document={getElementById:k=>ids.get(k),createElement:k=>new Element()};
ids.get('packet').textContent=html.split('id="packet">')[1].split('</script>')[0];
ids.get('mode').value='key';ids.get('q').value='Winden';
const context=vm.createContext({document,Blob,Response,DecompressionStream,atob,Option:Element});
const run=code=>vm.runInContext(code,context);
(async()=>{
 await run(html.split('<script>')[1].split('</script>')[0]);
 assert.match(ids.get('summary').textContent,/^95 hits/);
 assert.equal(ids.get('results').children.length,24);
 ids.get('next').onclick();assert.equal(run('page'),1);
 ids.get('prev').onclick();assert.equal(run('page'),0);
 const index=run('db'), lookup=run('lookup');
 let seen=0;
 for(const d of index.docs){
  assert.ok(d.id!=='F310');
  for(let i=0;i<d.p.length;i+=3){
   assert.equal(d.text.slice(d.p[i+1],d.p[i+2]),index.types[d.p[i]].raw);
   if(i>0)assert.ok(d.p[i+1]>=d.p[i-1]);
   seen++;
  }
 }
 assert.equal(seen,3274360);
 for(const line of fs.readFileSync(out+'/counts.csv','utf8').trim().split('\n').slice(1)){
  const [corpus,term,mode,q,hits,n,groups]=line.split(',');
  const a=lookup(index,q,mode,'',{corpus});
  assert.equal(a.rows.length,+hits);assert.equal(a.works.size,+groups);
  assert.equal(a.records.filter(r=>r[1]).length,+n);
  assert.equal(a.tokens,corpus==='Meyer'?63393:3210967);
 }
 const w=lookup(index,'Winden','key','',{corpus:'Meyer'});
 assert.equal(lookup(index,'Winden','surface','',{corpus:'Meyer'}).rows.length,19);
 assert.equal(lookup(index,'winden','key','',{corpus:'ReF',period:'Unplaced'}).tokens,1102711);
 assert.equal(lookup(index,'Winden','key','Schneiden',{corpus:'Meyer'}).rows.length,w.neighbors.get('schneiden'));
 assert.equal(lookup(index,'Winden','key','',{corpus:'Meyer',region:'westoberdeutsch'}).tokens,0);
 assert.equal(lookup(index,'Winden,winden','key').rows.length,95);
 assert.equal(lookup(index,'Winden','key','',{source:'F036'}).rows.some(([d,i])=>i===5187),true);
 ids.get('corpus').value='Meyer';ids.get('corpus').onchange();
 assert.match(ids.get('summary').textContent,/^42 hits/);
 ids.get('shortcuts').children[5].onclick();assert.match(ids.get('summary').textContent,/^600 hits/);
 console.log('Verified',seen,'surface offsets, 20 aggregate slices, 95 Winden matches, exact spelling, filters, combined queries, paging, shortcut and local gzip load.');
 console.log('Meyer Winden neighbors',run('top')(w.neighbors,25));
})().catch(err=>{console.error(err);process.exitCode=1});

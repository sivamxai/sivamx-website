{
const $=id=>document.getElementById(id);
const open=()=>{const d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.matches('details')){d.open=true;d.scrollIntoView()}};
if($('practice')){
  const Q=[...document.querySelectorAll('details.q')],KEY='sivamx-iq-'+$('practice').dataset.topic;
  let known=new Set(),later=[],now;
  try{known=new Set(JSON.parse(localStorage.getItem(KEY)||'[]'))}catch{}
  const save=()=>{try{localStorage.setItem(KEY,JSON.stringify([...known]))}catch{}};
  const left=()=>Q.filter(d=>!known.has(d.id));
  const next=()=>{
    let L=left();const n=Q.length-L.length;
    $('pcount').textContent=`${n} of ${Q.length} known`;
    if(!L.length){now=null;$('pq').textContent='You know every question in this topic.';$('pa').hidden=true;$('knew').hidden=true;$('reveal').hidden=true;$('again').hidden=false;$('again').textContent='Start over';return}
    const fresh=L.filter(d=>!later.includes(d.id));if(fresh.length)L=fresh;else{later=[];if(L.length>1)L=L.filter(d=>d!==now)}
    now=L[Math.floor(Math.random()*L.length)];
    $('pq').textContent=now.querySelector('summary').textContent;
    $('pa').replaceChildren(...[...now.querySelector('.a').cloneNode(true).childNodes]);
    $('pa').hidden=true;$('reveal').hidden=false;$('knew').hidden=true;$('again').hidden=true;$('again').textContent='Practise again later';
  };
  $('start').addEventListener('click',()=>{$('practice').hidden=false;$('list').hidden=true;next();$('practice').scrollIntoView()});
  $('stop').addEventListener('click',()=>{$('practice').hidden=true;$('list').hidden=false});
  $('reveal').addEventListener('click',()=>{$('pa').hidden=false;$('reveal').hidden=true;$('knew').hidden=false;$('again').hidden=false;$('knew').focus()});
  $('knew').addEventListener('click',()=>{known.add(now.id);save();next();$('reveal').focus()});
  $('again').addEventListener('click',()=>{if(now)later.push(now.id);else{known.clear();later=[];save()}next();$('reveal').focus()});
  const T=Q.map(d=>d.textContent.toLowerCase());
  $('filter').addEventListener('input',e=>{
    const w=e.target.value.toLowerCase().split(/\s+/).filter(Boolean);let n=0;
    Q.forEach((d,i)=>{const ok=w.every(x=>T[i].includes(x));d.hidden=!ok;n+=ok});
    $('found').textContent=w.length?(n?`${n} of ${Q.length} questions`:'No questions match. Try fewer words.'):'';
  });
  $('all').addEventListener('click',()=>{const o=$('all').textContent.startsWith('Open');Q.forEach(d=>d.open=o);$('all').textContent=o?'Close all answers':'Open all answers'});
  open();addEventListener('hashchange',open);
}
if($('search')){
  let data;
  const run=async()=>{
    const w=$('search').value.toLowerCase().split(/\s+/).filter(Boolean);
    $('results').hidden=!w.length;if(!w.length)return;
    if(!data){$('rcount').textContent='Loading questions…';try{const r=await fetch('search.json');if(!r.ok)throw 0;data=await r.json()}catch{$('rcount').textContent='Search could not load. Reload the page, or choose a topic below.';return}return run()}
    const hit=data.q.filter(([t,,q])=>{const s=(q+' '+data.labels[t]).toLowerCase();return w.every(x=>s.includes(x))});
    $('rcount').textContent=hit.length?`${hit.length.toLocaleString('en')} questions found${hit.length>50?', showing the first 50':''}`:'No questions match. Try fewer words.';
    $('rlist').replaceChildren(...hit.slice(0,50).map(([t,i,q])=>{const a=document.createElement('a'),s=document.createElement('small');a.href=`${t}.html#${i}`;a.textContent=q;s.textContent=data.labels[t];a.append(s);return a}));
  };
  $('search').addEventListener('input',run);run();
}
}

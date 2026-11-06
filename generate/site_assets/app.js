(function(){
const $=(s,r)=>(r||document).querySelector(s),$$=(s,r)=>[...(r||document).querySelectorAll(s)];
/* copy buttons */
$$('.copy').forEach(b=>b.onclick=e=>{e.preventDefault();navigator.clipboard&&navigator.clipboard.writeText(b.dataset.c);b.textContent='copied';setTimeout(()=>b.textContent='copy',1200)});
/* sortable tables */
$$('table.sortable').forEach(t=>{$$('th',t).forEach((th,i)=>th.onclick=()=>{const tb=t.tBodies[0],rows=[...tb.rows],dir=th.dataset.d=th.dataset.d==='1'?'-1':'1';
 const v=r=>{const c=r.cells[i];const x=c.dataset.v!==undefined?c.dataset.v:c.textContent.trim();const n=parseFloat(x);return isNaN(n)?x.toLowerCase():n};
 rows.sort((a,b)=>{const x=v(a),y=v(b);return (x<y?-1:x>y?1:0)*dir});rows.forEach(r=>tb.appendChild(r))})});
/* machine table filters */
const tbl=$('#mtable');
if(tbl){const q=$('#q'),F={fam:$('#ffam'),st:$('#fst'),ev:$('#fev'),d:$('#fd')};let tag='';
 const rows=$$('tbody tr',tbl);
 function apply(){const s=q.value.toLowerCase().trim();let n=0;
  rows.forEach(r=>{const d=r.dataset;const ok=(!F.fam.value||d.fam===F.fam.value)&&(!F.st.value||d.st===F.st.value)&&(!F.ev.value||d.ev===F.ev.value)&&
   (!F.d.value||Math.round(+d.d)==+F.d.value)&&(!tag||(' '+d.tags+' ').includes(' '+tag+' '))&&(!s||d.text.includes(s));r.classList.toggle('hide',!ok);if(ok)n++});
  $('#mcount').textContent=n+' of '+rows.length+' machines';
  const h=[];if(F.fam.value)h.push('fam='+F.fam.value);if(F.st.value)h.push('st='+F.st.value);if(F.ev.value)h.push('ev='+F.ev.value);if(tag)h.push('tag='+tag);if(s)h.push('q='+encodeURIComponent(s));
  history.replaceState(null,'',h.length?'#'+h.join('&'):location.pathname+location.search)}
 function fromHash(){const p=new URLSearchParams(location.hash.slice(1));if(!location.hash.includes('='))return;F.fam.value=p.get('fam')||'';F.st.value=p.get('st')||'';F.ev.value=p.get('ev')||'';tag=p.get('tag')||'';q.value=p.get('q')||''}
 $$('.tagc').forEach(c=>c.onclick=()=>{tag=tag===c.dataset.t?'':c.dataset.t;$$('.tagc').forEach(x=>x.classList.toggle('on',x.dataset.t===tag));apply()});
 [q,...Object.values(F)].forEach(e=>e.oninput=apply);fromHash();$$('.tagc').forEach(x=>x.classList.toggle('on',x.dataset.t===tag));apply()}
/* search */
const box=$('#sq'),res=$('#sres');let idx=null;
if(box){const root=document.documentElement.dataset.root||'';
 box.onfocus=()=>{if(!idx)fetch(root+'search-index.json').then(r=>r.json()).then(j=>idx=j)};
 const load=()=>idx?Promise.resolve():fetch(root+'search-index.json').then(r=>r.json()).then(j=>idx=j);
 box.oninput=()=>load().then(run);function run(){const s=box.value.toLowerCase().trim().split(/\s+/).filter(Boolean);if(!idx||!s.length){res.style.display='none';return}
  const out=[];idx.forEach(e=>{let sc=0;for(const w of s){const t=e.t.toLowerCase().includes(w)?10:0,b=e.x.includes(w)?1:0;if(!t&&!b){sc=-1;break}sc+=t+b}if(sc>0)out.push([sc,e])});
  out.sort((a,b)=>b[0]-a[0]);res.innerHTML=out.slice(0,12).map(([_,e])=>{const i=e.x.indexOf(s[0]);const sn=i>=0?'…'+e.x.slice(Math.max(0,i-40),i+90)+'…':e.d;return `<a href="${root+e.u}">${e.t.replace(/</g,'&lt;')}<small>${e.k} · ${sn.replace(/</g,'&lt;')}</small></a>`}).join('')||'<a>No match</a>';res.style.display='block'}
 document.addEventListener('click',e=>{if(!e.target.closest('#sbox'))res.style.display='none'});
 document.addEventListener('keydown',e=>{if(e.key==='/'&&document.activeElement.tagName!=='INPUT'){e.preventDefault();box.focus()}})}
})();

// search over every page's headings and text (assets/search.json), and click-to-sort tables
(function(){
  const q=document.getElementById('q'),out=document.getElementById('results');let idx=null,sel=-1;
  async function load(){if(!idx)idx=await (await fetch('assets/search.json')).json();return idx}
  function hits(term){
    term=term.toLowerCase().trim();if(term.length<2)return[];const res=[];
    for(const p of idx){
      if(p.t.toLowerCase().includes(term))res.push({u:p.u,t:p.t,s:'Page',w:3});
      for(const [id,h] of p.h)if(h.toLowerCase().includes(term))res.push({u:p.u+'#'+id,t:h,s:p.t,w:2});
      const i=p.x.toLowerCase().indexOf(term);
      if(i>=0)res.push({u:p.u,t:p.t,s:'…'+p.x.slice(Math.max(0,i-50),i+70)+'…',w:1});
    }
    return res.sort((a,b)=>b.w-a.w).slice(0,14);
  }
  q.addEventListener('input',async()=>{await load();const r=hits(q.value);sel=-1;
    out.innerHTML=r.map(h=>`<a href="${h.u}"><b>${h.t}</b><small>${h.s.replace(/</g,'&lt;')}</small></a>`).join('');out.style.display=r.length?'block':'none'});
  q.addEventListener('keydown',e=>{const a=[...out.querySelectorAll('a')];if(!a.length)return;
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;a.forEach((x,i)=>x.classList.toggle('sel',i===sel))}
    if(e.key==='Enter'){location.href=(a[sel]||a[0]).href}});
  document.addEventListener('click',e=>{if(!e.target.closest('.search'))out.style.display='none'});
  document.querySelectorAll('table.sortable').forEach(t=>{
    t.querySelectorAll('th').forEach((th,c)=>th.addEventListener('click',()=>{
      const asc=!th.classList.contains('asc');t.querySelectorAll('th').forEach(x=>x.classList.remove('asc','desc'));th.classList.add(asc?'asc':'desc');
      const body=t.tBodies[0],rows=[...body.rows];
      const val=r=>{const s=r.cells[c].textContent.trim();const n=parseFloat(s.replace(/[,×%]/g,'').replace(/^[^\d-]*/,''));return isNaN(n)?s.toLowerCase():n};
      rows.sort((a,b)=>{const x=val(a),y=val(b);return (typeof x==='number'&&typeof y==='number'?x-y:String(x).localeCompare(String(y)))*(asc?1:-1)});
      rows.forEach(r=>body.appendChild(r))}))});
  document.querySelectorAll('.side a').forEach(a=>a.addEventListener('click',()=>document.body.classList.remove('nav-open')));
})();

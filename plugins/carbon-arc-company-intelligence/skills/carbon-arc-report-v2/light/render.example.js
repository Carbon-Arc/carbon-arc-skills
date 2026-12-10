/* Light report — renderers for the worked example (Metro X consumer health).
   Mount ids are empty <div>s in light.example.html; each block below fills one.
   Rewrite the per-section blocks for your run; keep TOK, el(), styleTable() and paintToggle(). */
(()=>{
const {D,F,V,PY,TILES,NB}=window.DATA;
/* Light-format tokens (Carbon Arc Rebrand Design System). Every chart color comes from here. */
const TOK = {
  '--bg': '#EDEDED',       // Gray 200 — page canvas
  '--surface': '#FFFFFF',  // White 100 — cards
  '--ink': '#151515',      // Text / Primary
  '--muted': '#545454',    // Text / Secondary — axis labels, captions
  '--rule': '#E0E0E0',     // Border / Table — gridlines, table rules
  '--nyc': '#FF7125',      // Orange 500 — the subject, and nothing else
  '--nyc-soft': '#FFE3D3', // Orange 100 — low end of the subject ramp
  '--us': '#323232',       // Gray 700 — the benchmark (dashed on lines)
  '--peer': '#B3B3B3',     // Gray 400 — peer group context
  '--pos': '#248600',      // Evergreen 500 — gain marks   (text: #1D6B00)
  '--neg': '#A58900'       // Gold 500 — loss / caution marks (text: #846E00). No red, never orange.
};
const css = n => TOK[n];
const SANS = "'Hanken Grotesk',system-ui,sans-serif";
/* Inline-style recipes for the few elements the renderers build in HTML. */
const LADDER="display:grid;gap:8px;align-content:start;min-width:0";
const H4="margin:0;font-family:"+SANS+";font-size:18px;font-weight:500;letter-spacing:-.01em;color:#151515";
const TAKE="margin:0;font-size:14px;line-height:1.4;color:#151515;border-top:0.5px solid rgba(13,13,13,0.2);padding-top:8px";
function styleTable(root){
  const t=root.querySelector('table');t.style.cssText="border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums";
  root.querySelectorAll('th,td').forEach(c=>{c.style.padding='8px';c.style.borderBottom='0.5px solid #E0E0E0';c.style.whiteSpace='nowrap';if(!c.style.textAlign)c.style.textAlign=c.cellIndex===0?'left':'right'});
  root.querySelectorAll('th').forEach(c=>Object.assign(c.style,{fontFamily:"'DM Mono',ui-monospace,monospace",fontWeight:'500',fontSize:'10px',letterSpacing:'.1em',textTransform:'uppercase',color:'#545454'}));
  root.querySelectorAll('td.pos').forEach(c=>c.style.color='#1D6B00');   // Evergreen 600: gain text
  root.querySelectorAll('td.neg').forEach(c=>c.style.color='#846E00');   // Gold 600: loss text
  root.querySelectorAll('td.tier').forEach(c=>{c.style.color='#545454';c.style.textAlign='left'});
}
/* Phone width: a wide chart keeps a 560px floor and scrolls inside its card instead of shrinking its labels. */
/* Phone floor only: a wide chart in a card narrower than 440px keeps 560px and scrolls inside the card.
   At desktop and tablet widths it fits its card, so no label is clipped at the right edge. */
function fitWide(){document.querySelectorAll('svg[viewBox]').forEach(s=>{const wide=+s.getAttribute('viewBox').split(' ')[2]>=600,box=s.parentElement;s.style.minWidth=wide&&box&&box.clientWidth<440?'560px':''})}
addEventListener('resize',fitWide);
/* Draw each chart at its card's own width (420px floor), so 12.5px chart text renders at 12.5px
   instead of being scaled down with a fixed-width viewBox. draw() re-runs on resize. */
const cardW=(m,def)=>Math.max(420,Math.round((m&&m.clientWidth)||def));
function paintToggle(){
  document.querySelectorAll('[data-toggle] button').forEach(b=>{const on=b.classList.contains('on');
    b.style.background=on?'#FF7125':'#EDEDED';b.style.color=on?'#000000':'#151515';b.setAttribute('aria-pressed',on)});
}

const NS='http://www.w3.org/2000/svg';
const el=(t,a={},p)=>{const e=document.createElementNS(NS,t);
  if(t==='text'){ // charts style themselves by attribute: labels ink, ticks muted
    const lab=a.class==='lab';a=Object.assign({'font-family':SANS,'font-size':'12.5','font-weight':'500',fill:lab?TOK['--ink']:TOK['--muted'],
      stroke:TOK['--surface'],'stroke-width':'3','stroke-linejoin':'round','paint-order':'stroke'},a); /* halo: no gridline or reference line strikes through a label */delete a.class;}
  for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
const fmt=(v,d=1)=>(v>0?'+':'')+v.toFixed(d);
const t12=D.t12;
document.getElementById('k1').innerHTML=fmt(t12['Metro X'].spend)+'<small style="font-size:20px;color:#545454;font-weight:500;letter-spacing:0">%</small>';
document.getElementById('k1u').textContent=fmt(t12['US'].spend)+'%';
document.getElementById('k2').innerHTML=(D.constant['Metro X']-D.constant['US']).toFixed(1)+'<small style="font-size:20px;color:#545454;font-weight:500;letter-spacing:0"> pts</small>';
const tiers=['Dollar','Discount','Off-price','Mass','Mainstream grocer','Club','Premium grocer','Luxury dept'];
const T={};D.basket_tier.forEach(r=>T[r.tier]=r);
const LADDERS=[
 {name:'Groceries',arrow:true,tiers:[{key:'Discount',label:'Discount',chains:['Chain A','Chain B']},{key:'Mainstream grocer',label:'Mainstream',chains:['Chain A','Chain B','Chain C']},{key:'Premium grocer',label:'Premium',chains:['Chain A','Chain B','Chain C']}],
  take:"Nationally, grocery growth rises with price. In Metro X it doesn't: mainstream and premium grocers trail the US."},
 {name:'Everyday goods',arrow:false,tiers:[{key:'Dollar',label:'Dollar',chains:['Chain A','Chain B']},{key:'Mass',label:'Mass',chains:['Chain A','Chain B']},{key:'Club',label:'Warehouse club',chains:['Chain A','Chain B']}],
  take:'Dollar stores and mass merchants lead in Metro X and the US alike. Metro X trails at every tier and is the only one of the two shrinking at warehouse clubs.'},
 {name:'Apparel',arrow:true,tiers:[{key:'Off-price',label:'Off-price',chains:['Chain A','Chain B']},{key:'Luxury dept',label:'Luxury dept. store',chains:['Chain A','Chain B']}],
  take:'The one ladder where Metro X beats the US is at the top: luxury department stores grew in Metro X and fell nationally.'}];
const tierOrder=LADDERS.flatMap(L=>L.tiers.map(t=>t.key));
document.getElementById('k4').innerHTML=tiers.filter(t=>T[t].nyc_626<T[t].us_626).length+'<small style="font-size:20px;color:#545454;font-weight:500;letter-spacing:0"> of 8</small>';

function draw(){
// ---- trend
(function(){
  const box=document.getElementById('c_trend');box.innerHTML='';
  const W=cardW(box,900),H=340,m={l:40,r:140,t:10,b:26};
  const s=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':'Rolling 3-month year-over-year spending growth by metro'},box);
  const dates=D.trend.dates,ser=D.trend.series,all=Object.values(ser).flat();
  const lo=Math.floor(Math.min(...all)),hi=Math.ceil(Math.max(...all));
  const x=i=>m.l+i*(W-m.l-m.r)/(dates.length-1),y=v=>m.t+(hi-v)*(H-m.t-m.b)/(hi-lo);
  for(let v=lo;v<=hi;v+=2){el('line',{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),stroke:css('--rule'),'stroke-width':v===0?1.4:.6,...(v===0?{stroke:css('--muted')}:{})},s);el('text',{x:m.l-6,y:y(v)+4,'text-anchor':'end'},s).textContent=v+'%'}
  dates.forEach((d,i)=>{if(d.endsWith('-01')||i===0){el('text',{x:x(i),y:H-8,'text-anchor':'middle'},s).textContent=d.endsWith('-01')?d.slice(0,4):''}});
  const order=Object.keys(ser).filter(k=>k!=='Metro X'&&k!=='US').concat(['US','Metro X']);
  const ends=[];
  order.forEach(k=>{const c=k==='Metro X'?css('--nyc'):k==='US'?css('--us'):css('--peer');
    const p=el('path',{d:ser[k].map((v,i)=>(i?'L':'M')+x(i)+','+y(v)).join(''),fill:'none',stroke:c,'stroke-width':k==='Metro X'?3:k==='US'?1.8:1.2,'stroke-dasharray':k==='US'?'5 3':''},s);
    el('title',{},p).textContent=k;
    ends.push({k,v:ser[k].at(-1),c,bold:k==='Metro X'||k==='US'});});
  ends.sort((a,b)=>b.v-a.v);let last=-1e9;ends.forEach(e=>{let yy=y(e.v)+4;if(yy<last+15)yy=last+15;last=yy;
    const t=el('text',{x:W-m.r+6,y:yy,class:e.bold?'lab':''},s);t.textContent=`${e.k} ${fmt(e.v)}`;if(e.bold)t.setAttribute('font-weight','600');if(e.k==='Metro X')t.setAttribute('style','fill:'+css('--nyc'))});
})();
// ---- decomp
(function(){
  const box=document.getElementById('c_decomp');box.innerHTML='';
  const rows=Object.entries(t12).sort((a,b)=>b[1].spend-a[1].spend);
  const W=cardW(box,440),rh=34,m={l:96,r:44,t:6,b:22},H=m.t+m.b+rows.length*rh;
  const s=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%'},box);
  const lo=-3,hi=6,x=v=>m.l+(v-lo)*(W-m.l-m.r)/(hi-lo);
  for(let v=lo;v<=hi;v+=3){el('line',{x1:x(v),x2:x(v),y1:m.t,y2:H-m.b,stroke:v===0?css('--muted'):css('--rule')},s);el('text',{x:x(v),y:H-6,'text-anchor':'middle'},s).textContent=v+'%'}
  rows.forEach(([k,r],i)=>{const yc=m.t+i*rh+rh/2,nyc=k==='Metro X';
    const t=el('text',{x:m.l-8,y:yc+4,'text-anchor':'end',class:'lab'},s);t.textContent=k;if(nyc||k==='US')t.setAttribute('font-weight','600');
    // stacked from 0: txn then ticket (signed)
    let a=0;[[r.txn,css('--nyc')],[r.ticket,css('--peer')]].forEach(([v,c])=>{const x0=x(Math.min(a,a+v)),w=Math.abs(x(a+v)-x(a));el('rect',{x:x0,y:yc-10,width:w,height:20,fill:c,opacity:nyc?1:.75},s);a+=v});
    el('path',{d:`M${x(r.spend)},${yc-6} l5,6 l-5,6 l-5,-6z`,fill:css('--ink')},s);
    el('text',{x:Math.max(x(r.spend),x(r.txn),x(r.txn+r.ticket),x(0))+9,y:yc+4,class:'lab'},s).textContent=fmt(r.spend);
  });
})();
// ---- index
(function(){
  const box=document.getElementById('c_index');box.innerHTML='';
  const rows=[...D.cats].sort((a,b)=>b.index_vs_us-a.index_vs_us);
  const W=cardW(box,440),rh=32,m={l:170,r:40,t:4,b:22},H=m.t+m.b+rows.length*rh;
  const s=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%'},box);
  const hi=400,x=v=>m.l+v*(W-m.l-m.r)/hi;
  [0,100,200,300,400].forEach(v=>{el('line',{x1:x(v),x2:x(v),y1:m.t,y2:H-m.b,stroke:v===100?css('--muted'):css('--rule'),'stroke-dasharray':v===100?'3 3':''},s);el('text',{x:x(v),y:H-6,'text-anchor':'middle'},s).textContent=v});
  rows.forEach((r,i)=>{const yc=m.t+i*rh+rh/2;el('text',{x:m.l-8,y:yc+4,'text-anchor':'end',class:'lab'},s).textContent=r.entity.replace(' Retail','');
    el('rect',{x:x(0),y:yc-10,width:x(r.index_vs_us)-x(0),height:20,fill:r.index_vs_us>=100?css('--nyc'):css('--peer')},s);
    el('text',{x:x(r.index_vs_us)+5,y:yc+4,class:'lab'},s).textContent=r.index_vs_us;});
})();
// ---- gap
(function(){
  const box=document.getElementById('c_gap');box.innerHTML='';
  const rows=[...D.cats].sort((a,b)=>a.gap_pp-b.gap_pp);
  const W=cardW(box,440),rh=32,m={l:170,r:20,t:4,b:22},H=m.t+m.b+rows.length*rh;
  const s=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%'},box);
  const lo=-9,hi=6,x=v=>m.l+(v-lo)*(W-m.l-m.r)/(hi-lo);
  [-9,-6,-3,0,3,6].forEach(v=>{el('line',{x1:x(v),x2:x(v),y1:m.t,y2:H-m.b,stroke:v===0?css('--muted'):css('--rule')},s);el('text',{x:x(v),y:H-6,'text-anchor':'middle'},s).textContent=(v>0?'+':'')+v});
  rows.forEach((r,i)=>{const yc=m.t+i*rh+rh/2;el('text',{x:m.l-8,y:yc+4,'text-anchor':'end',class:'lab'},s).textContent=r.entity.replace(' Retail','');
    const g=r.gap_pp;el('rect',{x:x(Math.min(0,g)),y:yc-10,width:Math.abs(x(g)-x(0)),height:20,fill:g<0?css('--neg'):css('--pos')},s);
    const lab=`${fmt(r.nyc)} / ${fmt(r.us)}`;
    el('text',{x:g<0?x(0)+6:x(g)+6,y:yc+4},s).textContent=lab;});
})();

// ---- vehicles: trend
(function(){
  const box=document.getElementById('c_vtrend');box.innerHTML='';
  const W=cardW(box,440),H=300,m={l:34,r:84,t:10,b:24};
  const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':'Rolling 3-month growth in new-vehicle registrations'},box);
  const dates=V.trend.dates,ser=V.trend.series,all=Object.values(ser).flat(),lo=Math.floor(Math.min(...all)/5)*5,hi=Math.ceil(Math.max(...all)/5)*5;
  const x=i=>m.l+i*(W-m.l-m.r)/(dates.length-1),y=v=>m.t+(hi-Math.max(lo,Math.min(hi,v)))*(H-m.t-m.b)/(hi-lo);
  const i26=dates.indexOf('2026-01');
  el('rect',{x:x(i26),y:m.t,width:x(dates.length-1)-x(i26),height:H-m.t-m.b,fill:css('--rule'),opacity:.55},sv);
  el('text',{x:(x(i26)+x(dates.length-1))/2,y:m.t+12,'text-anchor':'middle','font-size':'10'},sv).textContent='undercounted';
  for(let v=lo;v<=hi;v+=5){el('line',{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),stroke:v===0?css('--muted'):css('--rule'),'stroke-width':v===0?1.2:.6},sv);el('text',{x:m.l-5,y:y(v)+4,'text-anchor':'end'},sv).textContent=v+'%'}
  dates.forEach((d,i)=>{if(d.endsWith('-01'))el('text',{x:x(i),y:H-6,'text-anchor':'middle'},sv).textContent=d.slice(0,4)});
  const order=Object.keys(ser).filter(k=>k!=='Metro X'&&k!=='US').concat(['US','Metro X']);
  order.forEach(k=>{const c=k==='Metro X'?css('--nyc'):k==='US'?css('--us'):css('--peer');
    const pth=el('path',{d:ser[k].map((v,i)=>(i?'L':'M')+x(i)+','+y(v)).join(''),fill:'none',stroke:c,'stroke-width':k==='Metro X'?2.6:k==='US'?1.6:1,'stroke-dasharray':k==='US'?'5 3':''},sv);el('title',{},pth).textContent=k});
  [['Metro X',css('--nyc')],['US',css('--us')]].forEach(([k,c],j)=>{
    const t=el('text',{x:W-m.r+6,y:y(ser[k].at(-1))+4+(j?10:0),style:'fill:'+c,'font-weight':'600'},sv);t.textContent=k});
})();
// ---- vehicles: 2025 growth bars
(function(){
  const box=document.getElementById('c_v25');box.innerHTML='';
  const rows=Object.entries(V.growth).filter(([k])=>k!=='Metro C').sort((a,b)=>b[1].y2025-a[1].y2025);
  const W=cardW(box,440),rh=34,m={l:110,r:46,t:6,b:22},H=m.t+m.b+rows.length*rh;
  const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%'},box);
  const lo=-7,hi=4,x=v=>m.l+(v-lo)*(W-m.l-m.r)/(hi-lo);
  [-6,-3,0,3].forEach(v=>{el('line',{x1:x(v),x2:x(v),y1:m.t,y2:H-m.b,stroke:v===0?css('--muted'):css('--rule')},sv);el('text',{x:x(v),y:H-6,'text-anchor':'middle'},sv).textContent=(v>0?'+':'')+v+'%'});
  rows.forEach(([k,r],i)=>{const yc=m.t+i*rh+rh/2,ny=k==='Metro X',us=k==='US';
    const t=el('text',{x:m.l-8,y:yc+4,'text-anchor':'end',class:'lab'},sv);t.textContent=k;if(ny||us)t.setAttribute('font-weight','600');
    el('rect',{x:x(Math.min(0,r.y2025)),y:yc-10,width:Math.abs(x(r.y2025)-x(0)),height:20,fill:ny?css('--nyc'):us?css('--us'):css('--peer')},sv);
    const lt=el('text',{x:r.y2025>=0?x(r.y2025)+5:x(r.y2025)-5,y:yc+4,'text-anchor':r.y2025>=0?'start':'end',class:'lab'},sv);lt.textContent=fmt(r.y2025);if(ny){lt.setAttribute('style','fill:'+css('--nyc'));lt.setAttribute('font-weight','600')}});
})();
// ---- vehicles: new share dumbbell
(function(){
  const box=document.getElementById('c_vshare');box.innerHTML='';
  const rows=Object.entries(V.share).filter(([k])=>k!=='Metro C').sort((a,b)=>(a[1]['2026']-a[1]['2024'])-(b[1]['2026']-b[1]['2024']));
  const W=cardW(box,900),rh=36,m={l:130,r:150,t:6,b:24},H=m.t+m.b+rows.length*rh;
  const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%'},box);
  const lo=26,hi=48,x=v=>m.l+(v-lo)*(W-m.l-m.r)/(hi-lo);
  for(let v=lo;v<=hi;v+=4){el('line',{x1:x(v),x2:x(v),y1:m.t,y2:H-m.b,stroke:css('--rule')},sv);el('text',{x:x(v),y:H-6,'text-anchor':'middle'},sv).textContent=v+'%'}
  rows.forEach(([k,r],i)=>{const yc=m.t+i*rh+rh/2,ny=k==='Metro X',chi=k==='Metro B';
    const t=el('text',{x:m.l-10,y:yc+4,'text-anchor':'end',class:'lab'},sv);t.textContent=k+(chi?' *':'');if(ny||k==='US')t.setAttribute('font-weight','600');
    const a=r['2024'],b=r['2026'];
    el('line',{x1:x(a),x2:x(b),y1:yc,y2:yc,stroke:css('--rule'),'stroke-width':4},sv);
    el('circle',{cx:x(a),cy:yc,r:6.5,fill:css('--peer')},sv);
    el('circle',{cx:x(b),cy:yc,r:7,fill:ny?css('--nyc'):css('--us'),opacity:chi?.35:1},sv);
    const dlt=b-a,lt=el('text',{x:W-m.r+10,y:yc+4,class:ny?'':'lab'},sv);
    lt.textContent=`${a.toFixed(1)} → ${b.toFixed(1)} (${fmt(dlt)} pts)`;if(ny){lt.setAttribute('style','fill:'+css('--nyc'));lt.setAttribute('font-weight','600')}});
})();
// ---- payroll: YoY trend
(function(){
  const box=document.getElementById('c_ptrend');box.innerHTML='';
  const W=cardW(box,440),H=300,m={l:40,r:70,t:10,b:32};
  const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':'Year-over-year change in full-time net pay by quarter'},box);
  const dates=PY.yoy.dates,ser=PY.yoy.series,all=Object.values(ser).flat(),lo=Math.floor(Math.min(...all)/2)*2,hi=Math.ceil(Math.max(...all)/2)*2;
  const x=i=>m.l+i*(W-m.l-m.r)/(dates.length-1),y=v=>m.t+(hi-v)*(H-m.t-m.b)/(hi-lo);
  for(let v=lo;v<=hi;v+=2){el('line',{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),stroke:v===0?css('--muted'):css('--rule'),'stroke-width':v===0?1.2:.6},sv);el('text',{x:m.l-5,y:y(v)+4,'text-anchor':'end'},sv).textContent=v+'%'}
  dates.forEach((d,i)=>{if(d.endsWith('Q1'))el('text',{x:x(i),y:H-6,'text-anchor':'middle'},sv).textContent=d.slice(0,4)});
  const order=Object.keys(ser).filter(k=>k!=='Metro X'&&k!=='US').concat(['US','Metro X']);
  order.forEach(k=>{const c=k==='Metro X'?css('--nyc'):k==='US'?css('--us'):css('--peer');
    const pth=el('path',{d:ser[k].map((v,i)=>(i?'L':'M')+x(i)+','+y(v)).join(''),fill:'none',stroke:c,'stroke-width':k==='Metro X'?2.6:k==='US'?1.6:1,'stroke-dasharray':k==='US'?'5 3':''},sv);el('title',{},pth).textContent=k});
  const ny=ser['Metro X'].at(-1),us=ser['US'].at(-1),sep=Math.abs(y(ny)-y(us))<12?(ny<us?[6,-6]:[-6,6]):[0,0];
  [['Metro X',css('--nyc'),ny,sep[0]],['US',css('--us'),us,sep[1]]].forEach(([k,c,v,dy])=>{
    const t=el('text',{x:W-m.r+6,y:y(v)+4+dy,style:'fill:'+c,'font-weight':'600'},sv);t.textContent=k});
})();
// ---- payroll: 2025 vs 2026 dots
(function(){
  const box=document.getElementById('c_pgrowth');box.innerHTML='';
  const rows=Object.entries(PY.growth).sort((a,b)=>b[1].ytd2026-a[1].ytd2026);
  const W=cardW(box,440),rh=34,m={l:110,r:16,t:6,b:22},H=m.t+m.b+rows.length*rh;
  const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':'Pay growth in 2025 and January to September 2026 by metro'},box);
  const lo=0,hi=7,x=v=>m.l+(v-lo)*(W-m.l-m.r)/(hi-lo);
  for(let v=lo;v<=hi;v+=1){el('line',{x1:x(v),x2:x(v),y1:m.t,y2:H-m.b,stroke:css('--rule')},sv);el('text',{x:x(v),y:H-6,'text-anchor':'middle'},sv).textContent=v+'%'}
  rows.forEach(([k,r],i)=>{const yc=m.t+i*rh+rh/2,ny=k==='Metro X',us=k==='US';
    const t=el('text',{x:m.l-10,y:yc+4,'text-anchor':'end',class:'lab'},sv);t.textContent=k;if(ny||us)t.setAttribute('font-weight','600');
    const a=r.y2025,b=r.ytd2026;
    el('line',{x1:x(a),x2:x(b),y1:yc,y2:yc,stroke:css('--rule'),'stroke-width':4},sv);
    el('circle',{cx:x(a),cy:yc,r:6.5,fill:css('--peer')},sv);
    el('circle',{cx:x(b),cy:yc,r:7,fill:ny?css('--nyc'):css('--us')},sv);
    const left=Math.min(a,b),right=Math.max(a,b);
    el('text',{x:x(left)-9,y:yc+4,'text-anchor':'end','font-size':'10'},sv).textContent=(left===a?a:b).toFixed(1);
    const rt=el('text',{x:x(right)+9,y:yc+4,'font-size':'10',class:'lab'},sv);rt.textContent=(right===a?a:b).toFixed(1);
    if(ny){rt.setAttribute('style','fill:'+css('--nyc'));rt.setAttribute('font-weight','600')}
    el('title',{},sv.lastChild).textContent=`${k}: 2025 ${a.toFixed(1)}%, Jan–Sep 2026 ${b.toFixed(1)}%`});
})();
// ---- payroll: staffing share index
(function(){
  const box=document.getElementById('c_pshare');box.innerHTML='';
  const W=cardW(box,620),H=340,m={l:40,r:118,t:10,b:32};
  const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':'Share of full-time workers indexed to Q1 2023'},box);
  const dates=PY.share.dates,ser=PY.share.series,lo=88,hi=110;
  const x=i=>m.l+i*(W-m.l-m.r)/(dates.length-1),y=v=>m.t+(hi-v)*(H-m.t-m.b)/(hi-lo);
  for(let v=lo;v<=hi;v+=2){el('line',{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),stroke:v===100?css('--us'):css('--rule'),'stroke-width':v===100?1.2:.6,'stroke-dasharray':v===100?'5 3':''},sv);el('text',{x:m.l-5,y:y(v)+4,'text-anchor':'end'},sv).textContent=v}
  dates.forEach((d,i)=>{if(d.endsWith('Q1'))el('text',{x:x(i),y:H-6,'text-anchor':'middle'},sv).textContent=d.slice(0,4)});
  const keys=Object.keys(ser).filter(k=>k!=='Metro X').concat(['Metro X']);
  keys.forEach(k=>{const ny=k==='Metro X';
    const pth=el('path',{d:ser[k].map((v,i)=>(i?'L':'M')+x(i)+','+y(v)).join(''),fill:'none',stroke:ny?css('--nyc'):css('--peer'),'stroke-width':ny?2.6:1.2},sv);el('title',{},pth).textContent=k});
  // end labels, nudged apart
  const ends=keys.map(k=>({k,v:ser[k].at(-1),yy:y(ser[k].at(-1))})).sort((a,b)=>a.yy-b.yy);
  for(let i=1;i<ends.length;i++)if(ends[i].yy-ends[i-1].yy<15)ends[i].yy=ends[i-1].yy+15;
  ends.forEach(e=>{const ny=e.k==='Metro X';const t=el('text',{x:W-m.r+6,y:e.yy+4,class:ny?'':'lab','font-weight':ny?'600':'400'},sv);t.textContent=`${e.k} ${e.v.toFixed(1)}`;if(ny)t.setAttribute('style','fill:'+css('--nyc'))});
})();
// ---- tier ladders: one panel per shopping trip, tiers left (cheaper) to right (pricier), shared y scale
(function(){
  const box=document.getElementById('c_tier');box.innerHTML='';
  const lo=-5,hi=10;
  LADDERS.forEach(L=>{
    const card=document.createElement('div');card.style.cssText=LADDER;box.appendChild(card);
    card.innerHTML=`<h4 style="${H4}">${L.name}</h4>`;
    const n=L.tiers.length,W=300,H=262,m={l:30,r:6,t:18,b:66};
    const s=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':L.name+' spending growth by tier'},card);
    const y=v=>m.t+(hi-v)*(H-m.t-m.b)/(hi-lo),gw=(W-m.l-m.r)/n,bw=Math.min(26,gw*0.3);
    for(let v=lo;v<=hi;v+=5){el('line',{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),stroke:v===0?css('--muted'):css('--rule')},s);el('text',{x:m.l-5,y:y(v)+4,'text-anchor':'end'},s).textContent=v+'%'}
    L.tiers.forEach((t,i)=>{const r=T[t.key],cx=m.l+gw*i+gw/2;
      [[r.nyc_626,css('--nyc'),-1],[r.us_626,css('--us'),1]].forEach(([v,c,side])=>{const x0=cx+(side<0?-bw-2:2);
        el('rect',{x:x0,y:Math.min(y(v),y(0)),width:bw,height:Math.abs(y(v)-y(0)),fill:c},s);
        const t2=el('text',{x:x0+bw/2,y:v>=0?y(v)-4:y(v)+12,'text-anchor':'middle',class:'lab','font-size':'10.5'},s);t2.textContent=fmt(v);if(side<0){t2.setAttribute('style','fill:'+css('--nyc'));t2.setAttribute('font-weight','600')}});
      el('text',{x:cx,y:H-m.b+16,'text-anchor':'middle',class:'lab','font-weight':'600'},s).textContent=t.label;
      t.chains.forEach((c,j)=>{el('text',{x:cx,y:H-m.b+30+j*11,'text-anchor':'middle','font-size':'9.5'},s).textContent=c});
    });
    if(L.arrow){el('text',{x:W-m.r,y:12,'text-anchor':'end','font-size':'10'},s).textContent='cheaper → pricier'}
    const p=document.createElement('p');p.style.cssText=TAKE;p.textContent=L.take;card.appendChild(p);
  });
})();

// ---- foot traffic: metro small multiples
(function(){
  const box=document.getElementById('c_ftmetro');box.innerHTML='';
  ['Restaurants','Hotels','Apparel stores','Fitness centers'].forEach(cat=>{
    const rows=F.metro.filter(r=>r.cat===cat).sort((a,b)=>b.yoy-a.yoy);
    const card=document.createElement('div');card.style.cssText=LADDER;box.appendChild(card);card.innerHTML=`<h4 style="${H4}">${cat}</h4>`;
    const W=300,rh=22,m={l:92,r:40,t:4,b:20},H=m.t+m.b+rows.length*rh;
    const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',role:'img','aria-label':cat+' change in visits per location by metro'},card);
    const lo=-6,hi=8,x=v=>m.l+(v-lo)*(W-m.l-m.r)/(hi-lo);
    [-6,-3,0,3,6].forEach(v=>{el('line',{x1:x(v),x2:x(v),y1:m.t,y2:H-m.b,stroke:v===0?css('--muted'):css('--rule')},sv);el('text',{x:x(v),y:H-5,'text-anchor':'middle'},sv).textContent=(v>0?'+':'')+v});
    rows.forEach((r,i)=>{const yc=m.t+i*rh+rh/2,ny=r.geo==='Metro X',us=r.geo==='US';
      const t=el('text',{x:m.l-6,y:yc+4,'text-anchor':'end',class:'lab'},sv);t.textContent=r.geo;if(ny||us)t.setAttribute('font-weight','600');
      el('rect',{x:x(Math.min(0,r.yoy)),y:yc-8,width:Math.abs(x(r.yoy)-x(0)),height:16,fill:ny?css('--nyc'):us?css('--us'):css('--peer')},sv);
      const lt=el('text',{x:r.yoy>=0?x(r.yoy)+4:x(0)+4,y:yc+4,class:ny?'':'lab'},sv);lt.textContent=fmt(r.yoy);if(ny){lt.setAttribute('style','fill:'+css('--nyc'));lt.setAttribute('font-weight','600')}});
  });
})();
// ---- core-city schematic tile map
(function(){
  const box=document.getElementById('c_map');box.innerHTML='';
  const mode=window.__mapMode||'idx';
  const W=330,cw=58,ch=27,ox=24,oy=8,H=oy+21*ch+10;
  const sv=el('svg',{viewBox:`0 0 ${W} ${H}`,width:'100%',style:'max-width:380px;display:block;margin:0 auto',role:'img','aria-label':'Schematic map of core-city ZIP codes'},box);
  const defs=el('defs',{},sv);const pat=el('pattern',{id:'hatch',width:5,height:5,patternUnits:'userSpaceOnUse',patternTransform:'rotate(45)'},defs);
  el('rect',{width:5,height:5,fill:css('--surface')},pat);el('line',{x1:0,y1:0,x2:0,y2:5,stroke:css('--peer'),'stroke-width':1.5},pat);
  const Z={};F.zips.forEach(z=>Z[z.zip]=z);
  const mix=(a,b,t)=>{const h=s=>s.match(/\w\w/g).map(x=>parseInt(x,16));const A=h(a.replace('#','')),B=h(b.replace('#',''));return 'rgb('+A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(',')+')'};
  const lowC=css('--surface'),hiC=css('--nyc'),negC=css('--neg'),posC=css('--pos');
  const fill=z=>{if(z.thin)return 'url(#hatch)';
    if(mode==='idx'){const t=Math.max(0,Math.min(1,(z.index-40)/(180-40)));return mix(css('--nyc-soft'),hiC,t)}
    const t=Math.max(-1,Math.min(1,z.yoy/8));return t>=0?mix(css('--surface'),posC,t):mix(css('--surface'),negC,-t)};
  // Park block
  el('rect',{x:ox+2*cw+2,y:oy+7*ch+2,width:cw-4,height:4*ch-4,fill:css('--rule'),rx:2},sv);
  el('text',{x:ox+2.5*cw,y:oy+9*ch+4,'text-anchor':'middle','font-size':'9'},sv).textContent='Park';
  TILES.forEach(([zip,c,r])=>{const z=Z[zip];if(!z)return;const x=ox+c*cw,y=oy+r*ch;
    const g=el('g',{},sv);el('rect',{x:x+1,y:y+1,width:cw-2,height:ch-2,fill:fill(z),stroke:css('--bg'),'stroke-width':1,rx:2},g);
    const val=mode==='idx'?Math.round(z.index):fmt(z.yoy);
    const dark=mode==='idx'?z.index>120:Math.abs(z.yoy)>5;
    const tc=!z.thin&&mode==='yoy'&&z.yoy>5?'#FFFFFF':css('--ink');
    el('text',{x:x+cw/2,y:y+11,'text-anchor':'middle','font-size':'8.5',style:'fill:'+tc,stroke:'none'},g).textContent=zip;
    el('text',{x:x+cw/2,y:y+22,'text-anchor':'middle','font-size':'9.5','font-weight':'600',style:'fill:'+tc,stroke:'none'},g).textContent=z.thin?'thin':val;
    el('title',{},g).textContent=`${zip} ${NB[zip]||''}: index ${Math.round(z.index)}, ${fmt(z.yoy)}% vs last year, ${z.stores} tracked locations`;});
  const key=document.getElementById('map_key');
  key.innerHTML=mode==='idx'?`<span>40</span><i style="display:inline-block;width:120px;height:8px;border-radius:100px;background:linear-gradient(90deg,${css('--nyc-soft')},${css('--nyc')})"></i><span>180+</span>`:`<span>−8%</span><i style="display:inline-block;width:120px;height:8px;border-radius:100px;background:linear-gradient(90deg,${css('--neg')},${css('--surface')},${css('--pos')})"></i><span>+8%</span>`;
  document.getElementById('map_title').textContent=mode==='idx'?'Visits per chain location by ZIP, indexed to core-city average (= 100)':'Change in visits per chain location by ZIP, last 4 quarters vs prior 4, %';
})();
fitWide();
}
// ---- chain table
(function(){
  const order=tierOrder;const rows=[...D.basket_entity].map(r=>({...r,tier:Object.keys(D.tierOf).length?D.tierOf[r.entity]:''}));
  rows.sort((a,b)=>order.indexOf(a.tier)-order.indexOf(b.tier)||b.nyc_share_cur-a.nyc_share_cur);
  const c=v=>`<td class="${v>=0?'pos':'neg'}">${fmt(v)}</td>`;
  let h='<table><thead><tr><th>Chain</th><th style="text-align:left">Tier</th><th>Metro X spend</th><th>US spend</th><th>Gap, pts</th><th>Metro X purchases</th><th>US purchases</th><th>Share of Metro X basket</th></tr></thead><tbody>';
  rows.forEach(r=>{h+=`<tr><td>${r.entity}</td><td class="tier">${r.tier}</td>${c(r.nyc_626)}${c(r.us_626)}${c(r.spend_gap)}${c(r.nyc_627)}${c(r.us_627)}<td>${r.nyc_share_cur.toFixed(1)}%</td></tr>`});
  document.getElementById('t_chain').innerHTML=h+'</tbody></table>';styleTable(document.getElementById('t_chain'));
})();

// ---- zip table + map toggle
(function(){
  const rows=F.zips.filter(z=>!z.thin).sort((a,b)=>b.index-a.index);
  const c=v=>`<td class="${v>=0?'pos':'neg'}">${fmt(v)}%</td>`;
  let h='<table><thead><tr><th>#</th><th style="text-align:left">ZIP</th><th style="text-align:left">Neighborhood</th><th>Index</th><th>Change</th><th>Locations</th></tr></thead><tbody>';
  rows.forEach((z,i)=>{h+=`<tr><td>${i+1}</td><td style="text-align:left">${z.zip}</td><td class="tier">${NB[z.zip]||''}</td><td>${Math.round(z.index)}</td>${c(z.yoy)}<td>${z.stores}</td></tr>`});
  const w=document.getElementById('t_zip');w.innerHTML=h+'</tbody></table>';styleTable(w);
  const set=m=>{window.__mapMode=m;document.getElementById('m_idx').classList.toggle('on',m==='idx');document.getElementById('m_yoy').classList.toggle('on',m==='yoy');paintToggle();draw()};paintToggle();
  document.getElementById('m_idx').onclick=()=>set('idx');document.getElementById('m_yoy').onclick=()=>set('yoy');
})();
function start(){
  draw();
  let t;addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(draw,150)});
}
// Redraw after a live update so charts added in a new version appear without a manual reload.
window.claude?.hot?.ready ? window.claude.hot.ready(start) : start();
})();

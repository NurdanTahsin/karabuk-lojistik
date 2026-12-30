'use strict';
const $=id=>document.getElementById(id), svg=$('canvas'), ns=svg.namespaceURI;
const colors=['var(--blue)','var(--red)'], types={hassas:['Eğitim ve sağlık','var(--school-zone)',[100,200]],konut:['Konut','var(--home-zone)',[50,100,200]],su:['Akarsu','var(--water-zone)',[100]]};
let code='K',type='hassas',radius=100,focus=-1,zoom=1,dx=0,dy=0,pan,unit;
const fmt=(v,n=2)=>v.toLocaleString('tr-TR',{minimumFractionDigits:n,maximumFractionDigits:n});
const create=(tag,parent,attrs={})=>{
 const e=document.createElementNS(ns,tag);
 for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);
 parent.append(e);return e;
};
const base=create('g',svg,{'fill-rule':'evenodd'}), topLayer=create('g',svg);
function path(id,fill,stroke,width){
 return create('path',base,{id,d:DATA.paths[id].join(''),fill,stroke,'stroke-width':width});
}
path('orman','var(--forest)','none',0);
path('konut','var(--housing)','none',0);
path('sanayi','var(--industry)','none',0);
path('yollar','none','var(--road)',.85);
path('ana','none','var(--main-road)',1.6);
path('su','none','var(--water)',2.2);
path('ray','none','var(--rail)',1.5).setAttribute('stroke-dasharray','4 4');
path('hassas_alan','var(--facility)','none',0);
const band=create('path',base,{'fill-opacity':.21,'stroke-opacity':.65,'stroke-width':1});
const routes=create('g',base,{fill:'none'});
const selected=create('path',base,{fill:'none',stroke:'var(--selected)','stroke-width':6,'stroke-dasharray':'2 7'});
function position(){
 const w=svg.clientWidth,h=svg.clientHeight;
 unit=Math.min((w-114)/9400,(h-140)/(code==='K'?6900:12700))*zoom;
 const x=w/2-10-4100*unit+dx,y=h/2+12-(code==='K'?2550:6350)*unit+dy;
 base.setAttribute('transform','translate('+x+' '+y+') scale('+unit+')');
 topLayer.replaceChildren();
 function point(a,b){return {x:x+unit*a,y:y+unit*b}}
 const labels=[[140,4880,'Karabük',16],[5250,-650,'Safranbolu',16],[440,6990,'KARDEMİR'],[1300,12500,'OSB'],[4520,980,'78-04'],[5380,3420,'D030'],[7260,1620,'D755']];
 for(const [a,b,t,size] of labels){
  const loc=point(a,b);
  if(loc.x<30||loc.x>w-30||loc.y<25||loc.y>h-24)continue;
  create('text',topLayer,{...loc,'font-size':size||12}).textContent=t;
 }
 if($('hassas_alan').style.display!=='none')for(const [a,b,t] of DATA.pins){
  const loc=point(a,b);
  const c=create('circle',topLayer,{cx:loc.x,cy:loc.y,r:zoom>1.3?4:2.9,fill:'var(--pin)',stroke:'var(--halo)','stroke-width':1});
  create('title',c).textContent=t;
 }
 for(const t of [code,'B']){
  const p=point(...DATA.points[t]);
  create('circle',topLayer,{cx:p.x,cy:p.y,r:13,stroke:'var(--halo)','stroke-width':2.5,fill:'var(--marker)'});
  create('text',topLayer,{x:p.x,y:p.y+4,style:'stroke:none;fill:var(--marker-text);font-size:12px'}).textContent=t;
 }
 const length=[5000,2000,1000,500,200,100,50].find(n=>n*unit<=115)||50;
 $('scale').style.width=length*unit+'px';
 $('scale').textContent=length>=1000?(length/1000)+' km':length+' m';
 if(window.drawTraffic)window.drawTraffic(point,w,h);
}
function render(){
 const rows=DATA.rows.filter(r=>r.senaryo===code);
 $('routes').replaceChildren();routes.replaceChildren();
 if(rows.length!==2){$('result').textContent='Veri değişti. Rota sayısını kontrol edin.';return}
 rows.forEach((r,i)=>{
  const btn=document.createElement('button');
  btn.className='row';btn.style.setProperty('--color',colors[i]);
  btn.setAttribute('aria-pressed',focus===i);
  btn.innerHTML='<b>'+r.rota+'</b>'+['78-04 üzerinden','D030 üzerinden'][i]+'<strong>'+fmt(r.km)+' km</strong>';
  btn.onclick=()=>{focus=focus===i?-1:i;render()};
  $('routes').append(btn);
  create('path',routes,{d:DATA.routes[r.rota],stroke:'var(--halo)','stroke-width':8});
 });
 for(const i of [0,1]){
  create('path',routes,{d:DATA.routes[code+i],stroke:colors[i],'stroke-width':4.5,
    'stroke-dasharray':i?'9 7':'none',opacity:focus===-1||focus===i?1:.16});
 }
 create('path',routes,{d:DATA.routes[code],stroke:focus<0?'var(--shared)':colors[focus],'stroke-width':4.5});
 if(type==='su' && $('buffer').checked)for(const cut of DATA.water.filter(r=>r.rota[0]===code)){
  create('path',routes,{d:cut.geometry,stroke:'#69f3fc','stroke-width':2.4});
 }
 for(const btn of $('tabs').children)btn.setAttribute('aria-pressed',btn.dataset.value===type);
 const [name,color,options]=types[type];
 if(!options.includes(radius))radius=100;
 $('radius').replaceChildren(...options.map(v=>new Option(v+' m',v,false,v===radius)));
 $('radius').disabled=options.length===1;
 const key=type+radius;
 band.setAttribute('d',DATA.paths[key][0]);band.setAttribute('fill',color);band.setAttribute('stroke',color);
 band.style.display=$('buffer').checked?'':'none';
 $('ray').style.display=$('rail').checked?'':'none';
 $('zone').textContent=radius+' m tampon';
 const lens=rows.map(r=>r[key+'_km']);
 $('bars').innerHTML=rows.map((r,i)=>'<div class="metric"><b style="color:'+colors[i]+'">'+r.rota+'</b><div class="track"><i style="background:'+colors[i]+';width:'+(100*lens[i]/Math.max(...lens,0.001))+'%"></i></div><strong>'+fmt(lens[i],3)+' km</strong><em>%'+fmt(r[key+'_pct'],1)+'</em></div>').join('');
 const delta=(lens[1]-lens[0])*1000;
 $('result').textContent=code+'1 rotası '+fmt((rows[1].km-rows[0].km)*1000,0)+' m daha uzun. '+name+' tamponunda kalan yol uzunluğu '+fmt(Math.abs(delta),0)+' m '+(delta<0?'azalıyor.':'artıyor.');
 $('png').href='sonuclar/'+(code==='K'?'karsilastirma':'genel')+'.png';
 if(window.updateTables)window.updateTables(rows);
 position();
}
function reset(){dx=dy=0;zoom=1;position()}
function magnify(f){
 const z=Math.max(1,Math.min(8,zoom*f));
 dx*=z/zoom;dy*=z/zoom;zoom=z;position()
}
$('date').textContent='OSM · '+DATA.date.split('-').reverse().join('.')+'   /   WGS 84 · UTM 36N';
$('origin').onchange=e=>{code=e.target.value;focus=-1;$('dismiss').click();reset();render()};
$('radius').onchange=e=>{radius=Number(e.target.value);render()};
$('rail').onchange=$('buffer').onchange=render;
for(const btn of $('tabs').children)btn.onclick=()=>{type=btn.dataset.value;render()};
$('about').onclick=()=>$('info').showModal();$('close').onclick=()=>$('info').close();
$('plus').onclick=()=>magnify(1.5);$('minus').onclick=()=>magnify(1/1.5);$('reset').onclick=reset;
svg.onpointerdown=e=>{pan=[e.clientX-dx,e.clientY-dy];svg.setPointerCapture(e.pointerId)};
svg.onpointermove=e=>{if(pan){dx=e.clientX-pan[0];dy=e.clientY-pan[1];position()}};
svg.onpointerup=svg.onlostpointercapture=()=>{pan=null};
new ResizeObserver(position).observe(svg);render();

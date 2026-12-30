'use strict';
const layers={ana:'Ana yollar',yollar:'Diğer yollar',konut:'Konut',sanayi:'Sanayi',su:'Akarsu',hassas_alan:'Eğitim ve sağlık',orman:'Orman'};
for(const [id,label] of Object.entries(layers)){
 const item=document.createElement('label'), input=document.createElement('input');
 input.type='checkbox';input.checked=true;input.id='layer-'+id;
 input.onchange=()=>{
  $(id).style.display=input.checked?'':'none';
  if(id==='su' && !input.checked && type==='su')$('buffer').checked=false;
  $('dismiss').click();render()
 };
 item.append(input,label);$('layerlist').append(item)
}
document.addEventListener('pointerdown',e=>{if(!$('layers').contains(e.target))$('layers').open=false});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){$('layers').open=false;$('dismiss').click()}});
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
function table(id,head,rows){
 $(id).innerHTML='<div class="scroll"><table><thead><tr>'+head.map(v=>'<th>'+v+'</th>').join('')+
 '</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
function profile(){
 const step=Number($('step').value),g=$('graph');
 const samples=DATA.samples.filter(r=>r.rota[0]===code && r.adim===step);
 const w=Math.max(g.clientWidth,260),h=226,valid=samples.filter(r=>r.kot_m!==null);
 const low=Math.floor(Math.min(...valid.map(r=>r.kot_m))/50)*50;
 const high=Math.ceil(Math.max(...valid.map(r=>r.kot_m))/50)*50;
 const last=Math.max(...samples.map(r=>r.mesafe_m));
 const x=v=>45+v/last*(w-72), y=z=>h-32-(z-low)/(high-low)*(h-56);
 g.setAttribute('viewBox',[0,0,w,h].join(' '));g.replaceChildren();
 function text(a,b,t){create('text',g,{x:a,y:b,'text-anchor':'middle',fill:'var(--muted)','font-size':11}).textContent=t}
 for(let z=low;z<=high;z+=high-low>300?100:50){
  create('line',g,{x1:42,y1:y(z),x2:w-18,y2:y(z),stroke:'var(--line)'});text(19,y(z)+4,z);
 }
 text(22,12,'m');text(w-11,h-3,'km');
 const count=w<500?3:6;
 for(let j=0;j<=count;j++)text(x(last*j/count),h-13,fmt(last*j/count/1000,1));
 for(const i of [0,1]){
  let d='',pen=false;
  for(const r of samples.filter(r=>r.rota===code+i)){
   if(r.kot_m===null){pen=false;continue}
   d+=(pen?'L':'M')+x(r.mesafe_m)+','+y(r.kot_m);pen=true
  }
  create('path',g,{d,fill:'none',stroke:colors[i],'stroke-width':2.6,'stroke-dasharray':i?'7 4':'none'})
 }
 $('linekey').innerHTML='<b style="color:'+colors[0]+'">━ '+code+'0</b>　<b style="color:'+colors[1]+'">┄ '+code+'1</b> · Yüzey yüksekliği';
 table('grades',['Rota','Geçerli mesafe','Ort. mutlak eğim','Yükselme'],DATA.stats.filter(r=>r.rota[0]===code && r.adim===step)
 .map(r=>[r.rota,fmt(r.gecerli_m/1000)+' km','%'+fmt(r.ort_mutlak_pct),fmt(r.yukselme_m,0)+' m']))
}
function trafficRows(){
 const year=Number($('year').value);
 const rows=DATA.traffic.filter(r=>r.yil===year).map(r=>[
  '<a href="'+r.url+'" target="_blank" rel="noopener">'+r.kod+' / '+r.dilim+' ↗</a><br>'+r.kesim_km+' km',r.yontem,fmt(r.kamyon,0),fmt(r.cekici_romork,0),fmt(r.toplam,0)]);
 if(year===2025)rows.push(['78-04 / 0','—','—','—','—']);
 $('missing-traffic').hidden=year!==2025;
 table('trafficrows',['Kesim / dilim','Yöntem','Kamyon','Römorklu','Toplam'],rows)
}
window.drawTraffic=(point,w,h)=>{
 const on=$('traffic').checked;
 $('mapnote').textContent=on?'Taşıt/gün · Temsili konum'+($('year').value==='2023'?' · * tahmin':''):type==='su'&&$('buffer').checked?'Turkuaz iz · Suya yakın yol':'Yol bilgisi için çizgiye dokun';
 if(!on)return;
 const coords=[];
 for(const t of DATA.traffic.filter(t=>String(t.yil)===$('year').value)){
  const p=point(...t.geometry);
  if(p.x<0||p.y<0||p.x>w||p.y>h)continue;
  const a=Math.min(w-62,Math.max(62,p.x+(t.kod==='755-03'?-48:22)));
  let b=Math.min(h-65,Math.max(84,p.y-22));
  while(coords.some(([x,y])=>Math.abs(a-x)<109&&Math.abs(b-y)<40))b+=41;
  coords.push([a,b]);
  const group=create('g',topLayer,{});
  create('line',group,{x1:p.x,y1:p.y,x2:a,y2:b,stroke:'var(--marker)'});
  create('circle',group,{cx:p.x,cy:p.y,r:4,fill:'var(--marker)',stroke:'var(--halo)'});
  create('rect',group,{x:a-51,y:b-18,width:102,height:36,rx:7,fill:'var(--marker)'});
  for(const [off,val] of [[-4,t.kod+' / '+t.dilim],[11,fmt(t.toplam,0)+(t.yontem==='Tahmin'?' *':'')]]){
   create('text',group,{x:a,y:b+off,style:'stroke:none;fill:var(--marker-text);font-size:'+(off<0?10:13)+'px'}).textContent=val;
  }
 }
};
window.updateTables=rows=>{
 $('pair').textContent=rows.map(r=>r.rota).join('  /  ');
 const list=[['Toplam','km'],['Konut · 50 m','konut50_km'],['Konut · 100 m','konut100_km'],['Konut · 200 m','konut200_km'],['Eğitim ve sağlık · 100 m','hassas100_km'],['Eğitim ve sağlık · 200 m','hassas200_km'],['Akarsu · 100 m','su100_km'],['Ağır taşıt etiketi eksik','hgv_belirsiz_km']];
 table('comparetable',['Uzunluk (km)',code+'0',code+'1','Fark (m)'],list.map(([name,k])=>{
  const d=(rows[1][k]-rows[0][k])*1000;
  return [name,fmt(rows[0][k],3),fmt(rows[1][k],3),(d>0?'+':'')+fmt(d,0)]
 }));
 const change=v=>v===0?'değişmiyor':fmt(Math.abs(v),0)+' m '+(v<0?'azalıyor':'artıyor');
 const housing=r=>change(1000*(rows[1]['konut'+r+'_km']-rows[0]['konut'+r+'_km']));
 $('sensitivity').textContent='Alternatifte konutlara yakın yol uzunluğu 100 m eşiğinde '+housing(100)+', 200 m eşiğinde '+housing(200)+'.';
 const [baseNet,wideNet]=DATA.networks.filter(v=>v.senaryo===code);
 $('network-note').textContent='Ağ seçiminin etkisi · Üçüncül yolların tümünü de aday sayınca '+
  (wideNet.osm_yol_sirasi===baseNet.osm_yol_sirasi?'en kısa yol değişmiyor.':
   'en kısa yol '+fmt(baseNet.uzunluk_m/1000,3)+' km’den '+fmt(wideNet.uzunluk_m/1000,3)+' km’ye düşüyor. Konutların 100 m çevresindeki bölüm '+change(wideNet.konut100_m-baseNet.konut100_m)+'.')+
  ' Bu ek deneyde ağır taşıt uygunluğu doğrulanmadı.';
 table('waterrows',['Rota','Akarsu','Başlangıç (km)','Bitiş (km)','Metre','Yol yapısı'],DATA.water.filter(r=>r.rota[0]===code).map(r=>[r.rota,esc(r.akarsu),fmt(r.baslangic_m/1000,3),fmt(r.bitis_m/1000,3),fmt(r.metre,0),esc(r.yol_yapisi)]));
 trafficRows();if(!$('profile').hidden)profile();
};
function pane(id){
 for(const b of document.querySelectorAll('[data-pane]')){
  const active=b.dataset.pane===id;
  b.setAttribute('aria-pressed',active);$(b.dataset.pane).hidden=!active;
 }
 if(id==='profile')profile()
}
for(const b of document.querySelectorAll('[data-pane]'))b.onclick=()=>pane(b.dataset.pane);
$('showprofile').onclick=()=>{pane('profile');$('analysis').scrollIntoView()};
$('step').onchange=profile;
new ResizeObserver(()=>{if(!$('profile').hidden)profile()}).observe($('analysis'));
$('tableyear').onchange=$('year').onchange=e=>{
 $('tableyear').value=$('year').value=e.target.value;
 $('traffic').checked=true;trafficRows();position()
};
$('traffic').onchange=position;
$('maptraffic').onclick=()=>{$('traffic').checked=true;position();$('map').scrollIntoView({block:'center'})};
$('mapwater').onclick=()=>{type='su';radius=100;$('traffic').checked=false;$('buffer').checked=true;
 $('layer-su').checked=true;$('su').style.display='';render();$('map').scrollIntoView({block:'center'})};
$('dismiss').onclick=()=>{$('roadinfo').hidden=true;selected.removeAttribute('d')};
const parts=DATA.roads.map(r=>r.geometry.slice(1).split(' ').map(s=>s.split(',').map(Number)));
let start;
svg.addEventListener('pointerdown',e=>start=[e.clientX,e.clientY]);
svg.addEventListener('pointerup',e=>{
 if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5)return;
 const {x,y}=new DOMPoint(e.clientX,e.clientY).matrixTransform(base.getScreenCTM().inverse());
 let best=11/unit,hit;
 DATA.roads.forEach((r,j)=>{
  if($(r.aday?'ana':'yollar').style.display==='none')return;
  const pts=parts[j];
  for(let i=1;i<pts.length;i++){
   const [a,b]=pts[i-1],dx=pts[i][0]-a,dy=pts[i][1]-b;
   const t=Math.min(1,Math.max(0,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1)));
   const dist=Math.hypot(x-a-t*dx,y-b-t*dy);
   if(dist<best){best=dist;hit=r}
  }
 });
 if(!hit){$('dismiss').click();return}
 selected.setAttribute('d',hit.geometry);
 const h=hit;
 $('roadinfo').hidden=false;
 $('roadtext').innerHTML='<b>'+esc(h.ad||h.ref||'Adsız yol')+'</b><br>'+esc(h.ref)+' · '+esc(h.sinif)+' · '+(h.yon==='no'?(h.yon_etiketi==='etiket yok'?'Çift yön varsayımı':'Çift yön'):'Tek yön')+
 '<br>Ağır taşıt izni (HGV) · '+esc(h.hgv)+'<br>Ağırlık / yükseklik / genişlik · '+[h.maxweight,h.maxheight,h.maxwidth].map(v=>esc(v||'—')).join(' / ')+
 '<br>— Kayıt yok. Geçiş koşulları teyit edilmeli.<br><a target="_blank" rel="noopener" href="https://www.openstreetmap.org/way/'+h.osm_id+'">OSM '+h.osm_id+' ↗</a>';
});
pane('compare');render();

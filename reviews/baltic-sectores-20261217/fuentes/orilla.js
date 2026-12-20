// Plano local de los cinco encuadres con oleaje. Las cotas del WRP se interpolan sobre sus dos caras por celda.
const orilla=(()=>{
 const drop=$('oleaje'), c=$('rMap'),ctx=c.getContext('2d',{alpha:false,willReadFrequently:true}),w=c.width,h=c.height;
 const dibujo=ctx.createImageData(w,h),altura=new Float32Array(w*h),sombra=new Float32Array(w*h);
 const rel=q=>[(q[0]-datos.origen[0])*10,(datos.origen[1]-q[1])*10];
 let datos,toma,modo='actual';
 function frag(a,b,x){return a+(b-a)*clamp(x,0,1)}
 function campo(){
  const grid=datos[modo];
  for(let j=0,k=0;j<h;j++){
   const r=(j+.5)/60, y=Math.floor(r),z=r-y;
   for(let i=0;i<w;i++,k++){
    const u=(i+.5)/60,x=Math.floor(u),v=u-x,a=grid[y][x],b=grid[y+1][x+1],m=Math.min(v,z);
    altura[k]=a*(1-Math.max(v,z))+b*m+grid[y][x+1]*Math.max(0,v-z)+grid[y+1][x]*Math.max(0,z-v);
   }
  }
  for(let i=0;i<h;i++)for(let j=0;j<w;j++){
   const k=i*w+j;
   const a=altura[k-Math.min(i,8)*w-Math.min(j,8)],b=altura[k+Math.min(h-i-1,8)*w+Math.min(w-j-1,8)];
   sombra[k]=clamp((b-a)*23,-29,25);
  }
 }
 function plano(y){
  ctx.reset();const px=dibujo.data;
  for(let i=0,k=0;i<altura.length;i++,k+=4){
   const t=altura[i],z=y-t,u=Math.sqrt(Math.min(1,Math.abs(z)*.52)),a=sombra[i];
   if(z>0){
    px[k]=frag(178,26,u)+a*.35;px[k+1]=frag(224,90,u)+a*.4;px[k+2]=frag(218,114,u)+a*.45;
    if(z<.009){px[k]=236;px[k+1]=248;px[k+2]=234}
   }else{
    px[k]=frag(237,111,u)+a;px[k+1]=frag(221,138,u)+a;px[k+2]=frag(174,96,u)+a;
   }
   px[k+3]=255
  }
  ctx.putImageData(dibujo,0,0);
  ctx.save();
  for(const [j,i]of datos.humedal){
   ctx.save();ctx.beginPath();ctx.rect(i*60-30,j*60-30,60,60);ctx.clip();
   ctx.strokeStyle='#253d1d8a';ctx.lineWidth=2.4;ctx.beginPath();
   for(let n=-60;n<=60;n+=10){ctx.moveTo(i*60+n-30,j*60-30);ctx.lineTo(i*60+n+30,j*60+30)}
   ctx.stroke();ctx.restore()
  }
  const p=rel(datos.camara),q=rel(datos.extremo);
  ctx.translate(...p);ctx.rotate(Math.atan2(q[1]-p[1],q[0]-p[0]));ctx.lineCap='round';ctx.lineJoin='round';
  ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(280,0);ctx.lineTo(257,-13);ctx.moveTo(280,0);ctx.lineTo(257,13);
  ctx.strokeStyle='#1b332f';ctx.lineWidth=11;ctx.stroke();ctx.strokeStyle='#fff7e2';ctx.lineWidth=5;ctx.stroke();
  ctx.beginPath();ctx.arc(0,0,16,0,Math.PI*2);ctx.fillStyle='#ff8832';ctx.fill();ctx.strokeStyle='#17362d';ctx.lineWidth=5;ctx.stroke();ctx.restore();
  ctx.fillStyle='#0c332fde';ctx.beginPath();ctx.roundRect(24,h-86,244,60,10);ctx.fill();
  ctx.lineWidth=4;ctx.strokeStyle='#fffce7';ctx.beginPath();ctx.moveTo(44,h-65);ctx.lineTo(44,h-48);ctx.lineTo(144,h-48);ctx.lineTo(144,h-65);ctx.stroke();
  ctx.fillStyle='#fffce7';ctx.font='600 29px Segoe UI,sans-serif';ctx.fillText('10 m',166,h-46);
  ctx.fillStyle='#0c332fde';ctx.beginPath();ctx.roundRect(w-110,24,84,66,10);ctx.fill();ctx.fillStyle='#fffce7';ctx.fillText('N ↑',w-94,67);
 }
 function corte(y){
  const a=datos[modo==='actual'?'perfil':'previo'],f=$('rCut'),b=f.getContext('2d');
  const top=Math.max(1,...datos.perfil,...datos.previo)+.22,low=Math.min(.52,...datos.perfil,...datos.previo)-.16;
  const X=j=>34+j*894/560,Y=t=>8+145*(top-t)/(top-low);
  b.clearRect(0,0,960,220);b.fillStyle='#eeeada';b.fillRect(0,0,960,220);
  b.fillStyle='#90c9cf';b.fillRect(34,Y(y),894,154-Y(y));b.strokeStyle='#27667b';b.lineWidth=3;
  b.beginPath();b.moveTo(34,Y(y));b.lineTo(928,Y(y));b.stroke();
  b.beginPath();b.moveTo(34,154);for(let j=0;j<a.length;j++)b.lineTo(X(j),Y(a[j]));b.lineTo(928,154);b.closePath();b.fillStyle='#b9c296';b.fill();
  b.beginPath();for(let j=0;j<a.length;j++)b.lineTo(X(j),Y(a[j]));b.lineWidth=4;b.strokeStyle='#565635';b.stroke();
  b.beginPath();b.arc(34,Y(a[0]),9,0,Math.PI*2);b.fillStyle='#fb8b2f';b.fill();b.lineWidth=3;b.strokeStyle='#303c2c';b.stroke();
  b.fillStyle='#243b30';b.font='500 24px Segoe UI, sans-serif';
  for(let j=0;j<=4;j++){b.textAlign=j==0?'left':j===4?'right':'center';b.fillText(j*7+' m',X(j*140),198)}
  const fondo=y-Math.min(...a),d=a.findIndex(v=>y>v);
  $('rResult').textContent=d<0?'El tramo queda seco.':'Agua a '+num(.05*d,2)+' m del jugador. Profundidad máxima en el corte de '+num(fondo,2)+' m.';
 }
 function mostrar(){
  const n=Number($('rLevel').value),y=n/100;
  for(const b of drop.querySelectorAll('[data-rv]'))b.setAttribute('aria-pressed',String(b.dataset.rv===modo));
  for(const b of drop.querySelectorAll('[data-rh]'))b.setAttribute('aria-pressed',String(+b.dataset.rh===n));
  $('rValue').textContent=num(y,2)+' m';
  $('rLevel').setAttribute('aria-valuetext',num(y,2)+' metros');plano(y);corte(y);
  let txt='La flecha recorre 28 m desde la posición de la cámara. Cambia la cota del agua y alterna entre los dos terrenos para ver dónde se desplaza la orilla.';
  if(datos.paso){
   const v=datos.paso[modo].umbral;
   txt=(y>v?'El agua comunica ambos lados del bajo.':'La franja del humedal separa las dos pozas.')+' El paso se abre por encima de '+num(v,4)+' m. Queda fuera del corredor de lanchas.';
  }
  $('rText').textContent=txt;
 }
 $('rLevel').oninput=mostrar;$('rClose').onclick=()=>drop.close();
 for(const b of drop.querySelectorAll('[data-rv]'))b.onclick=()=>{modo=b.dataset.rv;campo();mostrar()};
 for(const b of drop.querySelectorAll('[data-rh]'))b.onclick=()=>{$('rLevel').value=b.dataset.rh;mostrar()};
 return function(id){
  datos=db.oleaje.fotos[id];toma=get(id,shots);modo='actual';
  $('rTitle').textContent=toma.titulo;$('rLocation').textContent='Orillas del golfo  ·  '+id+'  ·  '+pos(toma.p);
  $('rPhoto').src=toma.tomas[0].full;$('rPhoto').alt='Vista real en DayZ · '+toma.titulo;
  $('rCredit').textContent='La foto corresponde al mapa '+db.pin.slice(0,8)+'. Los controles cambian el plano y el perfil. El nivel exacto del agua al tomar la foto se desconoce.';
  $('rLevel').value=75;campo();mostrar();drop.showModal();drop.scrollTop=0
 }
})();

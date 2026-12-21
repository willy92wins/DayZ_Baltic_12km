// Prueba del fichero HTML local y contacto de las fotografías. Solo lee las imágenes del álbum ya comprobado.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const [pagina,dest,modo='prueba',seleccion='']=process.argv.slice(2);
const work=path.resolve('E:/codex-tmp/baltic-once-2112');
const target=path.resolve(dest);
assert(target.startsWith(work+path.sep)&&path.basename(pagina).endsWith('.html'));
assert(['prueba','estudio','juego','final','referencias','cambios'].includes(modo));
function output(name){assert(/^[a-zA-Z0-9._-]+$/.test(name));return path.join(target,name)}
async function iniciar(){
 fs.mkdirSync(dest,{recursive:true});
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,
 args:['--disable-background-networking','--disable-sync','--no-default-browser-check','--no-first-run']});
 try{
 for(const ancho of (modo==='prueba'||modo==='final'||modo==='cambios'?[1440,390]:[1440])){
 const pg=await b.newPage({viewport:{width:ancho,height:ancho>500?958:844},offline:true,deviceScaleFactor:1});
 let errores=[];
 pg.on('pageerror',e=>errores.push(e.message));
 pg.on('requestfailed',q=>errores.push(q.url().split('/').pop().slice(0,125)));
 await pg.goto(pathToFileURL(pagina).href,{timeout:150000});
 if(modo==='cambios'){
  await pg.waitForFunction(()=>document.getElementById('fin').naturalWidth>0);
  assert.equal(await pg.locator('#lista option').count(),11);
  for(let j=0;j<11;j++){
   await pg.locator('#lista').selectOption({index:j});
   const ok=await pg.evaluate(async()=>{
    const imgs=[...document.querySelectorAll('figure img')];
    await Promise.all(imgs.map(el=>el.decode()));
    return imgs.length===2&&imgs[0].src!==imgs[1].src&&imgs.every(el=>el.naturalWidth===1600&&el.naturalHeight===900)&&document.documentElement.scrollWidth<=innerWidth+1;
   });
   assert(ok);
  }
  await pg.locator('#next').click();
  assert.equal(await pg.locator('#lista').inputValue(),'0');
  await pg.locator('#bAntes').click();assert.equal(await pg.locator('#control').inputValue(),'100');
  await pg.locator('#bDespues').click();assert.equal(await pg.locator('#control').inputValue(),'0');
  await pg.locator('#bCorte').click();await pg.locator('#control').focus();await pg.keyboard.press('ArrowRight');
  assert.equal(await pg.locator('#control').inputValue(),'51');
  await pg.screenshot({path:output('Corte-'+ancho+'.png')});
  await pg.locator('#bDoble').click();
  assert(!(await pg.locator('#control').isVisible()));
  assert(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  await pg.screenshot({path:output('Paralelo-'+ancho+'.png'),fullPage:true});
  assert.equal(errores.length,0);await pg.close();
  console.log(ancho,'11 pares, originales, corte y paralelo comprobados');continue;
 }
 await pg.waitForFunction(()=>document.querySelector('main article img')?.naturalWidth>0);
 const datos=await pg.evaluate(()=>({n:sitios.length,total:fotos.length,refs:sitios.map(t=>t.ref),filtros:[...document.querySelectorAll('.filters button')].map(e=>e.dataset.tipo),tipos:fotos.map(e=>e.tipo)}));
 assert(datos.n>0);if(modo==='final')assert.equal(datos.n,11);
 if(['prueba','final'].includes(modo)){
  await pg.evaluate(async()=>{await document.fonts.ready;await document.getElementById('mapimage').decode()});
  await pg.screenshot({path:output('Vista-'+ancho+'.png')});
  const desborde=async()=>await pg.evaluate(()=>({ancho:document.documentElement.scrollWidth,
    mal:[...document.querySelectorAll('body *')].filter(e=>e.offsetWidth&&(!e.closest('dialog')||e.closest('dialog').open)&&e.getBoundingClientRect().right>innerWidth+2).slice(0,5).map(e=>e.outerHTML.slice(0,60))}));
  for(const grupo of datos.filtros){
   let card=pg.locator('#filters [data-tipo="'+grupo+'"]');await card.click();
   let filas=await pg.locator('.postales button.imagen').count();
   assert.equal(filas,grupo==='todas'?datos.total:datos.tipos.filter(a=>a===grupo).length);
   let check=await desborde();assert.equal(check.ancho,ancho,JSON.stringify(check));assert.equal(check.mal.length,0,JSON.stringify(check));
  }
  await pg.locator('#filters [data-tipo="todas"]').click();
  assert.equal(await pg.locator('article .pasos').count(),datos.n);
  if(modo==='final'){
   const cifras=await pg.locator('article .pasos .nota strong').allTextContents();
   assert.equal(cifras.length,11);
   assert(cifras.every(t=>t.endsWith(' %') && parseFloat(t)>0 && parseFloat(t)<=100));
  }
  let muestra=pg.locator('article .pasos').first();
  await muestra.locator('summary').click();assert.equal(await muestra.locator('polyline').count(),2);
  assert.equal((await desborde()).ancho,ancho);
  await muestra.screenshot({path:output('Paso-'+ancho+'.png')});await muestra.locator('summary').click();
  await pg.locator('#geo').click();await pg.waitForSelector('#mapa[open]');
  assert.equal(await pg.locator('.pin').count(),datos.n);
  await pg.screenshot({path:output('Mapa-'+ancho+'.png')});
  await pg.locator('#indice button').last().click();
  assert((await pg.url()).endsWith('#'+datos.refs.at(-1)));
  await pg.locator('#ir').selectOption(datos.refs[0]);
  await pg.locator('.imagen').first().click();await pg.waitForSelector('#light[open]');
  await pg.keyboard.press('ArrowLeft');assert((await pg.locator('#counter').innerText()).startsWith(String(datos.total).padStart(2,'0')));
  await pg.keyboard.press('ArrowRight');await pg.locator('#compare').click();
  await pg.evaluate(async()=>{await Promise.all([$('full').decode(),$('right').decode()])});
  assert((await pg.locator('#right').isVisible()));
  await pg.screenshot({path:output('Comparacion-'+ancho+'.png')});
  if(datos.tipos.includes('juego')){
   const cambio=pg.locator('#changePair'), pareja=pg.locator('#right');
   let inicial=await pareja.getAttribute('src');assert(await cambio.isVisible());await cambio.click();
   assert.notEqual(await pareja.getAttribute('src'),inicial);await cambio.click();assert.equal(await pareja.getAttribute('src'),inicial);
  }else{assert(!(await pg.locator('#changePair').isVisible()))}
  let antes=await pg.locator('#download').getAttribute('download');
  await pg.locator('#other').click();assert.notEqual(antes,await pg.locator('#download').getAttribute('download'));
  await pg.locator('#zoom').click();assert((await pg.locator('#rectangle').getAttribute('class')).includes('zoom'));
  await pg.keyboard.press('Escape');assert.equal(await pg.locator('dialog[open]').count(),0);
  let all=await pg.evaluate(async()=>{let n=0;for(let s of fotos){let a=new Image();a.src=link(s.id);await a.decode();if(a.naturalWidth===s.px[0]&&a.naturalHeight===s.px[1])n++}return n});
  assert.equal(all,datos.total);console.log('Pantalla',ancho,'sitios',datos.n,'originales',all,'filtros',datos.filtros.join(','),'sin desbordar');
 }
 if(ancho>500&&modo!=='prueba'){
  await pg.evaluate(()=>{obs.disconnect();for(const obj of fotos)link(obj.id);document.body.replaceChildren();let style=document.createElement('style');style.textContent='body{background:#e8e8df;width:100vw;margin:0;padding:24px;display:grid;grid-template-columns:repeat(var(--cols),minmax(0,1fr));gap:15px 16px}figure{display:flex;flex-direction:column;justify-content:center;min-width:0;margin:0}figure>img{display:block;width:100%;height:auto;object-fit:contain;aspect-ratio:var(--ratio);background:#d7dbd5}figcaption{display:flex;align-items:baseline;gap:12px;padding:8px 0 2px;font:18px/1.26 Arial}figcaption span{font:600 16px/1.15 Consolas,monospace;color:#a74125}figcaption i{font-style:normal;text-align:right;font-size:13px;color:#496461;margin-left:auto}aside{background:#133939;color:#edf0e6;padding:22px 27px;display:flex;flex-direction:column;align-items:flex-start;justify-content:center}aside b{font:normal 62px/.98 Georgia,serif;letter-spacing:-.05em}aside em{font:normal 32px/1.13 Georgia,serif;margin:3px 0 18px}aside small{color:#e4b976;letter-spacing:.1em}aside hr{border:0;border-top:1px solid #759490;width:100%;margin:16px 0}aside p{font:16px/1.4 Arial}';document.head.append(style);});
  async function hoja(codigo,tipo,col,anchoHoja,nombre){
   await pg.setViewportSize({width:anchoHoja,height:400});
   let altura=await pg.evaluate(async({codigo,tipo,col})=>{
    document.body.replaceChildren();
    document.body.style.setProperty('--cols',col);
    document.body.style.setProperty('--ratio',tipo==='ref'?'3/2':'16/9');
    const textos={modelo:'Modelos 3D',juego:'En DayZ',ref:'Referencias'};
    let imgs=[],piezas=codigo?sitios.filter(t=>t.ref===codigo):sitios;
    let n=0;
    for(const s of piezas){
     let a=fotos.filter(t=>t.ref===s.ref&&t.tipo===tipo);
     if(!a.length)continue;
     if(!codigo)a=a.slice(0,1);
     if(!n&&(!codigo||a.length%2===1)){
      let titulo=fabricar('aside');titulo.append(fabricar('small','','BALTIC   /   '+(codigo||db.edicion)),fabricar('hr'),fabricar('b','',codigo?s.lugar:'Once lugares'),fabricar('em','',textos[tipo]),fabricar('p','',codigo?s.titulo:tipo==='juego'?'Nueve edificios, una báscula y un colmenar.':tipo==='ref'?'Láminas de partida generadas antes del modelado.':'Vista de los modelos en el estudio de Blender.'));
      document.body.append(titulo);
     }
     for(const p of a){
      let cont=fabricar('figure'),e=fabricar('img'),f=fabricar('figcaption');
      e.src=link(p.id);imgs.push(e.decode());cont.append(e);
      f.append(fabricar('span','',num(codigo?p.orden:sitios.indexOf(s)+1)),document.createTextNode(codigo?p.nombre:s.lugar),fabricar('i','',codigo?labels[p.tipo]:s.ref));cont.append(f);document.body.append(cont);n++;
     }
    }
    await Promise.all(imgs);await document.fonts.ready;
    return document.body.scrollHeight;
   },{codigo,tipo,col});
   assert(altura>250&&altura<6600);await pg.setViewportSize({width:anchoHoja,height:altura});
   await pg.screenshot({path:output(nombre+'.jpg'),quality:94,type:'jpeg',fullPage:true,timeout:60000});
  }
  let tipos=modo==='final'?['juego','modelo','ref']:modo==='estudio'?['modelo']:modo==='juego'?['juego']:['ref'];
  for(const tipo of tipos){
   if(!seleccion&&datos.n===11)await hoja(null,tipo,3,1792,'Baltic-'+tipo);
   if(tipo==='ref')continue;
   for(const ref of datos.refs){if(seleccion&&!seleccion.split(',').includes(ref))continue;await hoja(ref,tipo,2,1536,ref+'-'+tipo)}
  }
 }
 if(errores.length)throw Error(errores.slice(0,4).join(' / '));
 await pg.close();
 }
 }finally{await b.close()}
}
iniciar().catch(e=>{console.error(e.stack.slice(0,900));process.exitCode=1;});

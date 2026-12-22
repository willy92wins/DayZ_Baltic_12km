// Prueba del atlas local sin red en escritorio y móvil. Capturas del lienzo real.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const [pagina,dest,modo='corto']=process.argv.slice(2);
const work=path.resolve('E:/codex-tmp/baltic-once-2112');
const target=path.resolve(dest);
assert(target.startsWith(work+path.sep)&&path.basename(pagina).endsWith('.html'));
assert(['corto','todos','final'].includes(modo));
const file=name=>path.join(target,name);
async function test(){
 fs.mkdirSync(dest,{recursive:true});
 const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,
 args:['--disable-background-networking','--disable-sync','--no-default-browser-check','--no-first-run']});
 try{
 for(const [w,h]of [[1440,940],[390,844]]){
  const pg=await b.newPage({viewport:{width:w,height:h},offline:true,deviceScaleFactor:1});
  let errores=[];
  pg.on('pageerror',e=>{errores.push(e.message);console.error(e.message.slice(0,200))});
  pg.on('requestfailed',q=>errores.push(q.url().split('/').pop().slice(0,125)));
  pg.on('console',e=>{if(e.type()==='error')console.error(e.text().slice(0,180))});
  await pg.goto(pathToFileURL(pagina).href,{timeout:120000});
  await pg.waitForFunction(()=>!!document.querySelector('#gl').dataset.ref||!document.querySelector('#note').hidden,null,{timeout:30000});
  if(await pg.locator('#note').isVisible())throw Error(await pg.locator('#note').innerText());
  const refs=await pg.evaluate(()=>sites.map(s=>s.ref));
  assert.equal(refs.length,11);assert.equal(await pg.locator('.pin').count(),11);
  const fixture=async name=>await pg.screenshot({path:file(name+'-'+w+'.jpg'),quality:90});
  await fixture('Inicio');
  const wait=async ref=>{
   await pg.waitForFunction(k=>document.querySelector('#gl').dataset.ref===k,ref);
   const audit=await pg.evaluate(()=>{
    let p=new Uint8Array(4),result=[];
    for(let i=1;i<=5;i++)for(let j=1;j<=5;j++){
     gl.readPixels(Math.floor(cv.width*i/6),Math.floor(cv.height*j/6),1,1,gl.RGBA,gl.UNSIGNED_BYTE,p);result.push(p.slice(0,3).join())
    }
    return {width:document.documentElement.scrollWidth,err:gl.getError(),n:new Set(result).size,drawn:(mesh.stop-mesh.ground)/3,wanted:site.caras,position:location.hash};
   });
   assert(audit.n>=3&&audit.width===w&&!audit.err&&audit.drawn===audit.wanted&&audit.position==='#'+ref,JSON.stringify(audit));
  };
  const jobs=modo==='corto'?['TO01','PE01','AL01']:refs;
  for(let k of jobs){
   if(w<500){await pg.locator('#toggleMap').click();if(k==='TO01')await fixture('Mapa')}
   await pg.locator('.pin[data-id="'+k+'"]').click({timeout:4200});
   await wait(k);
   if(w>500||k==='AL01')await fixture(k);
   await pg.locator('#route').click();
   await pg.waitForFunction(()=>view==='plan'&&showRoute&&!frame);
   if(w>500||k==='TO01')await fixture(k+'-corte');
   await pg.locator('#gl').focus();await pg.keyboard.press('ArrowDown');await pg.keyboard.press('+');
   await pg.locator('#cut').focus();await pg.keyboard.press('ArrowUp');
   assert(await pg.evaluate(()=>view==='manual'&&scale>1&&el<Math.PI/2));
   await pg.locator('#whole').click();
   if(modo==='final'){
    await pg.locator('#game').click();
    assert.equal(await pg.locator('#shots button').count(),4);
    for(let n=0;n<4;n++){
     await pg.locator('#shots button').nth(n).click();
     const dims=await pg.evaluate(async ()=>{await $('photo').decode();return [$('photo').naturalWidth,$('photo').naturalHeight,$('save').download,document.documentElement.scrollWidth]});
     assert.deepEqual(dims,[1600,900,k+'-V'+String(refs.indexOf(k)*4+n+1).padStart(2,'0')+'.jpg',w]);
     assert(await pg.evaluate(()=>[...document.querySelectorAll('#photo,#shots button')].every(e=>{
      const r=e.getBoundingClientRect();return r.width>65 && r.height>35 && r.left>=0 && r.right<=innerWidth;
     })));
    }
    if(k==='PE01')await fixture('En-DayZ');
    await pg.locator('#wide').click();await pg.locator('#more').click();await pg.keyboard.press('ArrowLeft');
    assert(await pg.evaluate(()=>step===3&&$('box').open&&$('box').scrollWidth===$('box').clientWidth));await pg.keyboard.press('Escape');
    await pg.locator('#sourcePos').click();
    await pg.waitForFunction(()=>view==='sight'&&!frame&&$('gl').dataset.sight==='true');
    const places=await pg.evaluate(()=>[...document.querySelectorAll('#lenses button')].map(e=>{
     let q=e.getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2,document.elementFromPoint(q.x+q.width/2,q.y+q.height/2)===e];
    }));
    assert.equal(places.length,4);assert(places.every(p=>p[2]),JSON.stringify(places));
    if(['TO01','GR01','AL01'].includes(k))await fixture('Camaras-'+k);
    await pg.locator('#lenses .spot[aria-current=true]').click();assert.equal(await pg.evaluate(()=>step),3);
    await pg.locator('#model').click();
    await wait(k);
   }
  }
  await pg.locator('#next').click();await wait('TO01');
  assert.deepEqual(errores,[]);
  console.log(w,h,jobs.length,'modelos con paso, giro y zoom',modo==='final'?'44 fotos de DayZ':'');
  await pg.close();
 }
 }finally{await b.close()}
}
test().catch(err=>{console.error(err);process.exitCode=1});

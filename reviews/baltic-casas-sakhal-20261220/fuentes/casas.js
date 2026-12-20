const modal=document.querySelector('dialog'),grande=modal.querySelector('img'),titulo=modal.querySelector('p'),original=modal.querySelector('a');
const fotos=Array.from(document.querySelectorAll('figure a'));
let actual=0;
function ver(i){
 actual=(i+fotos.length)%fotos.length;
 const a=fotos[actual];
 grande.src=original.href=a.href;
 grande.alt=a.querySelector('img').alt;
 titulo.textContent=(actual+1)+' / '+fotos.length+'  ·  '+a.parentElement.querySelector('strong').textContent;
 if(!modal.open)modal.showModal();
}
if(typeof modal.showModal==='function'){
 fotos.forEach((a,i)=>a.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();ver(i)}));
 modal.querySelector('[data-prev]').onclick=()=>ver(actual-1);
 modal.querySelector('[data-next]').onclick=()=>ver(actual+1);
 modal.querySelector('[data-close]').onclick=()=>modal.close();
 modal.addEventListener('keydown',e=>{if(e.key==='ArrowRight')ver(actual+1);if(e.key==='ArrowLeft')ver(actual-1)});
 modal.addEventListener('click',e=>{if(e.target===modal)modal.close()});
}

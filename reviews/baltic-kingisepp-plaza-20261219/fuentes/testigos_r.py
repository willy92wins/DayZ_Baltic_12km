"""Tomas de la primera revisión que cuentan con una vista posterior."""
from html import escape as h
def desplegar(doc,rev,nuevas):
 assert len(rev)==13 and len(set((t['mapa'],t['id'])for t in rev))==13
 texto="""<details id="primeras"><summary>Ver las 13 tomas anteriores <span>DayZ · Primera y segunda visita</span></summary>
 <p>En la primera visita, las ramas tapaban la flecha del mercado. La calzada dejaba un corte vertical tras la parada y el hormigón terminaba en seco en el patio. En la segunda se vio con claridad la punta de hormigón junto a la farola y se ajustó el borde de grava. Aquí puedes contrastar cada foto con la toma posterior. Algunas cambian de ángulo.</p><div class="anteriores">"""
 for q in rev:
  nom=h(q['id']+' · '+q['titulo']+' · '+q['mapa'][:8])
  texto+=f'<div><a href="{h(q["archivo"])}" target="_blank" rel="noopener"><img src="{h(q["archivo"])}" loading="lazy" alt="{nom}">{nom} ↗</a>'
  actual,=[s for s in nuevas if s['id']==q['id']]
  texto+=f'<a class="posterior" data-clave="{h(q["id"])}" href="{h(actual["archivo"])}">Ver toma posterior →</a></div>'
 css="""#primeras .posterior{display:block;color:var(--gold);margin-top:5px}
#primeras{border-top:1px solid var(--hair);padding:24px 0}
#primeras summary{font-size:clamp(18px,2.4vw,27px);cursor:pointer}#primeras summary span{color:var(--gold);font:13px Consolas,monospace;white-space:nowrap;margin-left:.5em}
#primeras p{color:var(--mute);margin-block:14px 20px;max-width:78ch}
.anteriores{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,268px),1fr));gap:22px}
.anteriores a{font-size:14px;text-decoration:none}.anteriores img{aspect-ratio:16/9;margin-bottom:8px}
.anteriores a:hover{text-decoration:underline;text-underline-offset:.2em}
.card[hidden]{display:none}.card[data-visita="Final"] .tag{background:#e4ba70;color:#172222;font-weight:700}
.card[data-visita="Primera visita"] .tag{color:#e7efe6;background:#243634ed}
#visor{z-index:5}
@media(min-width:920px){#visor{scroll-margin:0}}
"""
 doc=doc.replace('</style>',css+'</style>').replace('<div class="nota">',texto+'</div></details><div class="nota">')
 doc=doc.replace('items=all(\'section:not([hidden]) a.card\');','''for(const sec of panels){
   const cards=[...sec.querySelectorAll('a.card')];
   const el=sec.querySelector('.row .micro'),cab=el.textContent.replace(/\\d+$/,'');
   const fin=key==='Final';
   for(const a of cards)a.hidden=fin&&a.dataset.visita!==key;
   let cant=cards.filter(a=>!a.hidden).length;
   if(fin)sec.hidden=cant===0;
   el.textContent=cab+String(cant).padStart(2,'0');
  }
  items=all('section:not([hidden]) a.card:not([hidden])');''')
 assert 'a.card:not([hidden])'in doc
 return doc

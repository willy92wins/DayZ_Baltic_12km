"""Uso de los dos planos como índice de las fotografías en primera persona."""
import plaza as pk
from solar_k import taller
from html import escape as h
import numpy as np
ESTILO="""#planos{padding:30px 0 34px;border-bottom:1px solid var(--hair)}
#planos h2{font-size:clamp(2rem,4vw,48px);margin:7px 0 10px}
#planos .apunte{color:var(--mute);font-size:.98rem;max-width:76ch}
#planos .doble{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;margin-top:22px}
#planos figure{margin:0}#planos figcaption{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:10px;justify-content:space-between}
#planos figcaption b{font-size:1.16rem;font-weight:600}#planos .carta{position:relative;container-type:inline-size}
#planos svg{display:block;width:100%;height:auto;stroke-linejoin:round;stroke-linecap:round;font-family:'Segoe UI',sans-serif}
#planos .puesto{display:grid;place-items:center;position:absolute;transform:translate(-50%,-50%);width:clamp(22px,5.6cqw,42px);aspect-ratio:1;border-radius:50%;text-decoration:none;font:700 clamp(12px,2.4cqw,17px)/1 Consolas,monospace;color:#fff4d8;background:#813816;border:1.8px solid #fff4d8;box-shadow:0 2px 6px #1a251c77}
#planos .puesto:is(:hover,:focus-visible){background:#152725;outline:3px solid #b95518;z-index:3}
#planos .puesto::before{content:'';position:absolute;inset:-3px}
#planos .micro{letter-spacing:.08em}#planos .ruta,#planos .angulo{display:inline-block;margin:0 3px 4px;vertical-align:middle}
.ruta{width:24px;height:5px;border:1px solid #a4d5ba;background:#0a9086}.angulo{width:15px;height:14px;background:#ffcf73;clip-path:polygon(0 50%,100% 0,100% 100%)}
@media(max-width:970px){#planos .doble{grid-template-columns:1fr;gap:24px}#planos .micro{font-size:.7rem}}
@media(max-width:380px){#planos .puesto{width:20px;font-size:11px}}
"""
def incluir(doc,filas,proyecto=None):
 proyecto=proyecto or pk.EV
 plantas=pk.read(proyecto/'plantas.json')
 assert plantas['geometria']==pk.read(proyecto/'obra.json')['geometria']
 imagenes={q['id']:q for q in filas if q['origen']=='DayZ'}
 soporte=[]
 for sec,titulo in [('K01','Mercado y ribera'),('K02','Almacén y andén')]:
  zona=plantas['mapas'][sec]
  title=h(titulo)
  ahora=f'<figure><figcaption><b>{title}</b><span class="micro amber">{zona["pasos"]} recorridos</span></figcaption><div class="carta"><svg viewBox="0 0 640 500" role="img" aria-label="Planta de {title}">{zona["dibujo"]}</svg>'
  for n,o in zona['pines'].items():
   m=imagenes.pop(n)
   assert m['sector']==sec and m['titulo']==o['titulo'],(m['titulo'],o['titulo'])
   for f,g in [('coordenadas','local'),('foco','destino')]:
    p=taller(sec,np.array(m[f])[::2])
    assert np.linalg.norm(np.subtract(p,o[g]))<.04,(n,p,o[g])
   etiqueta=h(n+' · '+m['titulo'])
   ahora+=f'<a class="puesto" data-clave="{n}" title="{etiqueta}" aria-label="{etiqueta}" href="{h(m["archivo"])}" style="left:{o["x"]:.3f}%;top:{o["y"]:.3f}%">{n[1:]}</a>'
  soporte.append(ahora+'</div></figure>')
 assert not imagenes
 t="""<div id="planos"><span class="micro amber">17 puntos de vista &nbsp; / &nbsp; 27 recorridos</span>
 <h2>Los accesos a pie</h2><p class="apunte">Pulsa un número para abrir la foto. El abanico <span class="angulo" aria-hidden="true"></span> indica hacia dónde mira la cámara. Las líneas verdes <span class="ruta" aria-hidden="true"></span> marcan el paso comprobado sobre el modelo. La flecha del norte muestra la orientación de cada plano.</p><div class="doble">"""
 assert doc.count('<nav id="visor"')==1 and doc.count('</style>')==1
 doc=doc.replace('</style>',ESTILO+'</style>').replace('<nav id="visor"',t+''.join(soporte)+'</div></div><nav id="visor"')
 return doc.replace('Ver fotografías ↓','Fotos ↓').replace('Antes y ahora ↗</a>','Antes y ahora ↗</a><a href="#planos">Planos ↓</a>')

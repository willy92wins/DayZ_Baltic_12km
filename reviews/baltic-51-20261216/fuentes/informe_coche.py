from conservar51 import *
def build():
 root=D/'M'
 drive=read(root/'rodaje-plano-M.json')
 atlas=read(root/'pasos51.json')
 assert drive['archivo']==atlas['mapa'] and len(drive['casos'])==3 and all(t['continuo']for t in drive['casos'])
 m=atlas['mapa'][:8]
 datos=dict(cruces=atlas,conduccion={k:drive[k]for k in ('casos','referencia','archivo','run')})
 t=(D/'atlas51.html').read_text('utf8')
 styles=t[t.index(':root'):t.index('body,button')]+t[t.index('#balance{'):t.index('</style>')]
 panel=t[t.index('<section id="balance"'):t.index('</section>',t.index('<section id="balance"'))+10]
 js=t[t.index('function plotCar(t)'):t.index('makeList();openSite(current);')]
 css="""
body{padding:clamp(15px,3vw,44px);margin:auto;max-width:1076px}h1{font:400 clamp(29px,4vw,48px)/1.13 Georgia,serif;letter-spacing:-.03em;margin:12px 0 16px}
h2{font-weight:400}.bar{display:flex;justify-content:space-between;align-items:center;color:var(--green);font:600 12px/1.5 'Segoe UI',sans-serif;letter-spacing:.13em}.bar span{font:13px var(--mono);letter-spacing:.02em;color:var(--faint)}.summary{max-width:780px;color:var(--faint);font-size:16px;line-height:1.55}.summary b{color:var(--ink);font-weight:600}.readings{display:grid;grid-template-columns:repeat(3,1fr);margin:24px 0 14px;gap:12px}
.readings section{background:#1b2b24;padding:12px 18px 17px;border-radius:6px;color:var(--faint);font:14px/1.3 "Segoe UI",sans-serif}.readings section b{font:400 32px/1.4 Georgia,serif;color:#d0e7bb;display:block;margin-bottom:3px}
button,input,select{font:inherit;cursor:pointer}button{border:1px solid var(--line2);border-radius:5px;color:var(--ink);background:#17241e}button[aria-pressed=true]{color:var(--green);background:#344a3c;border-color:#648060}table{border-collapse:collapse}.foot{color:var(--faint);font-size:13px}#panel-coche{touch-action:pan-y}#balance h2{margin-top:0}
@media(max-width:650px){.readings{gap:7px}.readings section{padding:10px;font-size:12px}.readings section b{font-size:21px}.bar{font-size:11px}.bar span{font-size:11px}.summary{font-size:15px}#balance #grupos .btn,#balance #ventana-paso .btn{font-size:12px;padding:0 7px}}
"""
 s="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Baltic · El doble paso</title><style>"""+styles+css+"""</style><body><div class="bar">BALTIC &nbsp; / &nbsp; O-H <span>16 dic 2026 &nbsp; · &nbsp; """+m+"""</span></div>
<h1>El doble paso de San Petersburgo</h1>
<p class="summary">El cambio más visible en la gráfica está entre las dos vías. La carretera mantiene la inclinación lateral y el coche se balancea mucho menos en ese tramo. En la pasada por el eje, el pico de aceleración vertical con los accesos baja de <b>0,48 a 0,22 m/s²</b> en la vía sur.</p>
<div class="readings"><section><b>42,03 m</b>entre vías</section><section><b>1,43 mm</b>variación máxima sobre la vía, a ±4 m</section><section><b>4 de 4</b>ruedas apoyadas en las tres pasadas</section></div>"""+panel+"""<p class="foot">El gráfico mide el movimiento del coche. Los milímetros incluyen la respuesta de la suspensión. La sensación desde el asiento también depende del vehículo, su carga, el conductor y la cámara.</p><script>'use strict';
const data="""+json.dumps(datos,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')+""";
const $=i=>document.getElementById(i),txt=(id,s)=>{$(id).textContent=s},pressed=(el,b)=>el.setAttribute('aria-pressed',String(b));
"""+js+"""plotCar({id:'TREN'});</script></body></html>"""
 write(root/'telemetria/Baltic-Riberas51-Conduccion.html',s.encode('utf8'))
if __name__=='__main__':build()

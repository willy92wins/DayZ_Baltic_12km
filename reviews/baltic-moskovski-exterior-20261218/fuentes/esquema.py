"""Esquema de los ejes locales de M01. Se dibujan las dos trazas del servidor, sin alisarlas."""
from base_m01 import *
def dibujar(tr):
 a=np.asarray(tr['local']);rot=tr['giro']
 def traza(q):return ' '.join(f'{x:.2f},{-y:.2f}' for x,y,z in q)
 return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-30 -14 57 62" role="img" aria-labelledby="plan">
<title id="plan">Estación M01. Recorrido de servidor desde el lateral de la plaza hasta el andén y vuelta</title>
<defs><pattern id="grid" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M5 0H0V5" fill="none" stroke="#90a79d" opacity=".12" stroke-width=".08"/></pattern>
<pattern id="roof" width=".75" height="1" patternUnits="userSpaceOnUse"><path d="M0 0L.75 1" stroke="#acbfb3" stroke-width=".1"/></pattern>
<pattern id="ties" width="6" height=".64" patternUnits="userSpaceOnUse"><path d="M1.1 .2H3.9" stroke="#75847a" stroke-width=".2"/></pattern></defs>
<path d="M-30-14H27V48H-30Z" fill="#192926"/><path d="M-30-14H27V48H-30Z" fill="url(#grid)"/>
<g fill="#35504a">
 <rect x="-18.5" y="-6.5" width="37" height="13"/>
 <rect x="6.2" y="-6.5" width="12.3" height="13" fill="#263834"/>
 <rect x="-20.76" y="-6.38" width="2.26" height="3.18"/><rect x="-8.99" y="6.5" width="17.98" height="2.45"/>
 <path d="M-5.417 24.67L-3.237 24.64L-3.137 31.76L-5.317 31.78Z" fill="#967856"/>
 <path d="M-5.386 31.78L-2.207 31.74L-2.26 42.08L-2.40 47.17L-5.58 47.11L-5.44 42.02Z" fill="#78877d"/>
 <path d="M-8.5 6.5H8.5V8.4H-8.5Z" fill="url(#roof)"/>
</g>
<g fill="none" stroke="#c1c7b1" stroke-width=".32"><path d="M-18.5-6V-6.5H18.5V5.87H6.2V6.5H1.39M-1.39 6.5H-6.2V5.87H-18.5V-3.6 M6.2 -6.5V5.87 M-6.2-6.5V-5.226 M-6.2 -2.712V-1.6 M-6.2 4.78V6.5"/>
<path d="M3.2-5.82H5.84V-1.79H4.68L3.2-3.27Z" stroke="#8fa398" stroke-width=".22"/>
<path d="M-13.80 -5.56H-10.78 M5.33 1.21V3.77 M-4.71 -5.64H-2" stroke="#d7a873" stroke-width=".48"/></g>
<g transform="translate(-.437 24.55) rotate(.65)" id="via"><pattern id="tieLeft" href="#ties" x="-2.5"/><rect x="-1.46" y="-1.6" height="24.8" width="2.92" fill="url(#tieLeft)"/><path d="M-.72-1.6V23.2M.72-1.6V23.2" stroke-width=".19" stroke="#b3b6a4"/><path d="M-1.23 0H1.23" stroke="#c99d76" stroke-width=".55"/></g>
<use href="#via" transform="translate(5.278 -.13)"/>
<path d="M-5.05 42.1L-5.09 44.12" stroke="#d7a873" stroke-width=".52"/>
<text x="-18.3" y="43.55" font-family="Segoe UI, sans-serif" font-size="1.45" fill="#e1e4d8">Banco</text><path d="M-12 43.1H-5.65" stroke="#9bb2a8" stroke-width=".12"/>
<g stroke-linejoin="round" fill="none"><polyline stroke="#f0c271" stroke-width=".57" points="{traza(a[:rot+1])}"/><polyline stroke="#7ee1cd" stroke-width=".28" stroke-dasharray=".61 .42" points="{traza(a[rot:])}"/></g>
<g stroke="#f1ca7d" stroke-width=".27" fill="#192926"><circle cx="-23.23" cy="-4.80" r=".61"/><circle cx="-3.78" cy="39.11" r=".61"/></g>
<g font-family="Segoe UI, sans-serif" font-size="1.45" fill="#e1e4d8"><text x="-27" y="-8.28">Plaza</text><text x="-16" y="3.94">Espera</text><text x="1.1" y="1.11">Sala</text><text x="8.24" y=".26" fill="#9bb2a8">Servicio</text><text x="3.3" y="11.35">Marquesina</text>
<text x="-18.3" y="28.79">Rampa</text><path d="M-12 28.3H-5.65" stroke="#9bb2a8" stroke-width=".12"/>
<text x="-18.3" y="38.89">Andén 1</text><path d="M-11.34 38.41H-5.5" stroke="#9bb2a8" stroke-width=".12"/>
<text x="8.1" y="24.98" fill="#b7c5b7">Toperas</text><text x="-26.6" y="46.1" fill="#a2b3a5" font-size="1.22">Esquema de la cabecera</text></g>
<g font-family="Consolas,monospace" font-size="1.32" fill="#edddc1">
<path d="M-26 16h4" stroke="#f0c271" stroke-width=".41"/><text x="-21" y="16.42">IDA</text>
<path d="M-26 19h4" stroke="#7ee1cd" stroke-width=".32" stroke-dasharray=".6 .4"/><text x="-21" y="19.42">VUELTA</text>
<path d="M14 39v1h10v-1" fill="none" stroke="#afbbaf" stroke-width=".2"/><text x="17" y="38.4">10 m</text>
</g></svg>"""
if __name__=='__main__':put(T/sys.argv[1]/'paso.svg',dibujar(read(T/sys.argv[1]/'traza.json')).encode())

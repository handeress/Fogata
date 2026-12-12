import json,sys
src=open('/tmp/fog.html').read()
i0=src.find('const PARTS = '); i=i0+len('const PARTS = ')
v1,end=json.JSONDecoder().raw_decode(src[i:]); j=i+end
nuevo=json.load(open('parts_v2.json'))
import copy
v2=[]
for p in v1:
    if p['mod'] in ('Fogón','Mesa'): continue
    if p['cat']=='Compuerta' or p['name']=='Tubo vertical al cenicero': continue
    q=copy.deepcopy(p)
    if p['mod']=='Leña (referencia)':
        q['tri']=[round(x+0.052,4) if k%3==1 else x for k,x in enumerate(q['tri'])]
        q['edges']=[round(x+0.052,4) if k%3==1 else x for k,x in enumerate(q['edges'])]
        q['nota']='Referencia, sobre la parrilla nueva.'
    v2.append(q)
v2+=[p for p in nuevo if p['mod'] in ('Fogón','Estructura mesa','Mesa') or p['name'] in ('Tramo vertical del tubo de aire','Sombrerete del tubo de aire')]
M={'v1':{'tab':'V1','fecha':'25-oct-2026','h1':'Fogata en foso · V1',
  'sum':'25-oct-2026 · foso Ø 3,15 · fogón de ladrillo Ø 80 · mesa en cuña · <span id="npz">0</span> piezas · IFC4',
  'nota':'Terreno con pendiente constante entre los puntos de la excavación: +90 (azul) y +35 (rojo) sobre el piso. Muro en soga de 12. Mesa circular Ø 102 apoyada en la corona. Relleno: cresta 40 sobre el terreno, 40 de ancho, taludes 1:2. Medidas de corte en mm. Versión superada por la V2.'},
 'v2':{'tab':'V2','fecha':'12-dic-2026','h1':'Fogata en foso · V2',
  'sum':'12-dic-2026 · fogón nuevo de doble lámina Ø 63,5 y mesa de 36 listones a +55,9 en la fogata de la V1 · <span id="npz">0</span> piezas',
  'nota':'Igual a la V1 (foso, terreno, relleno, banca, espaldar, escalera y ducto enterrado); solo cambia el fogón, según Decisiones al 05/12: doble lámina (inox Ø585 y HR Ø635, borde +35, boca Ø54), remate de 1/4", parrilla de varilla 3/4", malla, tramo vertical del tubo de aire en el centro, estructura de la mesa en tubo 1" (anillos Ø77 y Ø102 ext del rolador) y mesa aprobada el 12/12 (plano Suesca fogata mesa V2): 36 listones de teca a cada 10°, uno sobre cada viga, cuña de 5° por lado en la punta interior, R35–R55, a +55,9. Malla en rojo para verla. Supuestos: ala del remate de 5 cm, 6 apoyos de la lámina exterior, aro de la parrilla y malla por dentro de las columnas (R357). Medidas de corte en mm.'}}
M['v1']['parts']=v1; M['v2']['parts']=v2
head="""const MODELOS = %s;
const VER=(()=>{let q=null;try{q=new URLSearchParams(location.search).get('v')}catch(e){}
  if(!MODELOS[q]){try{q=sessionStorage.getItem('fogataVer')}catch(e){}}
  return MODELOS[q]?q:'v2'})();
const PARTS = MODELOS[VER].parts""" % json.dumps(M,ensure_ascii=False,separators=(',',':'))
out=src[:i0]+head+src[j:]
# tabs html
tabs='''<nav class="ui" id="tabs" role="tablist" aria-label="Versiones"></nav>
  <div class="ui" id="top">'''
out=out.replace('<div class="ui" id="top">',tabs,1)
out=out.replace('<h1>Fogata en foso</h1>','<h1 id="h1">Fogata en foso</h1>',1)
out=out.replace('<p id="sum">Foso Ø 3,15 · banca 8–9 puestos · fogón Ø 80 · <span id="npz">0</span> piezas · IFC4 · v2</p>','<p id="sum"></p>',1)
out=out.replace('<div class="note"><h3>Supuestos</h3>','<div class="note"><h3>Supuestos</h3><span id="nota"></span><span hidden>',1)
k=out.find('<span hidden>'); k2=out.find('</div>',k); out=out[:k2]+'</span>'+out[k2:]
# mover button
mov='''<button class="btn" id="bMove" aria-pressed="false" title="Un dedo mueve el modelo de lado"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M3 12h18M12 3l-3 3M12 3l3 3M12 21l-3-3M12 21l3-3M3 12l3-3M3 12l3 3M21 12l-3-3M21 12l-3 3"/></svg><span class="lbl">Mover</span></button>
      <button class="btn" id="bLayers"'''
out=out.replace('<button class="btn" id="bLayers"',mov,1)
css='''#tabs{top:0;padding-block:10px 0;display:flex;gap:6px;z-index:6}
.tab{height:36px;padding:0 16px;border-radius:999px;border:1px solid var(--line);background:var(--panel);box-shadow:var(--shadow);cursor:pointer;font-weight:600;font-size:13.5px;display:inline-flex;align-items:center;gap:8px}
.tab small{font-weight:500;color:var(--muted);font-size:11.5px}
.tab[aria-selected="true"]{background:var(--ink);color:var(--panel);border-color:var(--ink)}
.tab[aria-selected="true"] small{color:inherit;opacity:.75}
#top{top:46px}
#layers,#info{top:130px}
@media (max-width:820px){#layers,#info{top:auto}}
</style>'''
out=out.replace('</style>\n<div id="app">',css+'\n<div id="app">',1)
assert '#tabs{' in out
js='''const $=s=>document.querySelector(s);
{const m=MODELOS[VER];$('#h1').textContent=m.h1;$('#sum').innerHTML=m.sum;$('#nota').textContent=m.nota;document.title=m.h1;
 const nav=$('#tabs');Object.keys(MODELOS).forEach(id=>{const t=MODELOS[id],b=document.createElement('button');b.className='tab';b.setAttribute('role','tab');
  b.setAttribute('aria-selected',id===VER);b.innerHTML=t.tab+' <small>'+t.fecha+'</small>';
  b.onclick=()=>{if(id===VER)return;try{sessionStorage.setItem('fogataVer',id)}catch(e){}
   try{if(/^(https?|file):$/.test(location.protocol)){const u=new URL(location.href);u.searchParams.set('v',id);location.replace(u.href);return}}catch(e){}
   location.reload()};nav.appendChild(b)})}
let moveMode=false;'''
out=out.replace("const $=s=>document.querySelector(s);",js,1)
out=out.replace("if(p.b===2||p.sh)pan(dx,dy)","if(p.b===2||p.sh||moveMode)pan(dx,dy)",1)
assert 'moveMode)pan' in out
out=out.replace("$('#cutOn').onclick=","$('#bMove').onclick=e=>{moveMode=!moveMode;$('#bMove').setAttribute('aria-pressed',moveMode)};\n$('#cutOn').onclick=",1)
out=out.replace('<title>Fogata en foso</title>','<title>Fogata en foso</title>',1)
open(sys.argv[1],'w').write(out)
print(len(out))

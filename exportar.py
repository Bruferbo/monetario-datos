#!/usr/bin/env python3
"""Pasa la agenda del Monetario a datos.json (público). Uso: exportar.py agenda.txt hallazgos.txt meta.txt casas.json datos.json
Los tres primeros son los archivos que deja db_list con as_file. Solo sale lo que está en la lista CAMPOS: nada del correo."""
import json,re,sys,datetime as D
CAMPOS=('titulo','ini','fin','hora','lugar','region','url','notas')
def docs(f):
    r=[]
    for l in open(f,encoding='utf-8'):
        i=l.find('{"')
        if i<0: continue
        try: d=json.loads(l[i:])
        except ValueError:
            d=json.JSONDecoder().raw_decode(l[i:])[0]
        if isinstance(d,dict) and isinstance(d.get('data'),dict) and d.get('id'): r.append((d['id'],d['data']))
        elif isinstance(d,dict): # la línea lleva delante un aviso con forma de JSON
            for m in re.finditer(r'\{"(?:data|id)"',l):
                try: x=json.JSONDecoder().raw_decode(l[m.start():])[0]
                except ValueError: continue
                if isinstance(x.get('data'),dict) and x.get('id'): r.append((x['id'],x['data'])); break
    return r
GEN=re.compile(r'^(the|numism\w*|auktionen|asta|aste|casa|de|subastas?|jean|fritz|rudolf|gerhard|h\.|d\.|dmitry|a\.)$',re.I)
FIJOS={'classical-numismatic-group-cng':'CNG','stack-s-bowers':"Stack's",'wag-online':'WAG','casa-de-subastas-de-madrid':'CS Madrid','soler-y-llach':'Soler Ll.','jesus-vico':'J. Vico','numismatica-ars-classica-nac':'NAC','mdc-monaco':'MDC','daniel-frank-sedwick':'Sedwick','cgb-numismatique':'CGB','rio-de-la-plata':'R. Plata'}
POR_NOMBRE={"St. James's Auctions":'St James','Katz Auction':'Katz','A. Karamitsos International Auctions':'Karamits.'}
def corto(casa,n):
    if n in POR_NOMBRE: return POR_NOMBRE[n]
    if casa in FIJOS: return FIJOS[casa]
    p=[w for w in re.sub(r'\(.*?\)','',n).split() if not GEN.match(w)] or n.split()
    if len(' '.join(p))<=9: return ' '.join(p)
    if len(p[0])>=5: return p[0][:9]
    return (' '.join(p))[:8].strip()+'.'
def corta(t,n): return t if len(t)<=n else t[:n].rsplit(' ',1)[0].rstrip(' ,;:')+'…' if n else ''
def limpia(t): # fuera cualquier frase que hable del correo de Bruno
    fr=re.split(r'(?<=[.;])\s+(?=[A-ZÁÉÍÓÚ¿])',t or ''); return ' '.join(f for f in fr if not re.search(r'\bcorreos?\b|\bgmail\b|@',f,re.I)).strip()
FE=re.compile(r'\d{4}-\d\d-\d\d$'); HO=re.compile(r'\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d)?([+-]\d\d:\d\d|Z)$')
def main(fa,fh,fm,fc,sal):
    casas=json.load(open(fc,encoding='utf-8')); hoy=(D.date.today()-D.timedelta(days=1)).isoformat(); ag=[]
    for i,d in docs(fa):
        if not FE.match(d.get('ini') or '') or (d.get('fin') and not FE.match(d['fin'])) or (d.get('fin') or d['ini'])<hoy: continue
        casa=d.get('casa') or ''; n=(casas.get(casa) or d.get('nombre') or casa or 'Subasta').strip()
        x={'id':i,'casa':casa,'nombre':n,'corto':corto(casa,n)}
        for c in CAMPOS:
            v=d.get(c)
            if isinstance(v,str) and v.strip(): x[c]=re.sub(r'[|\s]+',' ',v).strip()
        if x.get('fin')==x['ini']: del x['fin']
        if 'hora' in x and not HO.match(x['hora']): del x['hora']
        if 'url' in x and not x['url'].startswith('https://'): del x['url']
        if 'notas' in x:
            x['notas']=limpia(x['notas'])
            if not x['notas']: del x['notas']
        ag.append(x)
    ag.sort(key=lambda x:(x['ini'],x['nombre'],x['id']))
    hz=[]
    for i,d in docs(fh):
        if FE.match(d.get('fecha') or '') and d['fecha']>=hoy and str(d.get('url','')).startswith('https://'): hz.append({'id':i,**{k:str(d[k]) for k in('titulo','casa','fecha','salida','url') if d.get(k)}})
    m=dict(docs(fm)); r={'app':'monetario-datos','v':1,'actualizado':D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'revisado':m.get('agenda',{}).get('actualizado',''),
       'cambio':{k:m['cambio'][k] for k in('fecha','USD','GBP','CHF') if k in m.get('cambio',{})},'agenda':ag,'hallazgos':sorted(hz,key=lambda x:x['fecha'])}
    if len(ag)<20: sys.exit('Solo %d subastas: no se publica, hay que mirarlo.'%len(ag))
    for tope in(170,90,0): # GitHub se escribe en una sola llamada de 64 KB como mucho
        for a in ag:
            if 'notas' in a: a['notas']=corta(a['notas'],tope)
            if not a.get('notas'): a.pop('notas',None)
        t=json.dumps(r,ensure_ascii=False,separators=(',',':'))
        if len(t.encode())<48000: break
    if re.search(r'gmail|bruferbo@|remitente|suscripc|"fuente"|"palabra"',t,re.I): sys.exit('Hay datos privados: no se publica.')
    open(sal,'w',encoding='utf-8').write(t); print(len(ag),'subastas,',sum('hora' in a for a in ag),'con hora,',len(hz),'hallazgos,',len(t.encode()),'bytes')
if __name__=='__main__': main(*sys.argv[1:6])

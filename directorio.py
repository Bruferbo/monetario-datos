"""Casas y condiciones para la app. directorio.txt es el original: una casa por línea, id|nombre|ciudad|region|web|texto|fuera de la UE|moneda|fecha AAAA-MM|enlace|modos|filas
«~» = https://www. ; modos: nombre=comisión=recargo online=IVA aparte ; filas: rótulo=texto ; las dos listas, separadas por punto y coma. De aquí sale directorio.json. Nunca nada de Bruno."""
import json,datetime
U='https://www.'; n=lambda x:float(x) if '.' in x else int(x); web=lambda x:x.replace('~',U,1) if x[0]=='~' else x
def abrir(t,cuando=None):
    C=[]
    for l in t.strip('\n').split('\n'):
        v=(l.split('|')+['']*12)[:12]; assert v[0] and v[1] and v[3] in('es','eu','am','as','web'),l
        c={'id':v[0],'nombre':v[1],'ciudad':v[2],'region':v[3],**({'url':web(v[4])} if v[4] else {}),**({'desc':v[5]} if v[5] else {}),**({'fuera':1} if v[6] else {}),**({'mon':v[7]} if v[7] else {})}
        if v[8]:
            M=[]
            for m in v[10].split(';'):
                p=m.split('=')+['','','']; M.append({'n':p[0],'com':n(p[1]),**({'plat':n(p[2])} if p[2] else {}),**({'iva':n(p[3])} if p[3] else {})})
            c['cond']={'modos':M,'filas':[f.split('=',1) for f in v[11].split(';')],**({'src':web(v[9])} if v[9] else {}),'fecha':v[8]}
        C.append(c)
    assert len({c['id'] for c in C})==len(C)>60
    return json.dumps({'app':'monetario-casas','v':1,'actualizado':cuando or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'casas':C},ensure_ascii=False,separators=(',',':'))
def cambiar(t,lineas):
    """Sustituye las líneas de las casas dadas; las que no estaban se añaden al final."""
    N={l.split('|')[0]:l for l in lineas.strip('\n').split('\n')}; L=[N.pop(l.split('|')[0],l) for l in t.strip('\n').split('\n')]
    return '\n'.join(L+list(N.values()))+'\n'

"""Diferencias entre el datos.json publicado y el nuevo, en texto corto. Uso: parche.py publicado.json nuevo.json [forzar]
Una línea por subasta cambiada: campos separados por | ; las que sobran empiezan por -. Al aplicarlo se comprueba la huella."""
import json,sys,hashlib,datetime
C=('id','casa','nombre','corto','titulo','ini','fin','hora','lugar','region','url','notas')
AB=[('https://iapn-coins.org/event-','~I'),('https://coins.ha.com/','~H'),('https://auctions.cngcoins.com/auctions/','~C'),('https://noonans.co.uk/auctions/calendar/','~N'),('https://www.coinarchives.com/w/auction_list.php','~A'),('.bidinside.com/','~B')]
def canon(d): return json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def huella(d): return hashlib.sha256(canon({k:v for k,v in d.items() if k!='actualizado'}).encode()).hexdigest()[:16]
def linea(a):
    v=[a.get(c,'') for c in C]
    for x,y in AB: v[10]=v[10].replace(x,y)
    assert not any('|' in x or '\n' in x for x in v),a
    return '|'.join(v).rstrip('|')
def hacer(v,n):
    P={a['id']:a for a in v.get('agenda',[])}; N={a['id']:a for a in n['agenda']}
    L=[linea(a) for a in n['agenda'] if P.get(a['id'])!=a]+['-'+i for i in P if i not in N]
    return {'meta':{k:n[k] for k in('app','v','actualizado','revisado','cambio','hallazgos') if v.get(k)!=n[k]},'agenda':'\n'.join(L),'huella':huella(n)}
def aplicar(v,p):
    d=dict(v); d.update(p['meta']); P={a['id']:a for a in v.get('agenda',[])}
    for l in p['agenda'].split('\n'):
        if not l: continue
        if l[0]=='-': P.pop(l[1:],None); continue
        x=dict(zip(C,l.split('|')))
        if 'url' in x:
            for a,b in reversed(AB): x['url']=x['url'].replace(b,a)
        x['casa']=x.get('casa',''); P[x['id']]={k:w for k,w in x.items() if w or k=='casa'}
    d['agenda']=sorted(P.values(),key=lambda a:(a['ini'],a['nombre'],a['id'])); assert huella(d)==p['huella'],'La huella no coincide: no se publica'; return d
if __name__=='__main__':
    v=json.load(open(sys.argv[1])) if sys.argv[1]!='-' else {}; n=json.load(open(sys.argv[2])); p=hacer(v,n); assert huella(aplicar(v,p))==huella(n)
    hoy=datetime.date.today().isoformat(); N={a['id'] for a in n['agenda']}; b=[a['id'] for a in v.get('agenda',[]) if a['id'] not in N and (a.get('fin') or a['ini'])>=hoy]
    if len(b)>3 and 'forzar' not in sys.argv: sys.exit('Desaparecen %d subastas que aún no han terminado. No se publica: comprueba que el listado llegó entero. %s'%(len(b),', '.join(b[:20])))
    if v and not p['agenda'] and not [k for k in p['meta'] if k!='actualizado']: print('SIN CAMBIOS')
    else: print(json.dumps(p['meta'],ensure_ascii=False)); print(p['agenda']); print('HUELLA',p['huella'])

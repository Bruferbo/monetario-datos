"""Publica en GitHub los cambios de la agenda. Se usa desde el entorno de Composio, que presta proxy_execute."""
import json,base64
R='/repos/Bruferbo/monetario-datos'
def pedir(px,m,e,b=None):
    r,err=px(m,R+e,'github',body=b) if b is not None else px(m,R+e,'github')
    if err: raise SystemExit('GitHub: '+str(err)[:300])
    while isinstance(r,dict) and 'data' in r and not ({'sha','object','content'} & set(r)): r=r['data']
    return r
def bajar(px,f): return base64.b64decode(pedir(px,'GET','/contents/'+f)['content']).decode()
def publicar(px,meta,agenda,huella,otros=None,ensayo=False):
    g={'__name__':'parche'}; exec(bajar(px,'parche.py'),g); d=g['aplicar'](json.loads(bajar(px,'datos.json')),{'meta':meta,'agenda':agenda,'huella':huella}) # se para si algo no cuadra
    if ensayo: return 'Ensayo correcto: %d subastas'%len(d['agenda'])
    F={'datos.json':json.dumps(d,ensure_ascii=False,separators=(',',':')),**(otros or {})}; c=pedir(px,'GET','/git/ref/heads/main')['object']['sha']
    t=pedir(px,'POST','/git/trees',{'base_tree':c,'tree':[{'path':k,'mode':'100644','type':'blob','content':v} for k,v in F.items()]})['sha']
    q={'name':'Bruferbo','email':'345976645+Bruferbo@users.noreply.github.com'}; n=pedir(px,'POST','/git/commits',{'message':'Agenda de subastas','tree':t,'parents':[c],'author':q,'committer':q})['sha']
    pedir(px,'PATCH','/git/refs/heads/main',{'sha':n,'force':False}); return 'Publicado: %d subastas'%len(d['agenda'])

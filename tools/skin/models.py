import json,sys,os,urllib.request as U,concurrent.futures as F
O=lambda u:U.urlopen(U.Request(u,headers={'User-Agent':'texture-fetch'}),timeout=100)
def info(n):
    try: b=json.load(O('https://api.polyhaven.com/files/'+n))['blend']['1k']['blend']
    except Exception as e: return n,None,str(e)
    return n,b,round((b['size']+sum(v['size'] for v in b.get('include',{}).values()))/1e6,1)
def get(n):
    n,b,s=info(n)
    if b is None: return n,s
    d='m/'+n; os.makedirs(d+'/textures',exist_ok=True)
    for p,u in [(d+'/'+n+'.blend',b['url'])]+[(d+'/'+k,v['url']) for k,v in b.get('include',{}).items()]:
        assert '..' not in p
        os.makedirs(os.path.dirname(p),exist_ok=True)
        if not os.path.exists(p): open(p,'wb').write(O(u).read())
    return n,s
if __name__=='__main__':
    with F.ThreadPoolExecutor(8) as ex:
        for r in ex.map(info if sys.argv[1]=='info' else get,sys.argv[2:]): print(r[0],r[-1],end=' | ')

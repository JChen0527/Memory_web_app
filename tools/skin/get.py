import json,sys,urllib.request as U,concurrent.futures as F,os
def J(u): return json.load(U.urlopen(U.Request(u,headers={'User-Agent':'texture-fetch'}),timeout=40))
def one(a):
    n,maps,res=a
    try: f=J('https://api.polyhaven.com/files/'+n)
    except Exception as e: return n+' ERR '+str(e)
    out=[]
    for m in maps:
        for key in {'diff':['Diffuse','diff','Color','col_01','coll1','col1','col_1'],'nor':['nor_gl'],'rough':['Rough','rough'],'disp':['Displacement','disp'],'ao':['AO']}[m]:
            if key in f and res in f[key]:
                x=f[key][res].get('jpg') or f[key][res].get('png'); p=f'{n}_{m}.'+x['url'].rsplit('.',1)[1]
                if not os.path.exists(p): open(p,'wb').write(U.urlopen(U.Request(x['url'],headers={'User-Agent':'texture-fetch'}),timeout=60).read())
                out.append(m); break
        else: out.append('no-'+m+':'+','.join(list(f)[:8]))
    return n+' '+' '.join(out)
if __name__=='__main__':
    maps=sys.argv[1].split(','); res=sys.argv[2]
    with F.ThreadPoolExecutor(6) as ex:
        for r in ex.map(one,[(n,maps,res) for n in sys.argv[3:]]): print(r)

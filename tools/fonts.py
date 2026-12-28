"""Builds assets/font: the one typeface, whole Noto Sans TC in slices (from @fontsource), plus one small file with every character the interface itself uses.
Usage: python3 tools/fonts.py <folder with sans/ NotoSansTC.ttf>"""
import sys,re,glob,shutil,os,subprocess
S=sys.argv[1]; O='assets/font/'
txt=''.join(open(f,encoding='utf8').read() for f in ['index.html']+[f for f in glob.glob('js/*.js') if 'kit' not in f and 'envs' not in f])
txt=''.join(l.split('//')[0] if l.lstrip().startswith('//') else l for l in txt.splitlines())
chars=sorted({c for c in txt if ord(c)>31}|set(map(chr,range(32,127)))|set('，。、：；！？「」『』（）　％·…—'))
open('/tmp/ui.txt','w').write(''.join(chars)); css=''
for fam,src,ax,out in [('Noto Sans TC','NotoSansTC.ttf','wght=400:700','sans')]:
    t=f'/tmp/{out}-ui.ttf'; subprocess.run([sys.executable,'-m','fontTools.subset',S+'/'+src,'--text-file=/tmp/ui.txt','--output-file='+t,'--layout-features=*'],check=True); subprocess.run([sys.executable,'-m','fontTools.varLib.instancer',t,ax,'-o',t+'2'],check=True); subprocess.run([sys.executable,'-m','fontTools.ttLib.woff2','compress','-o',O+f'ui-{out}.woff2',t+'2'],check=True)
    from fontTools.ttLib import TTFont
    have=sorted(TTFont(t+'2').getBestCmap()); css2=open(S+'/sans/package/wght.css').read()
    for b in re.findall(r'@font-face \{.*?\}',css2,re.S):
        f=re.search(r'files/([\w\-\[\]]+\.woff2)',b).group(1); n=f"{out}-{re.sub('noto-(sans|serif)-tc-|-(wght|700)-normal','',f)}"; shutil.copy(f'{S}/{out}/package/files/{f}',O+n); u=re.search(r'unicode-range: ([^;}]+)',b).group(1).strip(); css+=f"@font-face{{font-family:'{fam}';font-display:swap;font-weight:400 700;src:url({n}) format('woff2');unicode-range:{u}}}\n"
    css+=f"@font-face{{font-family:'{fam}';font-display:swap;font-weight:400 700;src:url(ui-{out}.woff2) format('woff2');unicode-range:{','.join('U+%x'%c for c in have)}}}\n"
open(O+'font.css','w').write(css); print(len(chars),'chars',os.path.getsize(O+'ui-sans.woff2'))

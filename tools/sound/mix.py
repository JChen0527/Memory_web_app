import numpy as np,subprocess as sp
SR=32000;L=44;F=3
def rd(f,a='anull',ss=0,t=None):
    c=['ffmpeg','-loglevel','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-af',a,'-ac','2','-ar',str(SR),'-f','f32le','-']; return np.frombuffer(sp.run(c,capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
def rms(x): return np.sqrt((x**2).mean())+1e-9
N=(L+F)*SR
def bed(f,db,a='anull',ss=0): x=rd(f,a,ss,L+F)[:N]; x=np.pad(x,((0,N-len(x)),(0,0)),'wrap'); return x/rms(x)*10**(db/20)
def put(o,f,t,db,pan=0.,a='anull',rev=.25):
    x=rd(f,a); x=x[np.abs(x).max(1)>0] if 0 else x; n=len(x); e=np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/(.35*SR))[:,None]; x=x.mean(1,keepdims=True)*e; x=x/rms(x)*10**(db/20); x=np.clip(x,-.5,.5)
    st=np.hstack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)]); r=np.random.default_rng(3); k=np.exp(-np.arange(int(.5*SR))/(.11*SR))[:,None]*r.normal(size=(int(.5*SR),2))*.02
    wet=np.stack([np.convolve(x[:,0],k[:,c])[:n] for c in(0,1)],1) ; y=st+wet*rev*4; i=int(t*SR); y=y[:max(0,N-i)]; o[i:i+len(y)]+=y
def out(o,name,db):
    f=F*SR; w=np.sqrt(np.linspace(0,1,f))[:,None]; o=o.copy(); o[:f]=o[:f]*w+o[L*SR:]*np.sqrt(1-w**2); o=o[:L*SR]; o=np.tanh(o/rms(o)*10**(db/20)*1.1)/1.1
    sp.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','aac','-b:a','72k','-movflags','+faststart',name],input=o.astype('f4').tobytes(),check=True); print(name,round(20*np.log10(rms(o)),1),round(np.abs(o).max(),2))
hp='highpass=f=180'
o=bed('jungle.mp3',-27,hp+',lowpass=f=9000',20)+bed('5-179496-A.wav',-40,'aloop=20:220000,highpass=f=300,lowpass=f=2500')*.6
for f,t,d,p in(('4-187769-A',2,-31,-.7),('2-122616-A',8.5,-34,.7),('4-223127-A',14,-33,-.3),('4-187769-B',21,-34,.5),('5-187201-A',27,-37,-.8),('3-181132-A',33,-34,.3),('3-117293-A',38,-39,.9)): put(o,f+'.wav',t,d,p,'highpass=f=%d,highpass=f=%d'%((900,900) if f[0]in'35' and f!='3-181132-A' else (1900,1900)),.6)
out(o,'forest.m4a',-25)
eq='highpass=f=150,equalizer=f=1800:t=q:w=.8:g=7,treble=g=5:f=3500'
o=bed('crowd.mp3',-28.5,eq)+bed('crowd.mp3',-29,eq+',asetrate=44100*1.09,aresample=32000',22)+bed('crowd.mp3',-31,eq+',asetrate=44100*.93,aresample=32000',9)[:, ::-1]
for f,t,d,p,a in(('c203-1-17808-A',1,-36,-.6,hp),('c307-1-33658-A',5,-37,.6,hp),('c203-3-145774-A',10,-38,-.6,hp),('3-119455-A',12,-36,.8,'lowpass=f=1800'),('c107-3-171281-A',17,-36,-.8,hp),('c306-1-155858-A',20,-38,.2,hp),('c307-1-36164-B',24,-37,-.4,hp),('c203-1-17808-B',27,-37,-.6,hp),('3-243726-A',31,-37,.9,'anull'),('c107-3-187549-A',34,-41,-.8,'lowpass=f=5000'),('c307-1-36164-A',38,-38,.5,hp),('c405-1-69165-A',22,-42,.7,hp)): put(o,f+'.wav',t,d+4.5,p,a,.5)
out(o,'city.m4a',-25)

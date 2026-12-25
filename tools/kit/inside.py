# ===== inside the ball: two-sided memory cards, crisp glowing title, noise that covers exactly the part not yet cleaned =====
GL=r'''uniform sampler2D B0,B1,B2,TT;uniform vec3 CR[3],CP[3],CN[3];uniform float kd[3];uniform vec4 ty;uniform float ttl;
const float SR=4.;'''
PIC=r'''vec4 pic0(int i,vec2 u,float l){return i==0?textureLod(P0,u,l):i==1?textureLod(P1,u,l):i==2?textureLod(P2,u,l):i==3?textureLod(B0,u,l):i==4?textureLod(B1,u,l):textureLod(B2,u,l);}'''
COVER=r'''float lk=0.;
// dirt = the share not yet cleaned. The signal bands stay where they are and only their threads run, so what is buried never drifts into view
float cover(vec2 u,float s){float q=u.y*2.+s*.37+.21+.045*sin(T*.45+s)+.20*(vn(vec2(u.x*1.6+s,u.y*3.))-.5);float t=abs(fract(q)-.5)*2.;return 1.-smoothstep(-.10,.10,t-(dirt*1.20-.10));}
vec4 pic(int i,vec2 u){if(dirt<.03)return pic0(i,u,lk);float k=cover(u,float(i)),d=.30*sqrt(dirt);d=mix(d,1.,k);vec2 w=u+vec2(wav(u.y,k)*d*(1.+.5*k),0.);float sm=.003+.078*k;vec3 c=vec3(0.),n=vec3(0.);
 for(int j=0;j<9;j++){float t=float(j)/8.*2.-1.;vec3 g=max(vec3(0.),1.-abs(vec3(t+.55,t,t-.55))*1.35);c+=pic0(i,w+vec2(t*sm,(h1(vec2(float(j),floor(u.y*90.)))-.5)*.07*k),lk+2.5*k).rgb*g;n+=g;}c/=n;
 float l=dot(c,vec3(.3,.6,.1));c=mix(c,vec3(l),.35*d);c=mix(c,c*c*.62,k*.85);vec3 th=thread(u,k);c=c*(1.-.45*k)+th*(.06+1.12*k)*d;return vec4(c,1.);}'''
MAIN=r''' vec3 c;
 if(k<0)c=shell(o,rd);
 else{vec3 ce=G[k].xyz;float r=G[k].w;vec3 p=o+rd*best,n=(p-ce)/r;float e=op[k];float ior=mix(1.17,1.012,e);vec3 d1=refract(rd,n,1./ior);float th=-2.*dot(p-ce,d1);vec3 x=p+d1*th,n2=-(x-ce)/r;vec3 d2=refract(d1,n2,ior);if(dot(d2,d2)<.1)d2=reflect(d1,n2);
  c=shell(x,d2);
  // the memory: a card with a face, a back and a thickness, turning inside the bubble
  vec2 hs=asp[k]/length(asp[k])*mix(.80,.86,e);const float hz=.013;lk=max(0.,log2(640./(hs.y*r/(best*fv)*R.y))-.35);vec3 v=n;vec3 a=vec3(dot(v,CR[k]),dot(v,CP[k]),dot(v,CN[k])),b=vec3(dot(d1,CR[k]),dot(d1,CP[k]),dot(d1,CN[k]));
  float t=0.,ms=1e3;vec3 qm=a;if(a.z*b.z<0.&&abs(a.z)>hz)t=(abs(a.z)-hz)/max(abs(b.z),.02);
  t=min(t,2.);for(int i=0;i<26;i++){vec3 q=a+b*t;vec2 dd=abs(q.xy)-hs+.055;float sd=length(max(dd,0.))+min(max(dd.x,dd.y),0.)-.055;vec2 w=vec2(sd,abs(q.z)-hz);float s=length(max(w,0.))+min(max(w.x,w.y),0.);if(s<ms){ms=s;qm=q;}if(s<.0012||t>2.1)break;t+=s;}
  float px=1.6/(R.y*r)*2.;float al=1.-smoothstep(px*.3,px*1.6,ms);
  if(al>0.){vec2 dd=abs(qm.xy)-hs+.055;float sd=length(max(dd,0.))+min(max(dd.x,dd.y),0.)-.055;float side=sign(a.z-0.),fs=qm.z>=0.?1.:-1.;vec3 N=CN[k]*fs;vec2 uv2=vec2(.5+fs*qm.x/hs.x*.5,.5-qm.y/hs.y*.5);uv2=clamp(uv2,.002,.998);vec3 mc;float lum;
   if(abs(qm.z)<hz*.75&&sd>-.012){mc=mix(vec3(.62,.50,.33),vec3(.75,.55,.22),step(.5,kd[k]));N=normalize(CR[k]*qm.x+CP[k]*qm.y);}
   else if(fs>0.){mc=lin(pic(k,uv2).rgb);if(kd[k]>.5&&kd[k]<2.5)mc=mix(mc,vec3(.80,.72,.58),smoothstep(-.050,-.046,sd));}
   else{vec3 b0=pic(k+3,uv2).rgb;mc=lin(b0);lum=dot(b0,vec3(.3,.6,.1));if(kd[k]>.5){float f=smoothstep(.42,.60,lum)*smoothstep(.10,.25,b0.r-b0.b);vec3 rf=reflect(d1,normalize(N+.03*(vec3(vn(qm.xy*40.),vn(qm.xy*40.+9.),.5)-.5)));mc=mix(mc,pano(rf,3.5)*vec3(1.,.72,.34)*.55+vec3(.50,.32,.10)*.55,f);}}
   float li=.62+.45*max(0.,dot(N,normalize(vec3(.35,-.55,.7))))+.38*max(0.,-dot(N,d1));mc*=(kd[k]<.5?.84:1.12)*li;mc+=pano(reflect(d1,N),4.)*(.02+.25*pow(1.-abs(dot(N,d1)),4.));
   float sh=pow(max(0.,1.-abs(dot(qm.xy,vec2(.8,.6))-.9+1.8*fract(T*.07+float(k)*.33))),14.);c=mix(c,mc+sh*.08,al);}
  float fr=.04+.96*pow(1.-max(0.,dot(-rd,n)),mix(4.,6.,e));c=mix(c,shell(p,reflect(rd,n)),min(1.,fr));c+=vec3(1.,.72,.4)*pow(1.-max(0.,dot(-rd,n)),3.)*.30*(1.-e*.4);
  vec3 l=normalize(vec3(.7,-.32,.75));c+=pow(max(0.,dot(reflect(rd,n),l)),420.)*7.;}
 {vec3 F=vec3(ty.y,ty.x,0.);float t=(-.1-dot(o,F))/dot(rd,F);if(t>0.&&t<best){vec3 h=o+rd*t;vec2 q=vec2(h.x*ty.x-h.y*ty.y,h.z-.72);vec2 u=vec2(.5+q.x/1.6,.5-q.y/1.3333);if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){vec2 g=texture(TT,u).rg;c=mix(c,c*vec3(.30,.27,.25),smoothstep(0.,.75,g.g)*.85*ttl);c=mix(c,vec3(2.9,2.05,1.0)*(.86+.30*vn(q*26.+T*.35)),g.r*.96*ttl);}}}
'''
BACK=r''' // ---------- cards ----------
 const KD={text:0,image:1,video:2,audio:3},BC={1:['#1d4a3e','#123329'],2:['#7c2c20','#54190f'],3:['#24406a','#152747']};
 function rr(x,a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath();}
 function backOf(kd,asp,front){const H=asp[0]>asp[1]?512:640,W=Math.round(H*asp[0]/asp[1]),c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
  if(!kd){const g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,'#dcc79e');g.addColorStop(.5,'#d0b98c');g.addColorStop(1,'#bda274');x.fillStyle=g;x.fillRect(0,0,W,H);let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647;
   for(let i=0;i<1500;i++){x.fillStyle=`rgba(${R()<.5?'110,80,40':'255,248,228'},${.10+.20*R()})`;x.fillRect(R()*W,R()*H,1+R()*14,1+R()*1.4);}
   for(let i=0;i<7;i++){const a=R()*W,b=R()*H,r=20+R()*70,q=x.createRadialGradient(a,b,0,a,b,r);q.addColorStop(0,'rgba(120,75,30,.26)');q.addColorStop(1,'rgba(140,95,45,0)');x.fillStyle=q;x.fillRect(0,0,W,H);}
   x.save();x.globalAlpha=.20;x.globalCompositeOperation='multiply';x.translate(W,0);x.scale(-1,1);x.drawImage(front,0,0,W,H);x.restore(); // the ink shows through, mirrored
   const e=x.createLinearGradient(0,0,0,H);e.addColorStop(0,'rgba(120,80,35,.22)');e.addColorStop(.08,'rgba(120,80,35,0)');e.addColorStop(.92,'rgba(120,80,35,0)');e.addColorStop(1,'rgba(120,80,35,.25)');x.fillStyle=e;x.fillRect(0,0,W,H);
   for(const[y,a]of[[H/2,.45]]){x.fillStyle=`rgba(110,75,35,${a})`;x.fillRect(0,y,W,1.6);x.fillStyle='rgba(255,246,220,.6)';x.fillRect(0,y+1.6,W,1.6);}return c;}
  const[a,b]=BC[kd],G='#e6bd68',g=x.createRadialGradient(W/2,H/2,20,W/2,H/2,H*.7);g.addColorStop(0,a);g.addColorStop(1,b);x.fillStyle=g;x.fillRect(0,0,W,H);x.strokeStyle=G;x.lineJoin=x.lineCap='round';
  // old begonia-glass lattice
  x.save();rr(x,36,36,W-72,H-72,16);x.clip();x.lineWidth=1.8;x.globalAlpha=.62;const s=58,ox=W/2%s,oy=H/2%s;for(let i=-1;i<W/s+1;i++)for(let j=-1;j<H/s+1;j++){const X=ox+i*s,Y=oy+j*s;for(let q=0;q<4;q++){const t=q*Math.PI/2;x.beginPath();x.ellipse(X+Math.cos(t)*s*.235,Y+Math.sin(t)*s*.235,s*.235,s*.15,t,0,7);x.stroke();}x.beginPath();x.arc(X,Y,4,0,7);x.stroke();x.beginPath();x.moveTo(X+s/2-6,Y+s/2);x.lineTo(X+s/2,Y+s/2-6);x.lineTo(X+s/2+6,Y+s/2);x.lineTo(X+s/2,Y+s/2+6);x.closePath();x.stroke();}x.restore();
  x.lineWidth=5;rr(x,22,22,W-44,H-44,24);x.stroke();x.lineWidth=2;rr(x,34,34,W-68,H-68,17);x.stroke();
  const m=Math.min(W,H)*.245;x.translate(W/2,H/2);x.beginPath();for(let i=0;i<=96;i++){const t=i/96*6.2832,r=m*(1.10+.06*Math.cos(t*8));x[i?'lineTo':'moveTo'](Math.cos(t)*r,Math.sin(t)*r);}x.closePath();x.fillStyle=b;x.fill();x.lineWidth=4;x.stroke();x.lineWidth=1.6;x.beginPath();x.arc(0,0,m*.93,0,7);x.stroke();
  const u=m/100;x.scale(u,u);x.lineWidth=7;x.fillStyle=G;
  if(kd===1){rr(x,-54,-42,108,84,9);x.stroke();x.beginPath();x.arc(24,-16,10,0,7);x.fill();x.beginPath();x.moveTo(-44,30);x.lineTo(-16,-8);x.lineTo(6,18);x.lineTo(20,4);x.lineTo(44,30);x.closePath();x.fill();}
  else if(kd===2){rr(x,-56,-40,112,80,9);x.stroke();for(const y of[-31,31])for(let i=-2;i<3;i++)x.fillRect(i*20-5,y-4,10,8);x.beginPath();x.moveTo(-13,-19);x.lineTo(21,0);x.lineTo(-13,19);x.closePath();x.fill();}
  else{x.beginPath();x.moveTo(-18,34);x.lineTo(-18,-36);x.lineTo(34,-46);x.lineTo(34,24);x.stroke();x.beginPath();x.ellipse(-31,36,15,11,-.35,0,7);x.fill();x.beginPath();x.ellipse(21,26,15,11,-.35,0,7);x.fill();x.lineWidth=12;x.beginPath();x.moveTo(-18,-27);x.lineTo(34,-37);x.stroke();}
  return c;}
 // a cassette whose reels turn while the sound plays
 function tape(m){const c=m.src,x=c.getContext('2d'),W=c.width,H=c.height,el=m.el,D=isFinite(el.duration)&&el.duration||1,p=clamp(el.currentTime/D);if(!el.paused)m.rot=(m.rot||0)+.075;const rot=m.rot||0;
  x.fillStyle='#e9dcc0';x.fillRect(0,0,W,H);rr(x,18,16,W-36,H-32,22);const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#4b433b');g.addColorStop(1,'#26211c');x.fillStyle=g;x.fill();x.strokeStyle='#6a6056';x.lineWidth=2;x.stroke();
  for(const[a,b]of[[36,34],[W-36,34],[36,H-34],[W-36,H-34]]){x.fillStyle='#8b8176';x.beginPath();x.arc(a,b,6,0,7);x.fill();x.fillStyle='#2b2520';x.fillRect(a-4,b-1,8,2);}
  rr(x,54,38,W-108,H-150,12);x.fillStyle='#f3ead4';x.fill();x.fillStyle='#b5432f';x.fillRect(54,104,W-108,16);x.fillStyle='#d99a35';x.fillRect(54,124,W-108,8);
  x.fillStyle='#33241a';x.textAlign='center';x.textBaseline='middle';x.font='42px "LXGW WenKai TC","Kaiti TC",serif';x.fillText(mem.title||'',W/2,72,W-160);
  const cy=192,rx=[W/2-112,W/2+112];rr(x,W/2-172,cy-46,344,92,46);x.fillStyle='#2c2621';x.fill();x.save();rr(x,W/2-66,cy-34,132,68,6);x.fillStyle='#120e0b';x.fill();x.clip();for(let i=0;i<2;i++){const r=58+(i?p:1-p)*58;x.fillStyle='#4a2c1b';x.beginPath();x.arc(rx[i],cy,r,0,7);x.fill();}x.restore();
  for(const a of rx){x.fillStyle='#efe6d2';x.beginPath();x.arc(a,cy,33,0,7);x.fill();x.fillStyle='#2c2621';x.beginPath();x.arc(a,cy,22,0,7);x.fill();x.fillStyle='#efe6d2';for(let i=0;i<6;i++){x.save();x.translate(a,cy);x.rotate(rot+i*1.0472);x.fillRect(-3.5,-24,7,11);x.restore();}}
  const n=m.peaks.length,x0=70,w=(W-140)/n;for(let i=0;i<n;i++){const h=5+m.peaks[i]*50;x.fillStyle=i/n<=p?'#f0b848':'#8d8175';x.fillRect(x0+i*w,H-72-h/2,Math.max(2,w-3),h);}
  const f=t=>`${t/60|0}:${String(t%60|0).padStart(2,0)}`;x.fillStyle='#d8cbb5';x.font='20px system-ui,sans-serif';x.textAlign='left';x.fillText(f(el.currentTime),70,H-32);x.textAlign='right';x.fillText(f(D),W-70,H-32);}
'''
def apply(s,rep_=None):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b,n)
    i=s.index("const IN=LIB+"); H,s=s[:i],s[i:]
    rep("const float SR=4.;",GL)
    a=s.index("vec4 pic0("); b=s.index("\n",a); s=s[:a]+PIC+s[b:]
    a=s.index("vec4 pic(int i,vec2 u){"); b=s.index("void main(){vec2 s=",a); s=s[:a]+COVER+"\n"+s[b:]
    a=s.index(" vec3 c;\n if(k<0)c=shell(o,rd);"); b=s.index(" c=mix(vec3(1.3,1.0,.62),c,born)",a); s=s[:a]+MAIN+s[b:]
    # particles: finer, more of them, and they turn with the title
    rep("uniform vec4 fg;out float al;","uniform vec4 fg,ty;out float al;"); rep("vec3 q=mix(g,b.xyz,d);","vec2 m0=normalize(mix(ty.xy,ty.zw,s));vec3 q=mix(g,vec3(m0.x*b.x+m0.y*b.y,-m0.y*b.x+m0.x*b.y,b.z),d);")
    rep("q+=d*.012*","q+=d*.005*"); rep("mix(.018+.02*s*s,.0098,d)","mix(.018+.02*s*s,.0058,d)"); rep("al=mix(.5,.95,d)","al=mix(.5,.62,d)")
    # title
    a=s.index(" function words(t){"); b=s.index("\n",a)
    s=s[:a]+r''' const lines=t=>{const n=[...t].length;if(!/[\u3000-\u9fff]/.test(t))return wrap(t,14);return n<=5?[t]:wrap(t,n<=8?Math.ceil(n/2):n<=14?7:n<=36?9:12);};
 function words(t){const W=1080,H=900,c=document.createElement('canvas'),x=c.getContext('2d',{willReadFrequently:true});c.width=W;c.height=H;const ls=lines(t);x.fillStyle='#000';x.fillRect(0,0,W,H);x.textAlign='center';x.textBaseline='middle';x.font='100px "LXGW WenKai TC","Kaiti TC","BiauKai",serif';const fs=Math.min(210,100*900/Math.max(...ls.map(l=>x.measureText(l).width)),700/ls.length/1.25);x.font=`700 ${fs}px "LXGW WenKai TC","Kaiti TC","BiauKai",serif`;const put=()=>ls.forEach((l,i)=>x.fillText(l,W/2,H/2+(i-(ls.length-1)/2)*fs*1.25));
  x.fillStyle=x.shadowColor='#0f0';x.shadowBlur=70;put();x.shadowBlur=34;put();x.shadowBlur=0;x.globalCompositeOperation='lighter';x.fillStyle='#f00';put();if(tex.tt)gl.deleteTexture(tex.tt);tex.tt=mkTex(c,{mip:1});
  const d=x.getImageData(0,0,W,H).data,pts=[];for(let j=0;j<H;j+=2)for(let i=0;i<W;i+=2)if(d[(j*W+i)*4]>110)pts.push([(i-W/2)/W*1.6,(H/2-j)/W*1.6]);return pts;}'''+s[b:]
    rep("words(mem.text||'')","words(mem.title||mem.text||'')"); rep("mem.text+(mem.from||'')","mem.text+(mem.from||'')+(mem.title||'')")
    rep(" function content(){",BACK+" function content(){")
    a=s.index("const add=(src,w,h,live)=>"); b=s.index("add(letter(),512,640);}",a)+len("add(letter(),512,640);}")
    s=s[:a]+r'''const add=(kind,src,w,h,live,x)=>{const a=clamp(Math.sqrt(w/h),.6,1.7),kd=KD[kind],asp=[a,1/a],m={t:mkTex(src,{mip:!live}),asp,src,live,kd,...x};m.b=mkTex(backOf(kd,asp,src),{mip:1});MD.push(m);if(live)vids.push(m);};for(const m of mem.media||[]){if(m.kind==='clip'){vimg=m.image;clipFrame(0);add('video',vcan,384,512,1);}else if(m.audio){const c=document.createElement('canvas');c.width=640;c.height=420;const x={src:c,el:m.audio,peaks:m.peaks};tape(x);add('audio',c,640,420,1,{el:m.audio,peaks:m.peaks,tape:1});}else add(m.video?'video':'image',m.src,m.w,m.h,m.video?1:0);}add('text',letter(),512,640);I.cy=[0,0,0];I.cp=[0,0,0];I.flip=0;I.ty=I.tz=I.yaw;}'''+s[b:]
    rep("for(const m of MD)gl.deleteTexture(m.t);","for(const m of MD){gl.deleteTexture(m.t);gl.deleteTexture(m.b);}")
    rep("if(m.src===vcan)clipFrame(T);","if(m.src===vcan)clipFrame(T);if(m.tape)tape(m);")
    # the panorama with the far half built and real depth of field
    rep("const need=[...(mode==='inside'?[]:['amb','sun','z','map'].map(x=>env+'_'+x)),env+'_pano']","const need=mode==='inside'?[env+'_panoin']:[...['amb','sun','z','map'].map(x=>env+'_'+x),env+'_pano']")
    rep("PANO:tex[(opt.home||'city')+'_pano'],P0:md(0),P1:md(1),P2:md(2),","PANO:tex[(opt.home||'city')+'_panoin'],P0:md(0),P1:md(1),P2:md(2),B0:(MD[0]||MD[0]).b,B1:(MD[1]||MD[0]).b,B2:(MD[2]||MD[0]).b,TT:tex.tt,"); rep("cubes(pr,5);","cubes(pr,9);")
    rep("clamp(cv.clientWidth/cv.clientHeight*2.15,.9,1.12)","Math.min(1.12,(cv.clientWidth/cv.clientHeight*.62*2.35*.93)*Math.hypot(...((MD[i]||MD[0]).asp))/((MD[i]||MD[0]).asp[0]*.86))")
    rep("[[-.29,-.45,-.16,.39],[.31,-.45,-.58,.36],[-.24,-.45,-1.03,.34]]","[[-.29,-.45,-.07,.39],[.31,-.45,-.47,.36],[-.25,-.45,-.88,.34]]")
    rep("[.30,-.45,-.94,.36]]","[.30,-.45,-.80,.36]]")
    rep("(1-.90*Math.max(...I.op))","(1-.975*Math.max(...I.op))")
    rep("ls=wrap(mem.text,n<=24?7:n<=60?9:11)","pl=n<=24?7:n<=60?9:11,ls=wrap(mem.text,Math.ceil(n/Math.ceil(n/pl)))")
    rep("gl.uniform1fv(pr.u.op,I.op);",r'''gl.uniform1fv(pr.u.op,I.op);{const near=(a,b)=>b+Math.round((a-b)/6.28318)*6.28318,k6=Math.min(1,dt*5.5),A=[[],[],[]];I.ty+=(I.yaw-I.ty)*Math.min(1,dt*5);I.tz+=(I.yaw-I.tz)*Math.min(1,dt*2.2);
    for(let i=0;i<3;i++){const o=I.open===i,ty=o?near(I.cy[i],I.yaw+(I.flip?Math.PI:0)):near(I.cy[i],still.matches?0:.16*Math.sin(T*.55+i*1.9)),tp=o?(I.flip?-I.pit:I.pit):0;I.cy[i]+=(ty-I.cy[i])*k6;I.cp[i]+=(tp-I.cp[i])*k6;const y=I.cy[i],p=I.cp[i],f=[Math.sin(y)*Math.cos(p),Math.cos(y)*Math.cos(p),Math.sin(p)],r=[Math.cos(y),-Math.sin(y),0];A[0].push(...r);A[1].push(...V.cross(r,f));A[2].push(-f[0],-f[1],-f[2]);}
    gl.uniform3fv(pr.u.CR,A[0]);gl.uniform3fv(pr.u.CP,A[1]);gl.uniform3fv(pr.u.CN,A[2]);gl.uniform1fv(pr.u.kd,[0,1,2].map(i=>(MD[i]||MD[0]).kd));I.tv=[Math.cos(I.ty),Math.sin(I.ty),Math.cos(I.tz),Math.sin(I.tz)];gl.uniform4fv(pr.u.ty,I.tv);gl.uniform1f(pr.u.ttl,ease(clamp(I.form*1.5-.5))*(1-Math.max(...I.op)));}''')
    rep("gl.uniform4f(d.u.fg,...I.fg,0);","gl.uniform4f(d.u.fg,...I.fg,0);gl.uniform4fv(d.u.ty,I.tv);")
    # tap: open a card, tap it again to turn it over, tap beside it to put it back
    rep("if(I.open>=0)api.open(-1);else{const c=camIn()","{const c=camIn()"); rep("if(k>=0)api.open(k);else I.burst=.5;","if(I.open>=0){if(k===I.open){I.flip^=1;wake=T;on('flip',I.flip);}else api.open(k);}else if(k>=0)api.open(k);else I.burst=.5;")
    rep("open(i){I.open=i;","open(i){I.open=i;I.flip=0;")
    return H+s

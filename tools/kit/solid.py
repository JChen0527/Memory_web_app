# ===== real collision from the scene models, softer contact shadows, equal balls =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    # --- distance field ---
    rep(" const ground=(x,y)=>",""" const SD={},NX=65,NY=91,NZ=46;
 const loadSd=async(k,u)=>{if(!u||k in SD)return;SD[k]=null;try{const r=await fetch(u);if(!r.ok)throw 0;const a=new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()),n=NX*NY;if(a.length!==n*NZ)throw 0;for(let i=n;i<a.length;i++)a[i]=(a[i]+a[i-n])&255;SD[k]=a;}catch{delete SD[k];}};
 const dist=(D,x,y,z)=>{const a=clamp((x+3.2)*10,0,NX-1.001),b=clamp((y+3.2)*10,0,NY-1.001),c=clamp((z+.4)*10,0,NZ-1.001),i=a|0,j=b|0,k=c|0,u=a-i,v=b-j,w=c-k,o=(k*NY+j)*NX+i,q=o+NX*NY,f=o=>(D[o]*(1-u)+D[o+1]*u)*(1-v)+(D[o+NX]*(1-u)+D[o+NX+1]*u)*v;return(f(o)*(1-w)+f(q)*w)/255*1.8-.5;};
 const ground=(x,y)=>""")
    rep("if(dead)return;tex[k]=mkTex(b,{mip:","if(dead)return;tex[k]=mkTex(b,{mip:")
    rep("await Promise.all(need.map(async k=>{","await Promise.all([loadSd(env,im[env+'_sdf']),...need.map(async k=>{")
    i=s.index("await Promise.all([loadSd("); j=s.index("}));if(dead)return;",i); s=s[:j]+"})]);if(dead)return;"+s[j+len("}));if(dead)return;"):]
    rep("    for(const s of E.solids){","""    const D=SD[st.mode];if(D){const p=b.p,d=dist(D,...p);if(d<b.r){const e=.08,n=[dist(D,p[0]+e,p[1],p[2])-dist(D,p[0]-e,p[1],p[2]),dist(D,p[0],p[1]+e,p[2])-dist(D,p[0],p[1]-e,p[2]),dist(D,p[0],p[1],p[2]+e)-dist(D,p[0],p[1],p[2]-e)],l=Math.hypot(...n);if(l>.01){const m=n.map(x=>x/l);if(!(m[2]>.85&&p[2]-b.r<ground(p[0],p[1])+.10))con(b,m,Math.min(.25,(b.r-d)*.85));}}}
    else for(const s of E.solids){""")
    rep("if(sp>30)b.v=b.v.map(x=>x*30/sp)","if(sp>16)b.v=b.v.map(x=>x*16/sp)")
    # --- every ball in a pile has the same size, ten at most ---
    rep("Math.min(14,(opt.shelf||Array(14)).length)","Math.min(10,(opt.shelf||Array(10)).length)"); rep("Array.from({length:14},(_,i)=>({i,p:","Array.from({length:10},(_,i)=>({i,p:")
    i=s.index("r:(.40+.18*rnd())"); j=s.index(",q:rq()",i); s=s[:i]+"r:.54"+s[j:]
    # --- contact shade that covers grass and soil alike; blades in front of a ball fade instead of breaking up ---
    rep("float low=smoothstep(1.3,.0,gp.z);c=A*","float low=smoothstep(1.3,.0,gp.z),veg=soft>0.&&snow<.5?1.:0.;c=A*"); rep("sha(gp,-1),bm*low)","sha(gp,-1),bm*low*(1.-.30*veg))")
    rep(" for(int i=0;i<N;i++){vec3 v=gp-S[i].xyz;float l2=dot(v,v)/(S[i].w*S[i].w);c+="," {float ct=0.;for(int i=0;i<N;i++){float r=S[i].w;vec2 d=(gp.xy-S[i].xy)/r;ct=max(ct,min(1.,1.75*pow(1./(1.+dot(d,d)*1.15),1.6))*(1.-smoothstep(0.,1.1*r,S[i].z-r-gp.z)));}c*=1.-ct*low*mix(.80,.30,snow)*(MANY==0?1.:.7);}\n for(int i=0;i<N;i++){vec3 v=gp-S[i].xyz;float l2=dot(v,v)/(S[i].w*S[i].w);c+=")
    rep("if(k>=0&&zb<ze+.02){","float cv=0.;if(k>=0){if(veg>0.){vec2 e=vec2(1.1/624.,1.1/1350.);cv=(step(zb,zat(g)+.02)*2.+step(zb,zat(g+vec2(e.x,0.))+.02)+step(zb,zat(g-vec2(e.x,0.))+.02)+step(zb,zat(g+vec2(0.,e.y))+.02)+step(zb,zat(g-vec2(0.,e.y))+.02))/6.;cv=smoothstep(.12,.62,cv);}else cv=step(zb,ze+.02);}if(cv>0.){vec3 c0=c;")
    rep("c=mix(bc,c,sunk*smoothstep(.10,.0,p.z));}","c=mix(c0,mix(bc,c,sunk*smoothstep(.10,.0,p.z)),cv);}")
    rep(" const api={"," const api={get picked(){return sel;},hard:p=>SD[st.mode]?dist(SD[st.mode],...p):null,")
    # the glow of the last pick must not follow a ball out of the pile
    rep("many=!!opt.pile;const n=","many=!!opt.pile;sel=-1;const n=")
    return s

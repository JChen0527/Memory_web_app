# the phone may take the 3D context away (Chrome shows a sad face): put everything back in place. and hold on to fewer scenes, so it happens less
def apply(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    # loading is needed by both go() and revive()
    rep(" async function go(mode){ // load what the mode needs, then switch\n  const im=opt.img;const env="," const fetchFor=async mode=>{const im=opt.img;const env=")
    rep("near:/_z$/.test(k)});})]);if(dead)return;\n  keepLast();","near:/_z$/.test(k)});})]);};\n"
""" const flat=mode=>{if(!tex[mode+'_gh']){@GH@}tex.mask=tex.mask||mkTex(null,{w:MW,h:MH,data:mb,rep:1});tex.tr=tex.tr||mkTex(null,{w:TW,h:TH,data:tb});tex.f=tex.f||mkTex(null,{w:FW,h:FH,data:ffb});mDirty=tDirty=true;};
 // only this scene and the one before stay in graphics memory; the rest comes back from the browser cache
 const REC=[];const trim=()=>{const e=st.mode==='inside'?null:st.mode;if(e){const i=REC.indexOf(e);if(i>=0)REC.splice(i,1);REC.unshift(e);}for(const o of REC.splice(2)){for(const k of['amb','alb','nrm','ind','z','pano','gh'])if(tex[o+'_'+k]){gl.deleteTexture(tex[o+'_'+k]);delete tex[o+'_'+k];}for(const c of CAST[o]||[])for(const b of[c.v,c.i,c.m])gl.deleteBuffer(b);delete CAST[o];delete SD[o];}
  const keep=st.mode==='inside'?(opt.home||'city')+'_panoin':'';for(const k in tex)if(/_panoin$/.test(k)&&k!==keep){gl.deleteTexture(tex[k]);delete tex[k];}};
 let lost=false,going=Promise.resolve(),run=null,wakeUp=null,back=null;
 const go=mode=>going=going.catch(()=>{}).then(()=>back).then(()=>run=go1(mode));
 async function revive(){await run?.catch(()=>{});for(const o of[prog,tex,CAST,SB,GRAB])for(const k in o)delete o[k];REC.length=0;CU=null;VT=null;SW=null;skyKey='';I.buf=null;buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const m=st.mode;if(!ready||!m){await go1(opt.mode);return;}await fetchFor(m);if(dead||gl.isContextLost())return;if(m==='inside'){MD=[];mk('in',VS,IN);mk('dust',PV,PF);const o=I.open;dust();content();I.open=o;}else{mk(pk,VS,WORLD(+pk.match(/\\d+/)[0],many));flat(m);names();}tex.mk1=mkTex(null,{w:1,h:1,data:new Uint8Array(4)});CU=bakeCubes();trim();}
 cv.addEventListener('webglcontextlost',e=>{if(dead)return;e.preventDefault();if(lost)return;lost=true;drag=null;P.on=false;if(!back)back=new Promise(r=>{wakeUp=r;});on('lost');});
 cv.addEventListener('webglcontextrestored',async()=>{if(dead)return;const w=wakeUp;try{await revive();if(gl.isContextLost())return;lost=false;back=null;wake=T;frame(0);on('back');}catch(e){console.error(e);on('stuck');}w?.();});
 async function go1(mode){ // load what the mode needs, then switch
  await fetchFor(mode);if(dead)return;
  keepLast();""")
    i=s.index("if(!tex[mode+'_gh']){const t="); j=s.index("const n=many?Math.max(1,",i); body=s[i:j]; s=s[:i]+"flat(mode);"+s[j:]
    s=s.replace("@GH@",body[len("if(!tex[mode+'_gh']){"):-1])
    rep("mDirty=tDirty=true;tex.mask=tex.mask||mkTex(null,{w:MW,h:MH,data:mb,rep:1});tex.tr=tex.tr||mkTex(null,{w:TW,h:TH,data:tb});tex.f=tex.f||mkTex(null,{w:FW,h:FH,data:ffb});st.cleaning=false;","mDirty=tDirty=true;st.cleaning=false;")
    rep("if(!CU)CU=bakeCubes();st.mode=mode;wake=T;ready=true;","if(!CU)CU=bakeCubes();st.mode=mode;trim();wake=T;ready=true;")
    rep("scale=1,slow=0;const prog={},tex={},buf=gl.createBuffer();","scale=1,slow=0,buf=gl.createBuffer();const prog={},tex={};")
    rep("if(nap||!vis||!ready||document.hidden){","if(nap||!vis||!ready||lost||document.hidden){")
    rep("const keepLast=()=>{if(!ready||SW||dead)return;","const keepLast=()=>{if(!ready||SW||dead||gl.isContextLost())return;")
    rep(".catch(e=>{console.error(e);on('fail');});raf=",".catch(e=>{if(lost)return;console.error(e);on('fail');});raf=")
    rep("const api={floor(v)","const api={get held(){return Object.keys(tex).length;},get lost(){return lost;},floor(v)")
    return s

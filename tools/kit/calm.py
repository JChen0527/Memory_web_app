# ===== doing less when nobody can see the difference: covered scenes stop, still data is not sent again, a phone lying still may rest =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    # depth files packed by scripts/depth.mjs: 'MLZ1', width, height, then deflate of the high bytes and the low bytes, each stored as the difference from a guess
    rep("const d=new Uint8Array(await f.arrayBuffer()),v=new DataView(d.buffer);if(v.getUint32(0)!==0x89504E47)throw 0;",r"""const d=new Uint8Array(await f.arrayBuffer()),v=new DataView(d.buffer);if(v.getUint32(0)===0x4D4C5A31){const w=v.getUint16(4),h=v.getUint16(6),n=w*h,b=new Uint8Array(await new Response(new Blob([d.subarray(8)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());if(b.length!==n*2)throw 0;const p=new Uint16Array((w+1)*(h+1)),o=new Uint8Array(n*4);
  for(let y=0,i=0;y<h;y++)for(let x=0,k=(y+1)*(w+1)+1;x<w;x++,k++,i++){const L=p[k-1],U=p[k-w-1],C=p[k-w-2],mx=L>U?L:U,mn=L>U?U:L,g=C>=mx?mn:C<=mn?mx:L+U-C,z=b[i]<<8|b[n+i],q=p[k]=g+(z&1?-(z+1>>1):z>>1);o[i*4]=q>>8;o[i*4+1]=q;o[i*4+3]=255;}
  return{width:w,height:h,data:o};}
 if(v.getUint32(0)!==0x89504E47)throw 0;""")
    rep("}catch{return createImageBitmap(f,{premultiplyAlpha:'none',colorSpaceConversion:'none'});}};","}catch(e){if(/\\.bin/.test(u))throw e;return createImageBitmap(f,{premultiplyAlpha:'none',colorSpaceConversion:'none'});}};")
    # the grass and the tracks are sent to the graphics chip only when a value really changed
    rep("fd[i]=clamp(fd[i]+fvv[i]*dt*3.2,-1,1);}for(let i=0;i<FW*FH;i++){ffb[i*4]=127.5+fd[i*2]*127;ffb[i*4+1]=127.5+fd[i*2+1]*127;}gl.bindTexture(gl.TEXTURE_2D,tex.f);","fd[i]=clamp(fd[i]+fvv[i]*dt*3.2,-1,1);if(Math.abs(fd[i])+Math.abs(fvv[i])<1e-5)fd[i]=fvv[i]=0;}let ch=sentF!==tex.f;for(let i=0;i<FW*FH;i++)for(let c=0;c<2;c++){const j=i*4+c,o=ffb[j];ffb[j]=127.5+fd[i*2+c]*127;if(ffb[j]!==o)ch=true;}if(ch){sentF=tex.f;gl.bindTexture(gl.TEXTURE_2D,tex.f);")
    rep("gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,FW,FH,gl.RGBA,gl.UNSIGNED_BYTE,ffb);}","gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,FW,FH,gl.RGBA,gl.UNSIGNED_BYTE,ffb);}}")
    rep("{const f=1-dt*(st.mode==='snow'?.006:SANDY[st.mode]?.02:.10);for(let i=0;i<TW*TH;i++){const k=i*3;tr[k]*=f;tr[k+1]*=f;tr[k+2]*=f;tb[i*4]=127.5+tr[k]*127;tb[i*4+1]=127.5+tr[k+1]*127;tb[i*4+2]=127.5+tr[k+2]*127;}gl.bindTexture(gl.TEXTURE_2D,tex.tr);","{trT+=dt;if(T-wake<4||rest<1||trT>.25||sentT!==tex.tr){const f=1-trT*(st.mode==='snow'?.006:SANDY[st.mode]?.02:.10);trT=0;let ch=sentT!==tex.tr;for(let i=0;i<TW*TH;i++)for(let c=0;c<3;c++){const k=i*3+c,j=i*4+c,o=tb[j];tr[k]*=f;tb[j]=127.5+tr[k]*127;if(tb[j]!==o)ch=true;}if(ch){sentT=tex.tr;gl.bindTexture(gl.TEXTURE_2D,tex.tr);")
    rep("gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,TW,TH,gl.RGBA,gl.UNSIGNED_BYTE,tb);}","gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,TW,TH,gl.RGBA,gl.UNSIGNED_BYTE,tb);}}}")
    rep(" const MAXPX="," let sentF=null,sentT=null,trT=0;const MAXPX=")
    # a phone that is held still sends motion events all the time: only a real tilt keeps the scene awake
    rep("if(!seen){seen=1;on('sensor');}rest=0;};","if(!seen){seen=1;on('sensor');}const up=!!(tilt[0]||tilt[1]);if(up||tipped){rest=0;wake=T;}tipped=up;};")
    rep("lastA=[g.x,g.y,g.z];wake=T;};addEventListener('devicemotion',mo);","lastA=[g.x,g.y,g.z];};addEventListener('devicemotion',mo);")
    rep(" let lastA=null,base=null,"," let tipped=false,lastA=null,base=null,")
    # hush: something covers the scene. It keeps the last picture and draws again only if the size changed or somebody changed the scene. eco: slower while nothing moves
    rep(" let big=0,nap=false;function loop(t){"," let big=0,nap=false,hush=false,eco=!!opt.eco,due=3,sw=0,sh=0,sn=0;function loop(t){")
    rep("lost||document.hidden){last=t;return;}","""lost||document.hidden){last=t;return;}
  if(hush&&!SW&&!(st.zoomTo>st.zoom)){const w=cv.clientWidth,h=cv.clientHeight,n=SKT?SKT.on:0;if(w!==sw||h!==sh||n!==sn)due=3;sw=w;sh=h;sn=n;if(due<1){last=t;return;}due--;}
""")
    rep("(many&&rest>1?.12:.030)","(many&&rest>1?.12:eco?.064:.030)")
    rep("nap(v){nap=!!v;wake=T;}","nap(v){nap=!!v;wake=T;},hush(v){hush=!!v;due=3;wake=T;},get hushed(){return hush;},eco(v){eco=!!v;}")
    rep("go(opt.mode).then(()=>on('ready'))","for(const k of['go','set','setMask','age','light','regrow','content','reset','finish','foil','unpick','sense','recenter','clean','floor']){const f=api[k];api[k]=(...a)=>{due=3;const r=f(...a);r?.then?.(()=>{due=3;},()=>{});return r;};}\n go(opt.mode).then(()=>{due=3;on('ready');})")
    return s

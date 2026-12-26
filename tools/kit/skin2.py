# the ball's rust, snow, salt, sand and ivy come from scanned / grown maps (tools/skin/octa.py): one texture array, an octahedral picture per kind, fetched when a ball needs it.
# until a map has arrived (or if it never does) the drawn-by-formula surface underneath stays
import re
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
    rep("uniform samplerCube CA,CB,CC,CD,CE;const float AMP=.032;","""uniform samplerCube CA,CB,CC,CD,CE;precision highp sampler2DArray;uniform sampler2DArray SC;uniform float SK;const float AMP=.032;
bool has(float l){return mod(floor(SK/exp2(l)+.01),2.)>.5;}
vec4 scan(vec3 q,float l,float lod){q/=abs(q.x)+abs(q.y)+abs(q.z);vec2 u=q.xy;if(q.z<0.)u=(1.-abs(q.yx))*vec2(q.x<0.?-1.:1.,q.y<0.?-1.:1.);vec4 c=textureLod(SC,vec3(u*.5+.5,l),lod);return vec4(pow(c.rgb,vec3(2.2)),c.a);}""")
    rep("  float rk=raw[i];if(rk>2.5){","""  float rk=raw[i],ly=rk<.5?0.:rk<1.5?9.:rk<2.5?2.:rk,ld=max(0.,lod-1.);if(ly<8.&&has(ly)){vec4 s=scan(q.xzy,ly,ld);
   if(rk<.5){col=mix(vec3(.20,.085,.030),s.rgb,smoothstep(.05,.40,r))*mix(.72,1.,smoothstep(.2,.8,r));h=r*(.10+s.a*.72);x=0.;film*=.7;}
   else if(rk<2.5){col=mix(col,s.rgb,.75);h=h*.42+r*s.a*.55;}
   else if(rk<3.5){float bi=textureLod(SC,vec3(oct2(q.xzy),1.),min(ld,1.)).g,on=step(.02,bi)*step(bi,k.y*1.25-.12);if(bi>.02&&on<.5)s=scan(q.xzy,ly,5.)*vec4(1.12,1.12,1.10,.75);col=s.rgb;h=r*(.09+s.a*.85);x=0.;}
   else if(rk<4.5){col=s.rgb;h=r*(.08+s.a*.80);x=0.;film*=1.2;}
   else{vec4 ax=textureLod(SC,vec3(oct2(q.xzy),1.),ld);float bi=ax.r,gw=1.02-(1.-k.y)*1.15,lf=smoothstep(.20,.27,s.a),on=max(lf*step(bi,gw),smoothstep(.4,.7,ax.b)*smoothstep(.05,.2,k.y)),fill=smoothstep(.58,.98,k.y)*.96;col=mix(vec3(.020,.032,.010),s.rgb*mix(.22,1.12,smoothstep(.24,.38,s.a))*mix(.62,1.15,smoothstep(.36,.66,s.a)),on);h=max(on*(.12+s.a*.98),fill*.10);r=max(on,fill);film*=.5;}
  }else if(rk>2.5){""")
    rep("bool has(float l)","vec2 oct2(vec3 q){q/=abs(q.x)+abs(q.y)+abs(q.z);vec2 u=q.xy;if(q.z<0.)u=(1.-abs(q.yx))*vec2(q.x<0.?-1.:1.,q.y<0.?-1.:1.);return u*.5+.5;}\nbool has(float l)")
    rep("if(raw[i]>4.5){g_moss*=.30;","if(raw[i]>4.5){g_moss*=has(5.)?.12:.30;")
    rep("gl.uniform1i(pr.u[n],u0+i);});gl.activeTexture(gl.TEXTURE0);};","gl.uniform1i(pr.u[n],u0+i);});skins();gl.activeTexture(gl.TEXTURE0+u0+5);gl.bindTexture(gl.TEXTURE_2D_ARRAY,SKT.t);gl.uniform1i(pr.u.SC,u0+5);gl.uniform1f(pr.u.SK,SKT.on);gl.activeTexture(gl.TEXTURE0);};\n"
""" const SKN=['rust','aux','snow','salt','sand','ivy'],SKZ=1024;let SKT=null;const skinArr=n=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,t);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,n>1?8:1,gl.RGBA8,n,n,6);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,n>1?gl.LINEAR_MIPMAP_LINEAR:gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MAG_FILTER,n>1?gl.LINEAR:gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);return t;};
 const pixels=b=>{const c=document.createElement('canvas');c.width=c.height=SKZ;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(b,0,0,SKZ,SKZ);return x.getImageData(0,0,SKZ,SKZ).data;};
 const wearing=()=>{const o=new Set();for(const b of balls)for(const k of[b.age>.001?b.k:-1,b.k2&&b.k2[1]>.001?b.k2[0]:-1])if(k>=0&&k!==1)o.add(k);if(o.has(3)||o.has(5))o.add(1);return o;};
 function skins(){if(!SKT)SKT={t:skinArr(1),n:1,on:0,want:{}};const S=SKT,im=opt.img;for(const k of wearing()){if(S.want[k]||!im['skin_'+SKN[k]])continue;S.want[k]=1;(async()=>{const n=SKN[k],[c,h]=await Promise.all([load(im['skin_'+n]),k===1?null:load(im['skin_'+n+'_h'])]);if(dead||SKT!==S||gl.isContextLost())return;const d=pixels(c);if(h){const a=pixels(h);for(let i=3;i<d.length;i+=4)d[i]=a[i-3];}
   if(S.n===1){gl.deleteTexture(S.t);S.t=skinArr(SKZ);S.n=SKZ;}gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D_ARRAY,S.t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,k,SKZ,SKZ,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(d.buffer));gl.generateMipmap(gl.TEXTURE_2D_ARRAY);S.got=(S.got||0)|1<<k;S.on=S.got&2?S.got:S.got&~40;wake=T;})().catch(e=>{console.warn("skin",k,String(e));S.want[k]=0;S.want['x'+k]=(S.want['x'+k]||0)+1;if(S.want['x'+k]>2)S.want[k]=1;});}}""")
    rep("REC.length=0;CU=null;","REC.length=0;CU=null;SKT=null;")
    # plates are no longer all the same size
    rep('vec2 e=vec2(1.1/624.,1.1/1350.);','vec2 e=1.1/vec2(textureSize(Z,0));')
    return s

# ===== up to five files and the letter in one ball: six cards =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    i=s.index("const IN=LIB+`"); j=s.index("const PV=`",i); q=s[i:j]
    def r(a,b):
        nonlocal q
        assert a in q,a[:90]; q=q.replace(a,b)
    r("uniform sampler2D PANO,P0,P1,P2,MASK;","uniform sampler2D PANO,P0,P1,P2,P3,P4,P5,MASK;uniform highp sampler2DArray BK;"); r("uniform vec4 G[3];uniform float op[3];uniform vec2 asp[3];","uniform vec4 G[6];uniform float op[6];uniform vec2 asp[6];")
    r("uniform sampler2D B0,B1,B2,TT;uniform vec3 CR[3],CP[3],CN[3];uniform float kd[3];","uniform sampler2D TT;uniform vec3 CR[6],CP[6],CN[6];uniform float kd[6];")
    a=q.index("vec4 pic0(int i,vec2 u,float l){"); b=q.index("\n",a); q=q[:a]+"vec4 pic0(int i,vec2 u,float l){return i==0?textureLod(P0,u,l):i==1?textureLod(P1,u,l):i==2?textureLod(P2,u,l):i==3?textureLod(P3,u,l):i==4?textureLod(P4,u,l):textureLod(P5,u,l);}"+q[b:]
    r("for(int i=0;i<3;i++){vec3 v=o-G[i].xyz","for(int i=0;i<6;i++){vec3 v=o-G[i].xyz"); r("pic0(k+3,uv2,lk).rgb","textureLod(BK,vec3(uv2,float(k)),lk).rgb"); s=s[:i]+q+s[j:]
    rep("op:[0,0,0],burst","op:[0,0,0,0,0,0],burst"); rep("I.op=[0,0,0];","I.op=[0,0,0,0,0,0];"); rep("I.cy=[0,0,0];I.cp=[0,0,0];","I.cy=[0,0,0,0,0,0];I.cp=[0,0,0,0,0,0];")
    # backs share one layered texture
    rep("for(const m of MD){gl.deleteTexture(m.t);gl.deleteTexture(m.b);}","for(const m of MD)gl.deleteTexture(m.t);if(!tex.bk){tex.bk=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D_ARRAY,tex.bk);gl.texStorage3D(gl.TEXTURE_2D_ARRAY,10,gl.RGBA8,512,640,6);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D_ARRAY,k,gl.CLAMP_TO_EDGE);}")
    rep("m.b=mkTex(backOf(kd,asp,src),{mip:1});","{const c=document.createElement('canvas');c.width=512;c.height=640;c.getContext('2d').drawImage(backOf(kd,asp,src),0,0,512,640);gl.bindTexture(gl.TEXTURE_2D_ARRAY,tex.bk);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,MD.length,512,640,1,gl.RGBA,gl.UNSIGNED_BYTE,c);}")
    rep("add('text',letter(),512,640);","add('text',letter(),512,640);gl.bindTexture(gl.TEXTURE_2D_ARRAY,tex.bk);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);")
    rep("[-.25,-.45,-.88,.34]]][MD.length-1],home=[0,1,2]","[-.25,-.45,-.88,.34]],[[-.29,-.45,-.06,.33],[.30,-.45,-.20,.33],[-.31,-.45,-.66,.33],[.29,-.45,-.80,.33]],[[-.30,-.45,.08,.275],[.30,-.45,.00,.275],[-.31,-.45,-.39,.275],[.29,-.45,-.48,.275],[-.12,-.45,-.86,.27]],[[-.29,-.45,.13,.255],[.29,-.45,.05,.255],[-.30,-.45,-.32,.255],[.28,-.45,-.40,.255],[-.28,-.45,-.77,.255],[.30,-.45,-.85,.255]]][MD.length-1],home=[0,1,2,3,4,5]")
    # only refresh films that can be seen well; several at once take turns
    rep("for(const m of vids){if(m.src===vcan)","for(const m of I.open>=0?vids.filter(m=>m===MD[I.open]):vids.length>2?[vids[(I.vn=(I.vn||0)+1)%vids.length]]:vids){if(m.src===vcan)")
    rep("P2:md(2),B0:(MD[0]||MD[0]).b,B1:(MD[1]||MD[0]).b,B2:(MD[2]||MD[0]).b,TT:","P2:md(2),P3:md(3),P4:md(4),P5:md(5),TT:")
    i=s.index("P5:md(5),TT:"); j=s.index("cubes(pr,9);",i); s=s[:j]+"cubes(pr,9);gl.activeTexture(gl.TEXTURE14);gl.bindTexture(gl.TEXTURE_2D_ARRAY,tex.bk);gl.uniform1i(pr.u.BK,14);gl.activeTexture(gl.TEXTURE0);"+s[j+12:]
    rep("for(let i=0;i<3;i++){const o=I.open===i,ty=","for(let i=0;i<6;i++){const o=I.open===i,ty="); rep("gl.uniform1fv(pr.u.kd,[0,1,2].map","gl.uniform1fv(pr.u.kd,[0,1,2,3,4,5].map"); rep("gl.uniform2fv(pr.u.asp,[0,1,2].flatMap","gl.uniform2fv(pr.u.asp,[0,1,2,3,4,5].flatMap")
    return s

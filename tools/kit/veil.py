# ===== one place melts into the next, like a memory surfacing: the last picture softens and fades over the new one =====
SH = r'''const VEIL=LIB+`uniform sampler2D A;uniform float t;
void main(){vec2 q=(uv-.5)*(1.-.03*t)+.5;float r=.022*t;vec3 c=texture(A,q).rgb*2.;for(int i=0;i<12;i++){float a=float(i)*2.4,d=r*sqrt((float(i)+.5)/12.);c+=texture(A,q+vec2(cos(a),sin(a)*R.x/R.y)*d).rgb;}c/=14.;c+=vec3(.10,.075,.04)*sin(t*3.1416);O=vec4(c,1.-smoothstep(0.,1.,t));}`;
'''
JS = r'''
 let VT=null;const keepLast=()=>{if(!ready||SW||dead)return;mk('veil',VS,VEIL);frame(0);if(VT)melt(0);VT={t:0,A:grab('v')};};
 function melt(dt){if(!VT)return;if(SW){VT=null;return;}VT.t+=dt/.85;wake=T;if(VT.t>=1){VT=null;return;}const pr=prog.veil;gl.useProgram(pr.p);gl.uniform2f(pr.u.R,cv.width,cv.height);gl.uniform1f(pr.u.t,VT.t);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,VT.A);gl.uniform1i(pr.u.A,0);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);quad(pr);gl.disable(gl.BLEND);}
'''
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    i=s.index("const PORT=LIB"); s=s[:i]+SH+s[i:]
    rep(" const swAt=",JS+" const swAt=")
    rep("if(mode!=='inside'){E=opt.envs[mode];","keepLast();if(mode!=='inside'){E=opt.envs[mode];")
    rep("T+=dt;frame(dt);if(!idle","T+=dt;frame(dt);melt(dt);if(!idle")
    rep('T+=dt;frame(dt);}},open(i)','T+=dt;frame(dt);melt(dt);}},open(i)')
    return s

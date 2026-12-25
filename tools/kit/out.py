# ===== stepping back out of a ball: the camera pulls back through the glass, and the world we stood in shrinks into the ball =====
SH = r'''const OUTS=LIB+`uniform sampler2D A,D;uniform vec2 d0;uniform float R1,k,e,s0,tm;
vec3 tex(sampler2D t,vec2 q,float ar){vec2 u=q/vec2(ar,1.)*.5+.5;u=1.-abs(1.-mod(u,2.));vec3 c=texture(t,u).rgb;return c*c;}
void main(){float ar=R.x/R.y;vec2 q=(uv*2.-1.)*vec2(ar,1.);float far=mix(1.,s0,k);vec2 c0=d0*(1.-k),v=q-c0;float r=R1*far,l=length(v)/r;vec2 n=v/max(length(v),.001);
 vec3 w=vec3(0.);for(int i=0;i<5;i++)w+=tex(D,d0+v/far*(1.+.05*k*(float(i)-2.)),ar);w*=.2*(1.-.35*k);
 float ln=1.-k;vec2 a=v/r*(r*k+(1.-k)*.80)*(1.+ln*.55*l*l)+c0*k;vec3 g=tex(A,a,ar);float ox=max(abs(a.x)-ar,abs(a.y)-1.);if(ox>-.03){vec3 z=vec3(0.);for(int i=0;i<9;i++)z+=tex(A,vec2(sign(a.x)*ar*.97,clamp(a.y,-1.,1.)*.8+(float(i)-4.)*.11),ar);g=mix(g,z/9.*.8,smoothstep(-.03,.02,ox));}
 float f=pow(clamp(l,0.,1.),7.);g=g*(1.-.55*f*ln)+vec3(1.,.80,.48)*(f*.75+exp(-(1.-l)*(1.-l)*900.)*.6)*smoothstep(0.,.25,ln);
 g=mix(g,tex(D,d0+v/far,ar),e);float m=1.-smoothstep(.985,1.,l);vec3 c=mix(w,g,m*(1.-e));if(e>0.)c=mix(c,tex(D,d0+v/far,ar),e);
 float x=(l-1.)*r;c+=vec3(1.,.80,.46)*exp(-max(x,0.)*9.)*step(1.,l)*.40*(1.-e)*smoothstep(0.,.3,ln);
 float p=length(v)-r*(1.+1.5*e);c+=vec3(1.,.86,.60)*exp(-p*p*700.)*.45*e*(1.-e)*3.;
 O=vec4(sqrt(clamp(c/(1.+max(vec3(0.),c-.75)*.6),0.,1.)),1.);}`;
'''
JS = r'''
 // keepIn(): keep showing the inside of the ball while its scene loads. surface(): pull back out of it
 function keepIn(){if(still.matches||SW||st.mode!=='inside')return false;mk('out',VS,OUTS);frame(0);SW={out:1,s:0,A:grab('a'),back(){},ok(){}};wake=T;return true;}
 function surface(){const S=SW;if(!S||!S.out)return Promise.resolve();SW=null;if(st.mode==='inside'||many||!balls[0])return Promise.resolve();const b=balls[0];frame(0);const[u,v,z]=onScreen(b.p),W=cv.width,H=cv.height;S.D=grab('d');S.d0=[(u*2-1)*W/H,1-v*2];S.R1=b.r/z/C.fov[1]*Math.max(1,W/H/PA);S.s0=(Math.hypot(W/H,1)+.12)/S.R1;return new Promise(ok=>{S.ok=ok;SW=S;wake=T;});}
 function outing(dt,W,H){const S=SW,pr=prog.out;wake=T;S.tm=(S.tm||0)+dt;if(S.D)S.s+=Math.min(dt,.05)*(S.quick?2.5:1);const t=clamp(S.s/1.05),k=S.D?Math.pow(1-t,3)*(1+3*t*.55):1,e=S.D?ease(clamp((S.s-.85)/.5)):0;
  gl.useProgram(pr.p);gl.uniform2f(pr.u.R,W,H);[['A',S.A],['D',S.D||S.A]].forEach(([n,x],i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,x);gl.uniform1i(pr.u[n],i);});gl.activeTexture(gl.TEXTURE0);gl.uniform2fv(pr.u.d0,S.d0||[0,0]);for(const[n,x]of Object.entries({R1:S.R1||1,k,e,s0:S.s0||9,tm:S.tm}))if(pr.u[n])gl.uniform1f(pr.u[n],x);quad(pr);if(S.s>=1.37){SW=null;S.ok();}}
'''
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    i=s.index("const PORT=LIB"); s=s[:i]+SH+s[i:]
    rep(" const swAt=",JS+" const swAt=")
    rep("if(SW)return SW.port?","if(SW)return SW.out?outing(dt,W,H):SW.port?")
    rep("if(SW&&SW.port)SW.quick=1;","if(SW&&(SW.port||SW.out))SW.quick=1;")
    rep("send,arrive,","send,arrive,keepIn,surface,")
    return s

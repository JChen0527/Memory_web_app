# ===== shiny cards: a clear film over a photo or video. 1 rainbow, 2 star sand, 3 begonia window, 4 water, 5 gold leaf. A new kind = one more branch =====
SH = r'''uniform float fo[6];float pw(float x,float n){return pow(max(x,.03),n);}vec3 hue(float x){return .5+.5*cos(6.2832*(x+vec3(0.,.33,.67)));}
float petal(vec2 q){float m=9.;for(int i=0;i<4;i++){float a=float(i)*1.5708,c=cos(a),s=sin(a);vec2 p=mat2(c,-s,s,c)*q;m=min(m,abs(length((p-vec2(.235,0.))/vec2(.235,.15))-1.)*.15);}vec2 d=abs(abs(q)-.5);return min(m,abs(d.x+d.y-.11)*.7);}
// q: place on the card, t: how the card leans towards the eye, e: distance in from the edge
vec3 film(float k,vec2 q,vec2 t,float e,vec3 c){float lum=dot(c,vec3(.3,.6,.1));
 if(k<1.5){float x=dot(q,vec2(.80,.60))*.85+t.x*1.9+t.y*1.2,b=.5+.5*sin(x*7.);vec3 r=hue(x*1.05+.08*vn(q*6.));return c*(.90+.20*r)+r*(.05+.19*b*b)*(.50+.6*lum)+vec3(1.)*pw(b,18.)*.12;}
 if(k<2.5){vec3 a=c*.94+hue(t.x*1.5+q.y*.4+.55)*.035;for(int j=0;j<3;j++){float f=float(j),s=j==0?13.:j==1?27.:52.;vec2 g=q*s+f*7.3,id=floor(g),h=vec2(h1(id+f),h1(id+31.+f)),p=fract(g)-.5-(h-.5)*.55;float w=pw(.5+.5*sin(h.x*40.+t.x*(26.+22.*h.y)+t.y*21.+T*(.5+h.y)),j==0?7.:9.)*step(j==0?.60:.42,h1(id+77.)),l=length(p);float st=exp(-l*l*(j==0?120.:46.))+(j==0?.55*exp(-abs(p.x)*42.-abs(p.y)*7.)+.55*exp(-abs(p.y)*42.-abs(p.x)*7.):0.);a+=mix(vec3(1.,.90,.66),hue(h.y+t.x),.38)*st*w*(j==0?1.5:j==1?1.0:.65);}return a;}
 if(k<3.5){vec2 g=q*3.4;vec2 id=floor(g+.5),p=g-id;float d=petal(p),ln=smoothstep(.030,.008,d),x=t.x*2.2+t.y*1.5+dot(q,vec2(.45,.7)),in0=smoothstep(.0,.16,d);vec3 r=hue(x+.13*h1(id));float sh=.5+.5*sin(x*6.3+h1(id)*2.5);float ce=mix(1.,.42,smoothstep(.10,.36,e));return c*(1.-.16*ln*ce)+(r*ln*(.24+.60*sh)+r*in0*.09*sh+vec3(1.,.95,.85)*ln*pw(sh,8.)*.4)*ce;}
 if(k<4.5){float w=0.;vec2 o=vec2(0.);for(int i=0;i<4;i++){float f=float(i);vec2 s=vec2(sin(f*2.4+.6),cos(f*1.9))*(.55+.25*f)+t*(.9+.3*f);float l=length(q-s);w+=sin(l*19.-T*(.8+.2*f)+f*2.);}float a=pw(1.-min(1.,abs(w)*.42),3.),x=t.x*1.4+q.y*.5+w*.05;vec3 r=mix(vec3(.25,.85,.95),hue(x+.5),.45);return c*vec3(.90,.99,1.02)+(r*(a*.42+.04)+vec3(.9,1.,1.)*pw(a,5.)*.22)*mix(1.,.55,smoothstep(.10,.38,e));}
 {float n=vn(q*3.1+4.)*.6+vn(q*8.+9.)*.28+vn(q*21.)*.12;float ed=smoothstep(.17,.0,e),th=n+ed*.34,m=smoothstep(.735,.755,th);vec2 fl=floor(q*15.+vec2(vn(q*23.),vn(q*23.+5.))*2.);float h=h1(fl),g=.5+.5*sin(h*6.+t.x*15.+t.y*11.+q.x*3.);vec3 au=mix(vec3(.46,.25,.05),vec3(1.02,.68,.24),g*g)+vec3(1.,.88,.55)*pw(g,16.)*.55+.06*(vn(q*70.)-.5);float cr=smoothstep(.0,.05,abs(th-.755));c=c*(1.-.30*smoothstep(.67,.74,th)*(1.-m));return mix(c,au*(.75+.25*cr),m*.94)+vec3(1.,.82,.45)*pw(max(0.,1.-abs(dot(q,vec2(.7,.7))+t.x*2.6+t.y*1.6)*2.2),3.)*.16;}}
'''
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    rep("float lk=0.;\n",SH+"float lk=0.;\n")
    rep("mc=mix(mc,vec3(.80,.72,.58),smoothstep(-.050,-.046,sd));}","mc=mix(mc,vec3(.80,.72,.58),smoothstep(-.050,-.046,sd));if(fo[k]>.5){vec2 tl=vec2(dot(CN[k],cm[0]),dot(CN[k],cm[1]))+.16*b.xy/max(abs(b.z),.3);float cl=1.-.92*smoothstep(.02,.55,dirt),inn=1.-smoothstep(-.050,-.046,sd);vec3 fm=film(fo[k],qm.xy,tl,max(0.,-sd-.05),mc);mc=mix(mc,fm,cl*inn);mc=mix(mc,mix(vec3(.62,.47,.22),vec3(1.05,.88,.56),.5+.5*sin(tl.x*9.+tl.y*6.+qm.x*3.+qm.y*4.)),(1.-inn)*cl*.75);}}")
    rep("gl.uniform1fv(pr.u.kd,[0,1,2,3,4,5].map(i=>(MD[i]||MD[0]).kd));","gl.uniform1fv(pr.u.kd,[0,1,2,3,4,5].map(i=>(MD[i]||MD[0]).kd));gl.uniform1fv(pr.u.fo,[0,1,2,3,4,5].map(i=>+(MD[i]||MD[0]).foil||0));")
    rep("{fit:m.fit});}add('text'","{fit:m.fit,foil:m.foil});}add('text'")
    rep("window.MoliangKit={mount};","window.MoliangKit={mount,film:LIB+SHINE};");rep("const IN=LIB+`","const SHINE=`"+SH+"`;const IN=LIB+`");rep("if(!vis||!ready||document.hidden)","if(nap||!vis||!ready||document.hidden)");rep("function loop(t){","let nap=false;function loop(t){")
    rep("st.seekTo=b.age>.02","st.seekTo=opt.glow!==false&&(b.age>.02")
    rep("b.k2[1]>.02?ease(clamp((p-.62)/.14)):0;","b.k2[1]>.02)?ease(clamp((p-.62)/.14)):0;")
    # cards lean a little with the phone, as if they float still while the phone turns around them (works with ball rolling switched off too)
    rep("const mo=e=>{const g=e.accelerationIncludingGravity;if(!g||g.x==null)return;","let lb=null;const mo=e=>{const g=e.accelerationIncludingGravity;if(!g||g.x==null)return;{const an=(screen.orientation&&screen.orientation.angle||0)*Math.PI/180,x=g.x*Math.cos(an)+g.y*Math.sin(an),sg=/iPhone|iPad/.test(navigator.userAgent)?1:-1;lb=lb||[x,g.z];lb[0]+=(x-lb[0])*.004;lb[1]+=(g.z-lb[1])*.004;const a=clamp(sg*(x-lb[0])/9.8*2.2,-1,1),b=clamp(sg*(g.z-lb[1])/9.8*-2.2,-1,1);lean=[(lean?lean[0]:0)*.8+a*.2,(lean?lean[1]:0)*.8+b*.2];if(st.mode==='inside'&&I.open>=0)wake=T;}")
    rep("const I={yaw:0,","let lean=null;const I={yaw:0,")
    rep("ty=o?near(I.cy[i],I.yaw+(I.flip?Math.PI:0))","lx=lean?lean[0]*.30:0,lz=lean?lean[1]*.24:0,ty=o?near(I.cy[i],I.yaw+lx+(I.flip?Math.PI:0))")
    rep("tp=o?(I.flip?-I.pit:I.pit):0","tp=o?(I.flip?-I.pit-lz:I.pit+lz):0")
    rep("const api={","const api={get lean(){return lean;},nap(v){nap=!!v;wake=T;},get opened(){return I.open;},look(y,p){I.yaw=y;I.pit=p;I.vy=I.vp=0;wake=T;},foil(i,k){if(!MD[i]||!(MD[i].kd===1||MD[i].kd===2))return;MD[i].foil=k;wake=T;},")
    return s

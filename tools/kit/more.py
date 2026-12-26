# seaside, desert, highland and their storerooms: three more ways of ageing, moving water, tracks in sand
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
    # kinds: 0 rust 1 moss 2 snow | 3 salt, sand and barnacles 4 blown sand 5 ivy with flowers. 3 and 4 grow like snow, 5 like moss
    rep("float g_ice,g_moss,g_bloom,g_rough,g_met,g_pow;","float g_ice,g_moss,g_bloom,g_rough,g_met,g_pow,g_kin;float famil(float k){return k<2.5?k:k<4.5?2.:1.;}")
    rep("H=0.;g_ice=g_moss=g_bloom=g_met=g_pow=0.;bool ru","H=0.;g_ice=g_moss=g_bloom=g_met=g_pow=0.;vec2 raw=vec2(k1.x,k0.x);g_kin=k0.y>.001?k0.x:k1.x;k0.x=famil(k0.x);k1.x=famil(k1.x);bool ru")
    rep("else layS(d,a,b,e4,k.y,sh,r,film,h,col,x);","""else layS(d,a,b,e4,k.y,sh,r,film,h,col,x);
  float rk=raw[i];if(rk>2.5){float tk=dot(col,vec3(.4,.4,.2));
   if(rk<3.5){float sa=smoothstep(.47,.53,a.r*.7+e4.x*.22+(b.r-.5)*.35),cr=smoothstep(.35,.75,b.b)*sa;vec3 sand=mix(vec3(.34,.235,.135),vec3(.66,.50,.31),e4.y*.6+e4.w*.4);col=mix(sand*mix(.65,1.05,smoothstep(.2,.8,b.r)),vec3(.78,.75,.68)*mix(.72,1.06,smoothstep(.25,.75,b.r)),sa);col*=1.-.5*cr;
    float pt=smoothstep(.50,.60,a.g*.55+a.a*.45)*smoothstep(.42,.80,k.y),bn=smoothstep(.46,.54,b.g)*pt,top_=smoothstep(.70,.76,b.g)*pt;col=mix(col,mix(vec3(.46,.40,.36),vec3(.86,.80,.72),smoothstep(.48,.70,b.g)),bn);col=mix(col,vec3(.075,.055,.045),top_);h=r*(.13+e4.x*.20+sa*.12-cr*.10+(b.r-.5)*.16)+bn*r*(.16+.42*smoothstep(.46,.72,b.g)-.38*top_);x=0.;}
   else if(rk<4.5){float rp=.5+.5*sin(d.y*46.+a.r*17.+a.g*11.);col=mix(vec3(.33,.165,.070),vec3(.70,.43,.21),clamp(e4.y*.45+e4.w*.25+tk*.35,0.,1.))*mix(.80,1.22,rp);h=h*.62+r*rp*.16;x=0.;film*=1.25;}
   else{float vn_=smoothstep(.42,.66,b.b),lf=smoothstep(.40,.50,b.g+(e4.z-.5)*.35),fill=smoothstep(.45,1.,k.y)*.8;float on=max(max(vn_*.9,lf),fill);r*=on;vec3 g=mix(vec3(.030,.085,.018),vec3(.17,.27,.050),e4.w*.6+b.g*.5);col=mix(mix(vec3(.10,.065,.035),vec3(.045,.080,.020),fill),g*mix(.55,1.25,smoothstep(.40,.72,b.g)),max(lf,.25));h=r*(.10+lf*(.28+.34*b.g)+vn_*.16);film*=.6;}}""")
    rep("g_moss=(1.-rm)*smoothstep(.02,.35,h)*r;g_bloom=smoothstep(.72,.96,k.y)*smoothstep(.35,.8,g_moss);","g_moss=(1.-rm)*smoothstep(.02,.35,h)*r;g_bloom=smoothstep(.72,.96,k.y)*smoothstep(.35,.8,g_moss);if(raw[i]>4.5){g_moss*=.30;g_bloom=smoothstep(.40,.85,k.y)*r*(1.-rm);}")
    rep("g_pow=r*(1.-rm)*(1.-x);}","g_pow=r*(1.-rm)*(1.-x);if(raw[i]>2.5){g_pow=0.;g_ice=0.;}}")
    # the older layer keeps its own tint when the newer one stains it
    rep("furc=mix(mix(vec3(.92,.90,.84),vec3(.92,.66,.70),step(.6,w.a))*w.b,vec3(.9,.55,.05),w.g);","furc=g_kin>4.5?mix(mix(vec3(.52,.30,.86),vec3(.94,.46,.68),step(.55,w.a))*w.b,vec3(.95,.70,.16),w.g):mix(mix(vec3(.92,.90,.84),vec3(.92,.66,.70),step(.6,w.a))*w.b,vec3(.9,.55,.05),w.g);")
    # name plate: what settles on it
    rep("float kn=K[i].y>=K2[i].y?K[i].x:K2[i].x;","float kr=K[i].y>=K2[i].y?K[i].x:K2[i].x,kn=famil(kr);")
    rep("kn<1.5?vec3(.055,.085,.020)*(.6+wr):vec3(.62,.68,.74)*(.75+.4*wr)","kn<1.5?vec3(.055,.085,.020)*(.6+wr):kr>3.5?vec3(.52,.31,.15)*(.7+.5*wr):kr>2.5?vec3(.58,.52,.42)*(.7+.5*wr):vec3(.62,.68,.74)*(.75+.4*wr)")
    # ground: tracks in sand
    rep("uniform vec2 zc;uniform float seek;float g_m;","uniform vec2 zc;uniform float seek,sandy,star;uniform vec4 aq;float g_m;")
    rep(" if(snow>.5&&ze<20.&&gp.z<.9){"," if(max(snow,sandy)>.5&&ze<20.&&gp.z<.9){")
    rep("A+=lin(vec3(.55,.66,.82))*.05*pit;}}","A+=lin(vec3(.55,.66,.82))*.05*pit*snow;}}")
    # water that moves: ripples bend what is seen in it, the sun or the moon glitters on it, waves wash up the sand
    rep(" vec3 A=lin(texture(AMB,g).rgb)*2.*ac*",""" float wat=0.,wash=0.;vec2 wn=vec2(0.);vec2 wp=vec2(0.);
 if(aq.w>0.&&rd.z<-.004){float tw=(aq.x-co.z)/rd.z;wp=co.xy+rd.xy*tw;float dz=abs(gp.z-aq.x);wat=(ze>59.?1.:smoothstep(.06+.004*ze,.03+.002*ze,dz))*step(aq.y,wp.y);
  if(wat>.01){float fa=1./(1.+tw*.045);vec2 a=wp*vec2(.9,1.7)+vec2(T*.10,-T*.42),b=wp*vec2(2.7,4.6)+vec2(-T*.35,-T*.6);const float e=.12;float a0=vn(a),b0_=vn(b);wn=vec2(vn(a+vec2(e,0.))-a0,vn(a+vec2(0.,e))-a0)/e*.10+vec2(vn(b+vec2(e,0.))-b0_,vn(b+vec2(0.,e))-b0_)/e*.075;wn*=aq.w*mix(.55,1.,fa);vec2 g2=clamp(q+vec2(wn.x*.05,wn.y*.016)*fa,.001,.999);float z2=zat(g2);vec3 r2=cf+cr*(g2.x*2.-1.)*fov.x-cu*(g2.y*2.-1.)*fov.y;if(z2>59.||abs((co+r2*z2).z-aq.x)<.06+.004*z2)g=g2;}
  else if(aq.z>0.&&gp.y>3.&&gp.z<aq.x+.30){float lv=gp.z-aq.x,wv=aq.z*(.075+.065*sin(T*.55+gp.x*.35+1.3*sin(gp.x*.22)))+.03*vn(gp.xy*3.+T*.2);wash=smoothstep(.0,.03,wv-lv);wn.x=smoothstep(.030,.0,abs(lv-wv))*(.45+.55*vn(gp.xy*9.+T*.3));}}
 vec3 A=lin(texture(AMB,g).rgb)*2.*ac*""")
    rep(" float low=smoothstep(1.3,.0,gp.z),veg",""" if(wat>.01){float cr_=clamp(1.+(wn.y+wn.x*.5)*2.4,.55,1.6);A*=mix(1.,cr_,wat);B*=mix(1.,cr_,wat);vec3 hv=normalize(L-rd);vec2 nn=hv.xy/max(hv.z,.05);vec2 b=wp*vec2(6.,9.)+vec2(T*.5,-T*1.1);vec2 fi=vec2(vn(b)-.5,vn(b+19.)-.5);vec2 dn=nn-(wn*1.5+fi*mix(.34,.5,smoothstep(8.,40.,ze)));float glt=exp(-dot(dn,dn)*70.)*(.35+.65*smoothstep(.35,.8,vn(b*1.7+T)));float up=smoothstep(.02,.2,L.z);A+=sc*vec3(1.,.90,.72)*glt*up*wat*mix(3.2,9.,smoothstep(.45,.12,max(sc.r,sc.b)))*mix(.5,1.,snow<.5?1.:0.);}
 if(wash>0.||wn.x>0.&&wat<=.01){A*=mix(vec3(1.),vec3(.62,.80,.82),wash*.75);B*=mix(1.,.62,wash*.75);A+=(A+.03)*wn.x*.9;B+=B*wn.x*.5;}
 float low=smoothstep(1.3,.0,gp.z),veg""")
    # sea and sky seen from inside the cave go dark at night too
    rep("step(max(bx.y,-bx.x)+.55,abs(gp.x))))),B=","max(step(max(bx.y,-bx.x)+.55,abs(gp.x)),aq.w>0.?max(wat,step(59.,ze))*.86:0.)))),B=")
    rep("float bm=beam(gp);vec3 c;","B*=1.-dusk*(aq.w>0.?max(wat,step(59.,ze))*.68:0.);float bm=beam(gp);vec3 c;")
    # balls stop on the beach, in front of the rocks in the surf
    rep(":[-1.75,1.75,-2.6,5.2],rr=",":[-1.75,1.75,-2.6,{reef:4.1,dune:4.6}[st.mode]||5.2],rr=")
    rep(":[-2.5,4.6];",":[-2.5,st.mode==='reef'?4.1:4.6];")
    rep("&&ct<.34*b.r/.55)","&&ct<(SANDY[st.mode]?.13:.34)*b.r/.55)")
    # stars over the open scenes, only when it is dark
    rep(" if(wash>0.||wn.x>0.&&wat<=.01){"," if(star>0.&&ze>59.&&rd.z>.01){float dk=smoothstep(.40,.14,max(sc.r,sc.g))*star;if(dk>.01){vec2 sp=vec2(atan(rd.x,rd.y)*46.,rd.z*52.),id=floor(sp),fr_=fract(sp)-.5;float h_=h1(id),sz=mix(.05,.16,pow(h1(id+7.),6.));vec2 of=(vec2(h1(id+3.),h1(id+5.))-.5)*.7;float st_=step(.72,h_)*smoothstep(sz,sz*.2,length(fr_-of))*(.55+.45*sin(T*(1.+h_*2.)+h_*50.));A+=vec3(.80,.88,1.)*st_*dk*(.25+1.1*h1(id+11.))*smoothstep(.01,.14,rd.z);}}\n if(wash>0.||wn.x>0.&&wat<=.01){")
    rep("pick:sel,pa:PA,ly:LY,soft:K.soft,wet:K.wet,","pick:sel,pa:PA,ly:LY,sandy:K.sandy||0,star:K.star||0,soft:K.soft,wet:K.wet,")
    rep("bind(pr,{AMB:tex[e+'_amb'],SUN:SB.plate.t,Z:tex[e+'_z'],MAP:SB.map.t,","gl.uniform4f(pr.u.aq,...(K.aq||[0,0,0,0]));bind(pr,{AMB:tex[e+'_amb'],SUN:SB.plate.t,Z:tex[e+'_z'],MAP:SB.map.t,")
    # scenes
    rep("gray:{soft:0,snow:0,wet:.3,ex:1.}};","gray:{soft:0,snow:0,wet:.3,ex:1.},reef:{star:1,soft:.8,snow:0,wet:0,ex:1.,sandy:1,aq:[-.30,3.,1.,1.]},dune:{star:1,soft:.6,snow:0,wet:0,ex:1.,sandy:1,aq:[-.42,3.5,0,.6]},alp:{star:1,soft:1,snow:0,wet:0,ex:1.},grotto:{star:1,soft:0,snow:0,wet:0,ex:1.05,aq:[-.17,-9,.0,.9]},alcove:{soft:0,snow:0,wet:0,ex:1.},glass:{star:1,soft:0,snow:0,wet:.25,ex:1.}};\nconst SANDY={reef:1,dune:1},MEADOW={forest:1,alp:1};")
    rep("gray:{sw:26,lo:22,hi:48,r:.025,fog:0,lamp:[0,0,3.8,9]}};","gray:{sw:26,lo:22,hi:48,r:.025,fog:0,lamp:[0,0,3.8,9]},reef:{sw:50,lo:15,hi:57,r:.035,fog:.8,out:1},dune:{sw:62,lo:11,hi:58,r:.022,fog:.8,out:1},alp:{sw:48,lo:15,hi:56,r:.04,fog:.8,out:1,fly:1},grotto:{sw:40,lo:46,hi:76,r:.035,fog:.8,lamp:[-2.3,1.6,1.0,9]},alcove:{sw:24,lo:22,hi:44,r:.02,fog:0,lamp:[0,1.5,3.0,17]},glass:{sw:46,lo:24,hi:62,r:.018,fog:0,lamp:[0,1.0,4.1,15]}};")
    rep("gray:.42}[st.mode]||.5","gray:.42,reef:.70,dune:.78,alp:.78,grotto:.85,alcove:.45,glass:.42}[st.mode]||.5")
    rep("gray:1.18}[st.mode]||1.15","gray:1.18,reef:1.03,dune:1.02,alp:1.05,grotto:1.05,alcove:1.16,glass:1.2}[st.mode]||1.15")
    # what flies off
    rep("dust:['#c9b48a','#a88f64']}[kind]","dust:['#c9b48a','#a88f64'],salt:['#efe9dc','#d9c7a4','#b89a6c'],sand:['#e0a868','#c4854a','#8f5a2c'],leaf:['#4f7f22','#7ba534','#2f5716','#b583d6']}[kind]")
    rep("const skinK=b=>b.k===2?'snow':b.k===1?'moss':'rust';","const skinK=b=>['rust','moss','snow','salt','sand','leaf'][b.k]||'rust';")
    rep("}else if(k==='forest'){const q=proj","}else if(SANDY[k]){mark(b.p[0],b.p[1],b.r*Math.min(.85,.45+j*.05),Math.min(.8,.35+j*.06),0);debris([b.p[0],b.p[1],g+.1],Math.min(22,j*5|0),[0,0,j*.4],k==='reef'?'salt':'sand');}else if(MEADOW[k]){const q=proj")
    rep("b.r*.0" if False else "-(st.mode==='snow'?.10:st.mode==='forest'?.05:0)","-(st.mode==='snow'?.10:SANDY[st.mode]?.045:MEADOW[st.mode]?.05:0)")
    rep("low=st.mode==='forest'||st.mode==='hollow'","low=MEADOW[st.mode]||SANDY[st.mode]||st.mode==='hollow'||st.mode==='grotto'")
    rep("&&(st.mode==='snow'||st.mode==='forest')){mark(b.p[0],b.p[1],b.r*(st.mode==='snow'?.60:.72),.8,Math.sign(b.v[0]));","&&(st.mode==='snow'||MEADOW[st.mode]||SANDY[st.mode])){mark(b.p[0],b.p[1],b.r*(st.mode==='snow'?.60:SANDY[st.mode]?.46:.72),SANDY[st.mode]?.5:.8,Math.sign(b.v[0]));")
    rep("st.mode==='snow'?'snow':'moss');}}","st.mode==='snow'?'snow':st.mode==='reef'?'salt':st.mode==='dune'?'sand':'moss');}}")
    rep("if(st.mode==='forest'||st.mode==='snow'){const f=1-dt*(st.mode==='snow'?.006:.10)","if(MEADOW[st.mode]||SANDY[st.mode]||st.mode==='snow'){const f=1-dt*(st.mode==='snow'?.006:SANDY[st.mode]?.02:.10)")
    rep("city:['#7d9a3a','#c9a24a','#5f7d2c']}[st.mode]","city:['#7d9a3a','#c9a24a','#5f7d2c'],reef:['#efe9dc','#d9c7a4'],dune:['#e0a868','#c4854a'],alp:['#8a5cc4','#d884b0','#e8e2d6','#7ba534']}[st.mode]")
    return s

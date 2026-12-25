import sys; sys.path.insert(0,'/home/user/render'); from kit import *; from bits import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(5); load(globals()); s.cycles.max_bounces=8; X=2.45;B=3.1; gz=lambda x,y:0.
# an empty keeping room: bare grey plaster, poured concrete, one high window
def cement(name,a_,b_,ro,sc=1.):
    k=N(name); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; a=k.noise(.9*sc,10,.68,.4); b=k.noise(7*sc,9,.75); c=k.noise(60,5,.8); vo=k.voro(1.1*sc,'DISTANCE_TO_EDGE'); m=k.math('ADD',k.math('MULTIPLY',a,.65),k.math('MULTIPLY',b,.35)); cr=k.ramp(k.math('ADD',vo,k.math('MULTIPLY',b,.06)),[(.026,.55),(.034,0)])
    return k.surf(k.bsdf(Base_Color=k.mix(cr,k.mix(k.ramp(m,[(.36,0),(.66,1)]),a_,b_),(.05,.05,.048)) if name=='flo' else k.mix(k.ramp(m,[(.36,0),(.66,1)]),a_,b_),Roughness=ro,Normal=k.bump(k.math('ADD',m,k.math('MULTIPLY',c,.22)),.45,.03)))
WL=cement('wal',(.34,.335,.32),(.50,.49,.465),.92); FO=cement('flo',(.21,.208,.20),(.36,.352,.335),.55,.8)
box(-X-.4,X+.4,-8.8,B+.4,-.3,0,FO); box(-X-.3,-X,-8.8,B+.3,0,7,WL); box(-X-.3,X+.3,B,B+.3,0,7,WL); box(-X-.3,X+.3,-9.1,-8.8,0,7,WL); box(-X-.4,X+.4,-9.1,B+.4,6.4,6.7,WL)
Y0,Y1,Z0,Z1=-1.3,.7,3.1,4.7; box(X,X+.3,-8.8,Y0,0,7,WL); box(X,X+.3,Y1,B+.3,0,7,WL); box(X,X+.3,Y0,Y1,0,Z0,WL); box(X,X+.3,Y0,Y1,Z1,7,WL)
box(-X,X,B-.05,B,0,.12,cement('ski',(.16,.16,.155),(.22,.22,.21),.8)); box(-X,-X+.05,-8.8,B,0,.12,D.materials['ski'])
L=sun((-.62,.12,-.62),24.,.012,(1.,.88,.70)); world((.50,.60,.76),(.86,.88,.90),1.); fill((0,-6.5,5.8),(0,1.5,1.),(4.5,2.),250,(1.,.97,.93)); fill((2.2,-.3,3.8),(-1,.4,0),(1.8,1.5),70,(.90,.95,1.))
bake_env('gray',w,h,spp,L,3.,gz,[],cam=((0,-7.2,4.4),(0,.1,1.0)),modes=sys.argv[4],ex=.35,extra=dict(box=[-X,X,-2.3,B]))

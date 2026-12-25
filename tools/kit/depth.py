# ===== the depth picture holds numbers, not colours: some browsers (Samsung Internet) recolour pictures while reading them, so it is unpacked here =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    rep("const load=async u=>",r"""const readZ=async u=>{const r=await fetch(u);if(!r.ok)throw Error('image '+r.status);const f=await r.blob();try{
 const d=new Uint8Array(await f.arrayBuffer()),v=new DataView(d.buffer);if(v.getUint32(0)!==0x89504E47)throw 0;let i=8,w=0,h=0;const z=[];while(i<d.length){const n=v.getUint32(i),t=String.fromCharCode(...d.subarray(i+4,i+8));if(t==='IHDR'){w=v.getUint32(i+8);h=v.getUint32(i+12);if(d[i+16]!==8||d[i+17]!==2||d[i+20])throw 0;}else if(t==='IDAT')z.push(d.subarray(i+8,i+8+n));i+=12+n;}
 const b=new Uint8Array(await new Response(new Blob(z).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()),L=w*3,o=new Uint8Array(w*h*4);if(b.length!==(L+1)*h)throw 0;let up=new Uint8Array(L);
 for(let y=0,p=0;y<h;y++){const k=b[p++],row=b.subarray(p,p+L);p+=L;for(let x=0;x<L;x++){const a=x>2?row[x-3]:0,c=x>2?up[x-3]:0,e=up[x];let g=0;if(k===1)g=a;else if(k===2)g=e;else if(k===3)g=a+e>>1;else if(k===4){const q=a+e-c,m=Math.abs(q-a),n=Math.abs(q-e),l=Math.abs(q-c);g=m<=n&&m<=l?a:n<=l?e:c;}row[x]+=g;}for(let x=0,j=y*w*4,q=0;x<w;x++){o[j++]=row[q++];o[j++]=row[q++];o[j++]=row[q++];o[j++]=255;}up=row;}
 return{width:w,height:h,data:o};}catch{return createImageBitmap(f,{premultiplyAlpha:'none',colorSpaceConversion:'none'});}};
const load=async u=>""")
    rep("const b=await load(im[k]);if(dead)return;","const z=/_z$/.test(k),b=await(z?readZ:load)(im[k]);if(dead)return;")
    rep("tex[k]=mkTex(b,{mip:","tex[k]=mkTex(b.data?null:b,{w:b.width,h:b.height,data:b.data,mip:")
    rep("precision highp float;precision highp int;","precision highp float;precision highp int;precision highp sampler2D;",0)
    rep("precision highp float;uniform sampler2D MAP,Z;","precision highp float;precision highp sampler2D;uniform sampler2D MAP,Z;")
    return s

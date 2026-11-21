// SPDX-License-Identifier: MIT
// A small CPU painter for browsers without a WebGL context.
import {Vector3,Matrix4,Color} from 'three';
const point=new Vector3(), a=new Vector3(),b=new Vector3(),c=new Vector3(),n=new Vector3();
const key=new Vector3(-.42,.72,.55).normalize();
const srgb=v=>Math.round(255*Math.pow(Math.min(1,Math.max(0,v)),1/2.2));
export function software(canvas){
 const ctx=canvas.getContext('2d',{alpha:false});
 if(!ctx)throw Error('no supported canvas');
 let width=0,height=0, pixel=1;
 return {
  outputColorSpace:null,toneMapping:null,shadowMap:{},isSoftware:true,
  setPixelRatio(r){pixel=Math.min(1,r);},
  setSize(w,h){
   w=Math.max(2,Math.round(w*pixel));h=Math.max(2,Math.round(h*pixel));
   if(w!==width||h!==height){canvas.width=width=w;canvas.height=height=h;}
  },
  render(scene,camera){
   if(!width||!height)return;
   scene.updateMatrixWorld(true); camera.updateMatrixWorld(true);
   const grad=ctx.createLinearGradient(0,0,0,height);
   const color=scene.background??new Color(0xa7a3af);
   grad.addColorStop(0,'#'+color.clone().multiplyScalar(.62).getHexString());
   grad.addColorStop(1,'#'+color.clone().multiplyScalar(1.26).getHexString());
   ctx.fillStyle=grad;ctx.fillRect(0,0,width,height);
   const vp=new Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse), faces=[];
   scene.traverse(o=>{
    if(!o.isMesh||!o.visible||o.userData.softwareSkip)return;
    const g=o.geometry,p=g.attributes.position,ind=g.index, m=o.material;
    if(!p||!m)return;
    const local=new Matrix4().multiplyMatrices(vp,o.matrixWorld);
    const xs=new Float32Array(p.count),ys=new Float32Array(p.count),zs=new Float32Array(p.count);
    for(let i=0;i<p.count;i++){
     point.fromBufferAttribute(p,i).applyMatrix4(local);
     xs[i]=(point.x*.5+.5)*width; ys[i]=(.5-point.y*.5)*height; zs[i]=point.z;
    }
    const groups=g.groups.length?g.groups:[{start:0,count:ind?ind.count:p.count,materialIndex:0}];
    for(const group of groups){
     const mat=Array.isArray(m)?m[group.materialIndex]:m;
     const base=mat?.color??new Color(0xffffff);
     const shades=Array.from({length:20},(_,i)=>{const z=.49+i*.032;return `rgb(${srgb(base.r*z)},${srgb(base.g*z)},${srgb(base.b*z)})`;});
     for(let i=group.start;i+2<group.start+group.count;i+=3){
      const u=ind?ind.getX(i):i,v=ind?ind.getX(i+1):i+1,w=ind?ind.getX(i+2):i+2;
      if(Math.min(zs[u],zs[v],zs[w])>1||Math.max(zs[u],zs[v],zs[w])< -1)continue;
      const signed=(xs[v]-xs[u])*(ys[w]-ys[u])-(ys[v]-ys[u])*(xs[w]-xs[u]);
      if(signed>=0&&mat?.side!==2)continue;
      a.fromBufferAttribute(p,u).applyMatrix4(o.matrixWorld);b.fromBufferAttribute(p,v).applyMatrix4(o.matrixWorld);c.fromBufferAttribute(p,w).applyMatrix4(o.matrixWorld);
      n.crossVectors(b.sub(a),c.sub(a)).normalize();
      const light=Math.max(0,n.dot(key)), shade=shades[Math.min(19,Math.round(5+14*light))];
      faces.push([zs[u]+zs[v]+zs[w],xs[u],ys[u],xs[v],ys[v],xs[w],ys[w],shade]);
     }
    }
   });
   faces.sort((l,r)=>r[0]-l[0]);
   ctx.lineJoin='round';ctx.lineWidth=.46;
   for(const [_,x,y,u,v,w,z,shade] of faces){ctx.fillStyle=ctx.strokeStyle=shade;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.lineTo(w,z);ctx.closePath();ctx.fill();ctx.stroke();}
  }
 };
}

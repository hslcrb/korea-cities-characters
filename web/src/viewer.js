// SPDX-License-Identifier: MIT
import * as T from 'three';
import { createMotionClock } from './motion-clock.js';
import { resolveRoute } from './route-state.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const cities={
  suwon:{name:'수원 · 수원이',camera:[1.15,2.4,8.2],targetY:1.43,light:0xc4c5a1,dark:0x353c31,base:0xa4b691,ref:'https://www.suwon.go.kr/sw-www/www05/www05-03/www05-03-06/www05-03-06-02.jsp'},
  goyang:{name:'고양 · 고양고양이',camera:[1.2,2.2,7.45],light:0xc2bacd,dark:0x3b3648,base:0xb6a8c8,ref:'https://www.goyang.go.kr/www/www05/www05_3/www05_3_3/www05_3_3_tab2.jsp'},
};
// The catalogue is filtered by each GLB: Goyangi keeps its existing five clips.
const motions=[
  {clip:'Idle',label:'기본'},
  {clip:'Happy',label:'기쁨'},
  {clip:'Wave',label:'인사'},
  {clip:'Walk',label:'걷기'},
  {clip:'Run',label:'달리기'},
  {clip:'Jump',label:'점프'},
  {clip:'Crouch',label:'웅크리기'},
  {clip:'Bow',label:'고개 숙이기'},
  {clip:'Shy',label:'수줍'},
  {clip:'Surprised',label:'놀람'},
];
const by=id=>document.getElementById(id);
const canvas=by('viewport'), resetButton=by('reset'), state=by('state'), motionsBar=by('motions');
const modesBar=by('suwon-modes'), originalMode=by('suwon-original'), expressionMode=by('suwon-expression');
const dark=matchMedia('(prefers-color-scheme: dark)');
let renderer,scene,camera,controls,plate,floor,subject,observer,current,epoch=0,queued=false;
let mixer=null,activeAction=null,motionButtons=[];
const defaultCamera=[4.1,2.65,6.3];
function render(){if(!renderer||canvas.hidden||by('studio').hidden||queued)return;queued=true;requestAnimationFrame(()=>{queued=false;if(renderer&&!canvas.hidden&&!by('studio').hidden)renderer.render(scene,camera);});}
const motionClock=createMotionClock(cb=>requestAnimationFrame(cb),id=>cancelAnimationFrame(id),delta=>{
 if(!renderer||canvas.hidden||by('studio').hidden||!mixer)return false;
 mixer.update(delta);
 renderer.render(scene,camera);
 return true;
});
function wake(){if(mixer)motionClock.wake();}
function size(){if(!renderer)return;const {width,height}=canvas.getBoundingClientRect();if(width<1||height<1)return;renderer.setSize(width,height,false);camera.aspect=width/height;camera.updateProjectionMatrix();render();}
function reset(){if(!controls)return;camera.position.set(...(cities[current]?.camera??defaultCamera));controls.target.set(0,cities[current]?.targetY??1.25,0);controls.update();render();}
function bulb(color,intensity,pos){const lamp=new T.DirectionalLight(color,intensity);lamp.position.set(...pos);scene.add(lamp);return lamp;}
function init(){
 if(renderer)return;
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'low-power'});
 canvas.dataset.renderer='webgl';renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.65));renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 scene=new T.Scene();camera=new T.PerspectiveCamera(36,1,.1,40);
 controls=new OrbitControls(camera,canvas);controls.enablePan=false;controls.enableDamping=false;controls.minDistance=2.9;controls.maxDistance=11;controls.maxPolarAngle=Math.PI*.505;
 controls.addEventListener('change',render);scene.add(new T.HemisphereLight(0xf1f7ff,0xcec4ad,2));
 const key=bulb(0xffeadb,3,[-3,6,5]);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.camera.left=-3;key.shadow.camera.right=3;key.shadow.camera.top=3;key.shadow.camera.bottom=-3;key.shadow.bias=-.0003;
 bulb(0xc5d4ff,1,[4,3,1]);bulb(0xfce8ff,1.25,[2,4,-3]);
 floor=new T.Mesh(new T.PlaneGeometry(60,60),new T.MeshStandardMaterial({roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.18;floor.receiveShadow=true;scene.add(floor);
 plate=new T.Mesh(new T.CylinderGeometry(1.57,1.63,.17,120),new T.MeshStandardMaterial({color:0xbababa,roughness:.72}));plate.position.y=-.081;plate.receiveShadow=true;scene.add(plate);
 observer=new ResizeObserver(size);observer.observe(canvas);reset();
}
function palette(){
 if(!scene||!current)return;
 const c=cities[current],tone=dark.matches?c.dark:c.light;
 scene.background=new T.Color(tone);scene.fog=new T.Fog(tone,6,21);floor.material.color.set(tone);
 plate.material.color.set(c.base).multiplyScalar(dark.matches?.62:1);render();
}
function dispose(o){o.traverse(x=>{x.geometry?.dispose();if(x.material){for(const m of [x.material].flat()){for(const v of Object.values(m))if(v?.isTexture)v.dispose();m.dispose();}}});}
function clear(){
 if(mixer){mixer.stopAllAction();mixer=null;}
 activeAction=null;motionClock.stop();setMotionButtons([]);
 if(subject){scene.remove(subject);dispose(subject);subject=null;}
}
function present(o,animations){
 clear();const group=new T.Group(),box=new T.Box3().setFromObject(o),d=box.getSize(new T.Vector3()),p=box.getCenter(new T.Vector3());
 const span=Math.max(d.y,d.x*.82,d.z*.82);
 if(!Number.isFinite(span)||span<=0)throw Error('size');
 const s=2.66/span;
 o.position.addScaledVector(new T.Vector3(p.x,box.min.y,p.z),-1);group.scale.setScalar(s);group.add(o);
 o.traverse(x=>{if(x.isMesh){x.castShadow=true;x.receiveShadow=true;}});
 subject=group;scene.add(group);reset();
 const clips=Array.isArray(animations)?animations:[];
 if(clips.length){
  mixer=new T.AnimationMixer(o);
  const idle=clips.find(c=>c.name==='Idle');
  activeAction=idle?mixer.clipAction(idle):null;
  if(activeAction)activeAction.play();
  setMotionButtons(clips);
  wake();
 }else{
  setMotionButtons([]);
 }
 render();
}
function setMotionButtons(clips){
 for(const b of motionButtons)b.remove();
 motionButtons=[];
 if(!mixer||!clips.length){motionsBar.hidden=true;return;}
 for(const m of motions){
  const clip=clips.find(c=>c.name===m.clip);
  if(!clip)continue;
  const b=document.createElement('button');
  b.type='button';b.textContent=m.label;b.dataset.clip=clip.name;
  motionsBar.append(b);motionButtons.push(b);
  b.addEventListener('click',()=>playMotion(clip));
 }
 motionsBar.hidden=motionButtons.length===0;
 if(activeAction)markActive(activeAction.getClip().name);
}
function markActive(name){
 for(const b of motionButtons)b.setAttribute('aria-pressed',b.dataset.clip===name?'true':'false');
}
function playMotion(clip){
 if(!mixer)return;
 const next=mixer.clipAction(clip);
 if(!next||activeAction===next)return;
 next.reset().fadeIn(.28).play();
 if(activeAction)activeAction.fadeOut(.28);
 activeAction=next;markActive(clip.name);
 wake();
}
const cap=12*1024*1024;
export function validateGlb(bytes){
 const v=new DataView(bytes);
 if(v.byteLength<24||v.byteLength>cap||v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2||v.getUint32(8,true)!==v.byteLength)throw Error('GLB');
 const n=v.getUint32(12,true);
 if(n<2||n>v.byteLength-20||v.getUint32(16,true)!==0x4e4f534a)throw Error('chunk');
 const j=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,n)));
 if([...j.buffers??[],...j.images??[]].some(x=>typeof x.uri==='string'))throw Error('external resources');
 return j;
}
// The immutable route catalogue supplies the asset, never the raw hash.
async function builtin({city:id,asset},request){
 const res=await fetch(`./models/${asset}.glb`,{cache:'no-cache'});
 if(!res.ok)throw Error('model request failed');
 const blob=await res.blob();
 if(request!==epoch||current!==id)return;
 if(blob.size>cap)throw Error('size');
 const buf=await blob.arrayBuffer();
 validateGlb(buf);
 const gltf=await new GLTFLoader().parseAsync(buf,'');
 if(request!==epoch||current!==id){dispose(gltf.scene);return;}
 present(gltf.scene,gltf.animations);
 canvas.dataset.model='loaded';state.value='';
}
async function route(){
 const target=resolveRoute(location.hash),id=target?.city,city=id?cities[id]:null,request=++epoch;
 modesBar.hidden=true;
 by('cities').hidden=Boolean(city);by('studio').hidden=!city;
 if(!city){current=null; clear();document.title='도시 캐릭터';return;}
 current=id;delete canvas.dataset.model;by('city-title').textContent=city.name;by('source').href=city.ref;document.title=city.name;
 try{init();if(renderer.getContext().isContextLost())throw Error('WebGL context lost');}
 catch{hide3D();return;}
 canvas.hidden=false;resetButton.hidden=false;
 if(id==='suwon'){
  modesBar.hidden=false;
  (target.expressions?expressionMode:originalMode).setAttribute('aria-current','page');
  (target.expressions?originalMode:expressionMode).removeAttribute('aria-current');
 }
 clear();palette();size();
 state.value='불러오는 중';
 try{await builtin(target,request);}catch{
  if(request===epoch&&current===id)state.value='캐릭터를 불러오지 못했어요. 새로고침 후 다시 시도해 주세요.';
 }
}
// WebGL이 없거나 끊겼으면 캔버스 대신 도시 탐색만 남긴다.
function hide3D(){
 canvas.hidden=true;resetButton.hidden=true;modesBar.hidden=true;delete canvas.dataset.model;
 clear();state.value='이 브라우저에서 3D를 표시할 수 없어요.';
}
resetButton.addEventListener('click',reset);
canvas.addEventListener('webglcontextlost',event=>{
 event.preventDefault();++epoch;
 if(current)hide3D();
});
canvas.addEventListener('webglcontextrestored',()=>queueMicrotask(()=>{if(current)void route();}));
canvas.addEventListener('keydown',e=>{
 if(!controls||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','=','-','Home'].includes(e.key))return;
 e.preventDefault();if(e.key==='Home'){reset();return;}
 const offset=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
 if(e.key==='ArrowLeft')offset.theta-=.15;if(e.key==='ArrowRight')offset.theta+=.15;if(e.key==='ArrowUp')offset.phi-=.12;if(e.key==='ArrowDown')offset.phi+=.12;
 if(['+','='].includes(e.key))offset.radius*=.86;if(e.key==='-')offset.radius*=1.16;
 offset.phi=T.MathUtils.clamp(offset.phi,.05,controls.maxPolarAngle);offset.radius=T.MathUtils.clamp(offset.radius,controls.minDistance,controls.maxDistance);
 camera.position.copy(new T.Vector3().setFromSpherical(offset).add(controls.target));controls.update();render();
});
dark.addEventListener('change',palette);addEventListener('hashchange',route);
if(location.hash)route();

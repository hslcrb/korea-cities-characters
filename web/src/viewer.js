// SPDX-License-Identifier: MIT
import * as T from 'three';
import {software} from './software.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const cities={
  suwon:{name:'수원 · 수원이',light:0xc4c5a1,dark:0x353c31,base:0xa4b691,ref:'https://www.suwon.go.kr/sw-www/www05/www05-03/www05-03-06/www05-03-06-02.jsp'},
  goyang:{name:'고양 · 고양고양이',light:0xc2bacd,dark:0x3b3648,base:0xb6a8c8,ref:'https://www.goyang.go.kr/www/www05/www05_3/www05_3_3/www05_3_3_tab2.jsp'},
};
// 감정 모션 클립 이름과 화면 문구. GLB 안에 같은 이름의 애니메이션이 있을 때만 버튼이 나타난다.
const motions=[
  {clip:'Idle',label:'기본'},
  {clip:'Happy',label:'기쁨'},
  {clip:'Wave',label:'인사'},
  {clip:'Shy',label:'수줍'},
  {clip:'Surprised',label:'놀람'},
];
const by=id=>document.getElementById(id);
const canvas=by('viewport'), file=by('file'), state=by('state'), motionsBar=by('motions');
const dark=matchMedia('(prefers-color-scheme: dark)');
let renderer,scene,camera,controls,plate,floor,subject,observer,current,epoch=0,queued=false;
let mixer=null,activeAction=null,motionButtons=[],looping=false;
const files=new Map();
const defaultCamera=[4.1,2.65,6.3];
function render(){if(!renderer||canvas.hidden||by('studio').hidden||queued)return;queued=true;requestAnimationFrame(()=>{queued=false;if(renderer&&!by('studio').hidden)renderer.render(scene,camera);});}
function tick(){
 if(!renderer||canvas.hidden||by('studio').hidden||!mixer){looping=false;return;}
 requestAnimationFrame(tick);
 mixer.update(1/60);
 renderer.render(scene,camera);
}
function wake(){if(!looping&&mixer){looping=true;requestAnimationFrame(tick);}}
function size(){if(!renderer)return;const {width,height}=canvas.getBoundingClientRect();if(width<1||height<1)return;renderer.setSize(width,height,false);camera.aspect=width/height;camera.updateProjectionMatrix();render();}
function reset(){if(!controls)return;camera.position.set(...defaultCamera);controls.target.set(0,1.25,0);controls.update();render();}
function bulb(color,intensity,pos){const lamp=new T.DirectionalLight(color,intensity);lamp.position.set(...pos);scene.add(lamp);return lamp;}
function init(){
 if(renderer)return;
 try{renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,powerPreference:'low-power'});}catch{renderer=software(canvas);}
 canvas.dataset.renderer=renderer.isSoftware?'cpu':'webgl';renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.65));renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 scene=new T.Scene();camera=new T.PerspectiveCamera(36,1,.1,40);
 controls=new OrbitControls(camera,canvas);controls.enablePan=false;controls.enableDamping=false;controls.minDistance=2.9;controls.maxDistance=11;controls.maxPolarAngle=Math.PI*.505;
 controls.addEventListener('change',render);scene.add(new T.HemisphereLight(0xf1f7ff,0xcec4ad,2));
 const key=bulb(0xffeadb,3,[-3,6,5]);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.camera.left=-3;key.shadow.camera.right=3;key.shadow.camera.top=3;key.shadow.camera.bottom=-3;key.shadow.bias=-.0003;
 bulb(0xc5d4ff,1,[4,3,1]);bulb(0xfce8ff,1.25,[2,4,-3]);
 floor=new T.Mesh(new T.PlaneGeometry(60,60),new T.MeshStandardMaterial({roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-.18;floor.receiveShadow=true;floor.userData.softwareSkip=true;scene.add(floor);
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
 activeAction=null;looping=false;setMotionButtons([]);
 if(subject){scene.remove(subject);dispose(subject);subject=null;}
}
function sample(){
 const group=new T.Group(),ring=new T.Mesh(new T.TorusKnotGeometry(.63,.19,144,16,2,3),new T.MeshStandardMaterial({color:0x3456bb,roughness:.39,metalness:.08}));
 ring.castShadow=true;ring.receiveShadow=true;ring.position.y=1.16;ring.rotation.set(.35,-.2,.55);group.add(ring);return group;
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
async function loadBlob(blob, id, request){
 try{
  if(blob.size>cap)throw Error('size');const buf=await blob.arrayBuffer();validateGlb(buf);
  const gltf=await new GLTFLoader().parseAsync(buf,'');
  if(request!==epoch||current!==id){dispose(gltf.scene);return;}
  present(gltf.scene,gltf.animations);
  canvas.dataset.model='loaded';state.value='';
 }catch{if(request===epoch) state.value='이 GLB를 열 수 없어요. 12MB 이하의 단일 GLB를 선택하세요.';}
}
async function builtin(id,request){
 try{
  const res=await fetch(`./models/${id}.glb`,{cache:'no-cache'});
  if(!res.ok)return false;const blob=await res.blob();
  if(request!==epoch||current!==id)return false;
  state.value='불러오는 중';await loadBlob(blob,id,request);
  return request===epoch&&current===id&&canvas.dataset.model==='loaded';
 }catch{return false;}
}
async function route(){
 const id=location.hash.slice(1),city=Object.hasOwn(cities,id)?cities[id]:null, request=++epoch;
 by('cities').hidden=Boolean(city);by('studio').hidden=!city;
 if(!city){current=null; clear();document.title='도시 캐릭터';return;}
 current=id;delete canvas.dataset.model;by('city-title').textContent=city.name;by('source').href=city.ref;document.title=city.name;file.value='';
 try{init();}catch{state.value='이 브라우저에서 WebGL을 열 수 없어요.';return;}
 clear();palette();size();
 if(files.has(id)){state.value='불러오는 중';await loadBlob(files.get(id),id,request);return;}
 state.value='불러오는 중';
 if(await builtin(id,request))return;
 if(request!==epoch||current!==id)return;
 state.value='예제 · 캐릭터는 GLB 열기';subject=sample();scene.add(subject);reset();render();
}
function choose(p){if(!p||!current||!renderer)return;if(!/\.glb$/i.test(p.name)||p.size>cap){state.value='12MB 이하의 GLB를 선택하세요.';return;}files.set(current,p);state.value='불러오는 중';void loadBlob(p,current,++epoch);}
file.addEventListener('change',()=>choose(file.files[0]));
canvas.addEventListener('dragover',e=>e.preventDefault());
canvas.addEventListener('drop',e=>{e.preventDefault();choose(e.dataTransfer.files[0]);});
by('reset').addEventListener('click',reset);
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

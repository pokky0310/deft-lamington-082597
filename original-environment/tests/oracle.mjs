import fs from 'node:fs';import vm from 'node:vm';import {createHash} from 'node:crypto';
const path='original-environment/source/';
const hashes=['ae385113d443db559a6bff318dc3fd35967f4ac905f4a5f2c1346878be21f4b4','ad1c0c8e94f204c15ff535fc1fbf0a61b5a23c94f003d4415fa109a1ba234f54','b3e5a16bb5b2b6013508ccc6d22da5732f01a62cb62916e856b61c072471d20d'];
let files=[32,33,34].map((n,i)=>{let b=fs.readFileSync(path+'pinned-inline-'+n+'.js');if(createHash('sha256').update(b).digest('hex')!==hashes[i])throw Error('pinned source hash');return b.toString('utf8')});
class Vec{constructor(x=0,y=0,z=0){this.set(x,y,z)}set(x,y,z){Object.assign(this,{x,y,z});return this}copy(v){return this.set(v.x,v.y,v.z)}}
class Color{constructor(hex=0){this.setHex(hex)}setHex(h){this.r=((h>>16)&255)/255;this.g=((h>>8)&255)/255;this.b=(h&255)/255;return this}copy(c){Object.assign(this,c);return this}lerp(c,k){for(let n of ['r','g','b'])this[n]+=(c[n]-this[n])*k;return this}}
class Node{constructor(geometry,material){this.geometry=geometry;this.material=material;this.position=new Vec();this.rotation={y:0};this.children=[];this.visible=true}add(n){this.children.push(n)}}
class Geometry{constructor(){this.attributes={}}setAttribute(k,v){this.attributes[k]=v}setDrawRange(a,b){this.range=[a,b]}}
class Attribute{constructor(array){this.array=array}setUsage(){return this}}
class Mat{constructor(v){Object.assign(this,v);this.color=new Color(v.color)}}
class Fog{constructor(){this.color=new Color(0x8899aa);this.density=.0006}}
class Instances extends Node{constructor(g,m,count){super(g,m);this.count=count}setMatrixAt(){}computeBoundingSphere(){}}
const THREE={Group:Node,Mesh:Node,Points:Node,LineSegments:Node,InstancedMesh:Instances,BufferGeometry:Geometry,SphereGeometry:Geometry,TorusGeometry:Geometry,BoxGeometry:Geometry,BufferAttribute:Attribute,MeshBasicMaterial:Mat,PointsMaterial:Mat,LineBasicMaterial:Mat,CanvasTexture:class{},Matrix4:class{makeTranslation(){}},Vector3:Vec,Color,FogExp2:Fog};
const nodes=new Map();const elem=()=>({style:{},children:[],value:'',append(...v){this.children.push(...v)},add(){},addEventListener(){},dispatchEvent(){},getContext(){return {createRadialGradient(){return {addColorStop(){}}},fillRect(){}}}});
const document={createElement:elem,body:elem(),head:elem(),getElementById(id){if(!nodes.has(id))nodes.set(id,elem());return nodes.get(id)}};
const ctx={THREE,document,localStorage:{getItem:()=>null,setItem(){}},Option:class{},Event:class{},setTimeout(){}};vm.createContext(ctx);
vm.runInContext(files[0]+'\n'+files[2],ctx);
const regions=JSON.parse(fs.readFileSync('unity/Assets/Resources/World159/U13/regions.json','utf8')).regions;
let activeTime='day',scene=new Node();scene.userData={};const airFog=new Fog(),underwaterFog=new Fog();
const game={scene,sun:new Node(),camera:new Node(),airFog,underwaterFog,time:()=>activeTime,changeTime:t=>activeTime=t,water(){},renderer:{getPixelRatio:()=>1},audio:{tick(){}}};
const env=ctx.createWorldNextEnvironment(THREE,game);env.boot(regions);
const cases=[];let seconds=0;
const configs=[
 ['region','clock','medium','weak','low','land',1017,3,-206.5,25,.15],
 ['region','clock','high','standard','high','air',479,100,467,50,53],
 ['region','clock','low','off','standard','land',-707,2,-60.5,0,54],
 ['region','clock','medium','weak','standard','land',481.9856453,2,-564,12,54],
 ['region','night','high','weak','high','sea',-595,2,600.21885782,44,.25],
 ['off','night','high','weak','high','dive',-385,-8,799.21234598,12,.2],
 ['rain','day','high','weak','high','dive',-385,-6,799.21234598,30,.2],
 ['fog','dawn','medium','off','standard','land',5000,3,5000,22,.3],
 ['rain','day','high','standard','high','land',1017,3,-206.5,28,.3],
 ['storm','dusk','low','weak','low','land',1017,3,-206.5,35,.1],
 ['sand','day','off','off','high','land',-707,2,-60.5,0,.1],
 ['region','night','medium','weak','low','land',479,3,467,0,.1]
];
for(const [weather,time,effects,camera,quality,mode,x,y,z,speed,dt] of configs){
 env.set('weather',weather);env.set('time',time);env.set('effects',effects);env.set('camera',camera);
 scene.fog=mode==='dive'?underwaterFog:airFog;game.camera.position.set(0,0,0);game.camera.lookAt=()=>{};
 env.animate(dt,{position:new Vec(x,y,z),quality,mode,speed,firstPerson:false,yaw:0,hidden:false,vehicle:'nexus01'},false);
 seconds+=dt;const a=env.audit(),root=scene.children[0],moon=root.children[0],pts=root.children[1],rain=root.children[2],lamps=root.children[3];
 const input={weather,time,effects,camera,quality,mode,x,y,z,speed,dt};
 const expected={weather:a.weather,time:a.time,region:a.region,count:a.count,rain:a.rain,moon:a.moon,lamps:lamps.visible,bob:game.camera.position.y,sun:{...game.sun.position},moonPosition:{...moon.position},fogDensity:scene.fog===airFog||scene.fog===underwaterFog?0:scene.fog.density};
 if(rain.visible)expected.particle=Array.from(rain.geometry.attributes.position.array.slice(0,3));
 else if(pts.visible)expected.particle=Array.from(pts.geometry.attributes.position.array.slice(0,3));
 cases.push({input,expected});
}
const race=ctx.createWorldNextTimeAttack(THREE,new Node());race.arm();
const trace=[],checkpoints=[[1034,-298.5],[1034,-128.5],[1125,-128.5],[1125,-298.5],[1034,-298.5]];
function step(x,z,dt=.05,mode='land',hidden=false,transition=false){race.tick(dt,{position:new Vec(x,2,z),mode,hidden,transition,vehicle:'nexus01',yaw:.13,speed:20});const a=race.audit();trace.push({x,z,dt,mode,hidden,transition,expected:{armed:a.armed,active:a.active,index:a.index,elapsed:a.elapsed,last:a.last,best:a.best?.seconds??null,samples:a.best?.frames?.length??null}})}
step(1020,-298.5); step(1024,-298.5,.05,'land'); // teleport >=4 guard
step(1026,-298.5,.05,'air');step(1027,-298.5,.05,'land',true);step(1028,-298.5);step(1030,-298.5);
let [a,b]=[1030,-298.5];
for(const [x,z] of checkpoints){let n=Math.max(1,Math.ceil(Math.hypot(x-a,z-b)/2.5));for(let i=1;i<=n;i++)step(a+(x-a)*i/n,b+(z-b)*i/n);[a,b]=[x,z]}
if(race.audit().armed||!race.audit().best)throw Error('original race did not finish');
fs.writeFileSync('original-environment/tests/oracle.json',JSON.stringify({cases,trace},null,2));
console.log('U13_ORIGINAL_JS_ORACLE',cases.length,trace.length,race.audit().best.seconds,race.audit().best.frames.length);

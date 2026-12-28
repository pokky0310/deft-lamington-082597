"""Hash-pinned exact original acceleration, steering and shuttle path oracle."""
import gzip,hashlib,json,pathlib,subprocess,sys
b=gzip.decompress(pathlib.Path(sys.argv[1]).read_bytes())
assert hashlib.sha256(b).hexdigest()=="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"
s=b.decode()
def extract(anchor):
 assert s.count(anchor)==1,anchor
 start=s.index(anchor);i=s.index('{',start);j=i+1;depth=1
 while depth:
  depth+=(s[j]=='{')-(s[j]=='}');j+=1
 return s[start:j]
code='\n'.join(extract(a) for a in ['function vj(A,P=.08)', 'function gj(A,P,D,v,g=!1)', 'function Qj(A,P,D,v=!1)'])
anchor='function(A,P){return[P.clone(),new A.Vector3(P.x,-4.6,P.z)'
path=extract(anchor)
anchor='function(A,P,D){const v=P.slice(1).map((A,D)=>A.distanceTo(P[D]))'
sample=extract(anchor)
js=code+'''
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
class V{constructor(x,y,z){this.x=x;this.y=y;this.z=z;}clone(){return new V(this.x,this.y,this.z)}distanceTo(p){return Math.hypot(p.x-this.x,p.y-this.y,p.z-this.z)}lerp(p,t){this.x+=(p.x-this.x)*t;this.y+=(p.y-this.y)*t;this.z+=(p.z-this.z)*t;return this;}}
const A={Vector3:V},makePoints=('''+path+'''),sample=('''+sample+''');
let speeds=[],turns=[],pedals=[],traces=[],paths=[];
for(const b of [false,true])for(const dt of [1/30,1/60,1/120,.05])for(const speed of [-30,-5,-2.1,-.02,-.001,0,.001,.02,1,3.3,8,30,110/3.6])for(const pedal of [-1,-.5,-.001,0,.001,.5,1]){
 for(const brake of [false,true])speeds.push([speed,pedal,brake,dt,b,gj(speed,pedal,brake,dt,b)]);
 turns.push([speed,pedal,dt,b,Qj(speed,pedal,dt,b)]);
}
for(let i=-100;i<=100;i++)pedals.push([i/100,vj(i/100)]);
for(const b of [false,true])for(const rate of [30,60,120]){let speed=0,yaw=-Math.PI/2,x=0,z=0,frames=[];for(let i=0;i<rate*20;i++){
 const t=i/rate,p=t<5?1:t<8?0:t<12?-1:t<16?.7:0,brake=t>=16,steer=t<3?.35:t<8?-1:t<13?.7:0;
 speed=gj(speed,p,brake,1/rate,b);yaw+=Qj(speed,steer,1/rate,b);x+=Math.sin(yaw)*speed/rate;z+=Math.cos(yaw)*speed/rate;frames.push([p,brake,steer,speed,yaw,x,z]);}
 traces.push({rate,b,frames});}
const points=makePoints(A,new V(7.8,0,67.96));
for(const inbound of [true,false])for(let i=0;i<=1080;i++){const age=i/60,v=Math.min(1,age/18),g=v*v*(3-2*v),w=inbound?g:1-g,pt=sample(0,points,w);paths.push({age,inbound,fraction:w,point:[pt.x,pt.y,pt.z]});}
console.log(JSON.stringify({speeds,turns,pedals,traces,paths,points:points.map(p=>[p.x,p.y,p.z])}));
'''
r=subprocess.run(['node','-e',js],capture_output=True,check=True)
data=json.loads(r.stdout);pathlib.Path(sys.argv[2]).write_bytes(r.stdout)
print('ORIGINAL_ORACLE',len(data['speeds']),len(data['turns']),sum(len(t['frames']) for t in data['traces']),len(data['paths']))

"""Run the original minified Stage207 HA, SA, RA and Ni functions on thousands of inputs.
No rewritten JS reference. Source hash and exact function anchors are mandatory."""
import gzip,hashlib,json,pathlib,subprocess,sys
p=pathlib.Path(sys.argv[1]);b=gzip.decompress(p.read_bytes())
assert hashlib.sha256(b).hexdigest()=="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"
s=b.decode()
def extract(anchor):
    assert s.count(anchor)==1,anchor
    start=s.index(anchor);i=s.index('{',start);depth=1
    # These four functions have no braces in strings; source hash fixes the exact payload.
    j=i+1
    while depth:
        depth+=(s[j]=='{')-(s[j]=='}');j+=1
    return s[start:j]
code='\n'.join(extract(x) for x in ('function HA(A,P,D){const v=OA()', 'function SA(A,P,D){const v=OA()', 'function RA(A){return"idle"===WA.passengerPhase', 'function Ni(A,P){if("closing"===A.passengerPhase)'))
js=code+'''
const Ac={height:6.106}; const OA=()=>({x:0,y:0,z:0}); let WA;
const states=[
 {walkFloor:0,inPassenger:false,atHouse:false,state:"ready",passengerY:0,passengerDoor:1,passengerPhase:"idle"},
 {walkFloor:0,inPassenger:false,atHouse:false,state:"parked",passengerY:0,passengerDoor:0,passengerPhase:"idle"},
 {walkFloor:0,inPassenger:false,atHouse:false,state:"parking",passengerY:0,passengerDoor:1,passengerPhase:"idle"},
 {walkFloor:-12,inPassenger:false,atHouse:false,state:"parked",passengerY:-12,passengerDoor:1,passengerPhase:"idle"},
 {walkFloor:0,inPassenger:true,atHouse:false,state:"ready",passengerY:0,passengerDoor:1,passengerPhase:"idle"},
 {walkFloor:0,inPassenger:true,atHouse:false,state:"ready",passengerY:0,passengerDoor:.2,passengerPhase:"moving"},
 {walkFloor:0,inPassenger:true,atHouse:false,state:"ready",passengerY:6.106,passengerDoor:1,passengerPhase:"idle"},
 {walkFloor:0,inPassenger:false,atHouse:true,state:"ready",passengerY:6.106,passengerDoor:1,passengerPhase:"idle"}
];
const rows=[];
for(const state of states){WA=state;const y=state.inPassenger?state.passengerY:state.atHouse?6.106:state.walkFloor;
 for(const x of [-9.11,-9.1,-5.66,-5.65,-4.2,-3.15,-1.55,-.81,-.8,-.49,0,.49,.8,.81,1.55,1.94,1.95,1.96,2.8,3.15,4.2,5.65,5.66,9.1,9.11])
 for(const z of [-7.71,-7.7,-3.2,0,3.2,4.2,4.21,6.4,7.15,7.9,44.25,48.95,49.25,49.3,49.65,50.34,50.45,50.55,52,53.55,53.65,55.6,55.65,56])
 for(const h of [y-.86,y,y+.86]){
  const a=HA(x,h,z),b=SA(x,h,z);
  rows.push({s:states.indexOf(state),x,y:h,z,garage:a===null?"blocked":a,passenger:b===undefined?"undefined":b===null?"blocked":b})
 }
}
const lifts=[];
for(const [from,to] of [[0,6.106],[0,-12],[-12,-20],[6.106,0],[-20,6.106]]){
 let a={passengerPhase:"closing",passengerClock:0,passengerDoor:1,passengerT:0,passengerY:from,passengerFrom:from,passengerTo:to};
 const trace=[];for(let f=0;f<1500;f++){Ni(a,1/60);trace.push({phase:a.passengerPhase,y:a.passengerY,door:a.passengerDoor,t:a.passengerT});if(a.passengerPhase==="idle")break;}
 lifts.push({from,to,trace});
}
process.stdout.write(JSON.stringify({states,rows,lifts}));
'''
r=subprocess.run(['node','-e',js],capture_output=True,check=True)
data=json.loads(r.stdout)
out=pathlib.Path(sys.argv[2]);out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(r.stdout)
print('source oracle',len(data['rows']),'floor cases',sum(len(x['trace']) for x in data['lifts']),'lift frames')

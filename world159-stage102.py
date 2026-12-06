"""Continuous marked and physically supported terminal-to-elevator approach."""
def stage102(data):
 s=data.decode()
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:100],s.count(a))
  s=s.replace(a,b,1)
 # The existing gallery floor and display bays remain unchanged. Put a
 # restrained, flush stone inlay on the real unobstructed center aisle.
 rep("const passenger=new T.Group();passenger.name='Passenger lift / 1F B1 B2 B3';scene.add(passenger);",r"""const passenger=new T.Group();passenger.name='Passenger lift / 1F B1 B2 B3';scene.add(passenger);
 const liftWalk102=new T.Group();liftWalk102.name='B1 actual pedestrian route / terminal to lift';b1Gallery.add(liftWalk102);
 const inlay102=new T.MeshStandardMaterial({color:0x696f70,roughness:.91}),line102=new T.MeshBasicMaterial({color:0xb8d3cc});
 // Flat, no artificial wall/collision. Direct centerline avoids the terminal
 // at (2.8,7.15) and both rows of moving vehicle platforms.
 const lanes102=[];for(const x of [-1.48,1.48])lanes102.push([x,.018,27.9,.085,.008,37.8]);
 batch(liftWalk102,inlay102,lanes102);
 const markers102=[];
 for(const z of [11,20,29,38,46]){
  markers102.push([0,.021,z,.085,.008,.65],[-.20,.021,z+.26,.085,.008,.44,Math.PI/4],[.20,.021,z+.26,.085,.008,.44,-Math.PI/4]);
 }
 batch(liftWalk102,line102,markers102);
 // The real 4.8m landing is at the end of the main aisle, not a new scene.
 batch(liftWalk102,inlay102,[[0,.018,47.7,3.08,.008,.12]]);
 """)
 # Door opening actual width 1.24, reserve .20m character radius.
 # Enforce only while crossing the physical doors, not the broad approach.
 rep("if(liftDoorOpen71(f)&&Math.abs(a)<=.49&&(top?b>=53.55&&b<=55.60:b>=48.95&&b<=50.45))","if(liftDoorOpen71(f)&&Math.abs(a)<=.42&&(top?b>=53.55&&b<=55.60:b>=48.95&&b<=50.45))")
 rep("if(Math.abs(a)>.49||!liftDoorOpen71(f))return undefined;","if(Math.abs(a)>.42||!liftDoorOpen71(f))return undefined;")
 rep("if(!liftDoorOpen71(f)||Math.abs(a)>.75)return;","if(!liftDoorOpen71(f)||Math.abs(a)>.42)return;")
 # Explicit physical pre-door clearance for the player's .20m radius.
 # The old aisle suddenly narrowed at 49.3 even on the clear approach.
 rep("if(b>49.3&&Math.abs(a)>1.95)return null;","if(b>49.42&&Math.abs(a)>1.95)return null;")
 # Remove dead teleport exit function (real exit is walking through cabin).
 a=s.index(' function apLiftLeave159(){');b=s.index(" apEl159('apPassenger159').onclick",a)
 assert 'human119.relocateWalk(point)' in s[a:b]
 s=s[:a]+s[b:]
 return s.encode()
if __name__=='__main__':
 import sys,pathlib
 pathlib.Path(sys.argv[2]).write_bytes(stage102(pathlib.Path(sys.argv[1]).read_bytes()))

from pathlib import Path
JS = r"""// WORLD159 residence collision: actual mesh-derived surfaces, local coordinates in metres (Z-up).
function createResidenceCollision159(T,root,house){
 const surfaces=[],walls=[],grid=new Map(),side=new T.MeshBasicMaterial({side:T.DoubleSide});
 root.updateWorldMatrix(true,true);
 const inv=root.matrixWorld.clone().invert(),ray=new T.Raycaster(),down=new T.Vector3(0,0,-1),normal=new T.Vector3();
 const cell=3,key=(x,y)=>Math.floor(x/cell)+','+Math.floor(y/cell);
 house.updateWorldMatrix(true,true);
 house.traverse(o=>{
  if(!o.isMesh||!o.geometry?.attributes.position)return;
  const name=o.userData.name||o.name,transform=inv.clone().multiply(o.matrixWorld);o.geometry.computeBoundingBox();
  const b=o.geometry.boundingBox.clone().applyMatrix4(transform),s=b.getSize(new T.Vector3());
  if(!Number.isFinite(s.x+s.y+s.z)||b.max.z<-6.3||b.min.z>7.9)return;
  const step=/^CLIFF_HOUSE_V24[._]?glb_(47[6-9]|48[0-9]|49[0-7])$/.test(name)||/^V83_spiral_(tread\d+|top_landing)$/.test(name);
  const floor=step||/^(B1_floor|V68_stair_walkfloor|V68_B1_lift_landing|V69_(lab_floor|gallery_floor|gallery_wing_[LR]|display_pod_[LR]\d+|custom_platform)|CLIFF_HOUSE_V24[._]?glb(_1)?|V83_(ground_stair_oak|upper_floor_infill)|V75_exterior_terrace|entry_floor|entry_join_wood59|step58_\d+)$/.test(name);
  if(floor){const m=new T.Mesh(o.geometry,side);m.matrixAutoUpdate=false;m.matrixWorld.copy(transform);const entry={name,b,m,nm:new T.Matrix3().getNormalMatrix(transform)};surfaces.push(entry);
   for(let i=Math.floor(b.min.x/cell);i<=Math.floor(b.max.x/cell);i++)for(let j=Math.floor(b.min.y/cell);j<=Math.floor(b.max.y/cell);j++){const k=i+','+j;if(!grid.has(k))grid.set(k,[]);grid.get(k).push(entry);}
  }
  // Thin vertical architectural panels, explicit structural walls/guard panels and stair side rails.
  // Do not use a whole-house box: it would close doorways and the stairs.
  const structural=/^(B1_(east|north|south)|V68_service_(partition|header)|V69_display_backplate|V83_basement_guard_(north|south|east|west)|V83_landing_glass|V84_fluted_spiral_core|V83_spiral_spine|V68_B1_stair_(rail|stringer))/.test(name);
  const thinWall=s.z>1.5&&Math.min(s.x,s.y)<.48&&Math.max(s.x,s.y)>1.2&&b.min.x>=-6.5&&b.max.x<=47.5&&b.min.y>=-4.5&&b.max.y<=42.5;
  if(!floor&&(structural||thinWall)&&!/door|header|light|trim|louver|curtain|baluster|post|arm|nosing|dark_edge/i.test(name))walls.push({name,b});
 });
 const stepCount=surfaces.filter(e=>/^CLIFF_HOUSE_V24[._]?glb_(47[6-9]|48[0-9]|49[0-7])$/.test(e.name)).length;
 if(stepCount!==22||!surfaces.some(e=>e.name==='B1_floor'))throw Error('Residence walk surfaces missing: '+stepCount);
 function support(x,y,z){
  let best=null;ray.set(new T.Vector3(x,y,z+.36),down);ray.near=0;ray.far=.78;
  for(const e of grid.get(key(x,y))||[]){const b=e.b;if(x<b.min.x-1e-5||x>b.max.x+1e-5||y<b.min.y-1e-5||y>b.max.y+1e-5||b.max.z<z-.42||b.min.z>z+.36)continue;
   for(const h of ray.intersectObject(e.m,false)){if(!h.face||normal.copy(h.face.normal).applyNormalMatrix(e.nm).z<.65)continue;const v=h.point.z;if(v<=z+.36&&v>=z-.42&&(best===null||v>best))best=v;}
  }
  return best;
 }
 function height(x,y,z){
  // Real floor tops, plus the tiny (0.14 m) upper-landing seam. Never bridge a flight opening.
  let h=support(x,y,z);if(h!==null)return h;
  if(x>=16.75&&x<=18.65&&y>=19.20&&y<=19.40&&Math.abs(z)<.42)return 0;
  return null;
 }
 function blocked(a,b){const r=.20,foot=Math.min(a.z,b.z),head=Math.max(a.z,b.z)+1.65;
  for(const w of walls){const q=w.b;if(q.max.z<=foot+.30||q.min.z>=head||q.max.x<Math.min(a.x,b.x)-r||q.min.x>Math.max(a.x,b.x)+r||q.max.y<Math.min(a.y,b.y)-r||q.min.y>Math.max(a.y,b.y)+r)continue;
   const overlap=p=>p.x>q.min.x-r&&p.x<q.max.x+r&&p.y>q.min.y-r&&p.y<q.max.y+r;
   if(!overlap(b))continue;
   if(overlap(a)){const depth=p=>Math.min(p.x-q.min.x+r,q.max.x+r-p.x,p.y-q.min.y+r,q.max.y+r-p.y);if(depth(b)<depth(a)-1e-6)continue;}
   return true;
  }
  return false;
 }
 return {height,blocked,stats:{surfaces:surfaces.length,basementSteps:stepCount,walls:walls.length},surfaces,walls};
}
"""

def collision_patch(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, (old[:100],html.count(old))
        html=html.replace(old,new,1)
    once('const cliff120=(()=>{',JS+'\nconst cliff120=(()=>{')
    once(' const lift145={phase:', ' let collision159=null;\n const lift145={phase:')
    once('root.add(gltf.scene);state.houseLoaded=true;', 'root.add(gltf.scene);root.updateWorldMatrix(true,true);collision159=createResidenceCollision159(THREE,root,gltf.scene);console.log("WORLD159 residence collision",collision159.stats);state.houseLoaded=true;')
    once('  if(p.x<5||p.x>45.5||p.y<1.5||p.y>40||Math.abs(p.z+5.976)>2.1)return null;\n  return coords(p.x,p.y,liftFloor145).y;', '  if(!collision159)return null;\n  const height=collision159.height(p.x,p.y,p.z);\n  return height===null?null:coords(p.x,p.y,height).y;')
    once(' function liftDrive145(dt){', ''' function residenceWalkBlocked159(a,b){
  if(!collision159)return true;
  return collision159.blocked(root.worldToLocal(a.clone()),root.worldToLocal(b.clone()));
 }
 function liftDrive145(dt){''')
    once('warm145,basementFloor145,liftPhase145:', 'warm145,basementFloor145,residenceWalkBlocked159,collision159Stats:()=>collision159?.stats,liftPhase145:')
    once('let nx=pos.x+delta.x,nz=pos.z+delta.z,y=game.ground(nx,pos.y,nz);if(y!==null&&Math.abs(y-pos.y)<.55)pos.set(nx,y,nz);', '''const steps=Math.max(1,Math.ceil(Math.hypot(delta.x,delta.z)/.075));
 for(let i=0;i<steps;i++){const nx=pos.x+delta.x/steps,nz=pos.z+delta.z/steps,y=game.ground(nx,pos.y,nz);if(y===null||!Number.isFinite(y)||Math.abs(y-pos.y)>.36)break;const next=new T.Vector3(nx,y,nz);if(game.walkBlocked?.(pos,next))break;pos.copy(next);}''')
    once(' ground:(x,y,z)=>{if(window.world120Residence?.liftPhase145()', ''' walkBlocked:(a,b)=>{const residence=window.world120Residence;if(residence?.liftPhase145()==='basement')return residence.residenceWalkBlocked159(a,b);return sweepQuery62([a.x,a.y+.9,a.z],[b.x,b.y+.9,b.z],[.20,.60,.20]).t<1;},
 ground:(x,y,z)=>{if(window.world120Residence?.liftPhase145()''')
    once("scene.getObjectByName('WORLD58 Factory East District'),airportDetail25,expansion62].filter(Boolean);", "scene.getObjectByName('WORLD58 Factory East District'),scene.getObjectByName('WORLD159 Seaside community campus'),airportDetail25,expansion62].filter(Boolean);")
    once(' if(!onlyRoots)for(const p of Object.values(sites58.landmarks)){\n  const tower=p.tiers>0;', " if(!onlyRoots)for(const p of Object.values(sites58.landmarks)){\n  if(p.kind==='community-campus')continue; // actual campus mesh boxes are indexed above\n  const tower=p.tiers>0;")
    once('liftRender145(lift145.phase===\'basement\'||lift145.level<-.45,dt);', '''const actor=human119.active()?human119.actor():null;
  const walkingAbove=lift145.phase==='basement'&&actor?.visible&&root.worldToLocal(actor.position.clone()).z>1.06;
  liftRender145(!walkingAbove&&(lift145.phase==='basement'||lift145.level<-.45),dt);''')
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(collision_patch(src.read_bytes()))

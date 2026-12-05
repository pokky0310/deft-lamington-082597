// WORLD159 Stage70: retain the natural northern mountain profile at the
// relocated coastal terrain join; no road, residence or volcano geometry changes.
const valleyAudit70={vertices:0,edgeMaxBefore:0,edgeMaxAfter:0,clippedTiles:0,cutTriangles:0};
function blendValley70(terrain){
 const v=terrain.v,c=terrain.c,b=terrain.bounds;
 for(let i=0;i<v.length;i+=3){
  const x=v[i],z=v[i+2],d=z-b[2];
  if(d<-.001||d>112||x<-1070||x>b[1])continue;
  // Do not move the original coastal cliff face west of the shared mountain.
  const w=(1-THREE.MathUtils.smoothstep(d,0,112))*THREE.MathUtils.smoothstep(x,-1070,-1040);
  if(w<=0)continue;
  const target=naturalHeight70(x,z)-.14,old=v[i+1];
  v[i+1]=THREE.MathUtils.lerp(old,target,w);
  const g=.5+.25*Math.sin(x*.023+z*.031)+.25*Math.cos(z*.042-x*.018);
  const color=[.17+.06*g,.245+.075*g,.105+.035*g];
  for(let k=0;k<3;k++)c[i+k]=THREE.MathUtils.lerp(c[i+k],color[k],w*.82);
  valleyAudit70.vertices++;
  if(d<.001&&x>=-1040){valleyAudit70.edgeMaxBefore=Math.max(valleyAudit70.edgeMaxBefore,Math.abs(old-target));valleyAudit70.edgeMaxAfter=Math.max(valleyAudit70.edgeMaxAfter,Math.abs(v[i+1]-target));}
 }
}
// Exact rectangle subtraction. Keep untouched tiles and compact only tiles
// whose triangles actually intersect the relocated terrain rectangle.
function cutTerrain70(o,b){
 const g=o.geometry,attrs=Object.keys(g.attributes).filter(k=>['position','color','uv','normal'].includes(k)),p=g.attributes.position,ix=g.index,n=ix?ix.count:p.count;
 const posId=i=>ix?ix.getX(i):i;
 const rect=[[b[0],0,b[2]],[b[1],0,b[2]],[b[1],0,b[3]],[b[0],0,b[3]]];
 const arrays=Object.fromEntries(attrs.map(k=>[k,[]])),indices=[],map=new Map();let changed=0;
 function row(id){const a=[];for(const k of attrs){const at=g.attributes[k];for(let j=0;j<at.itemSize;j++)a.push(j===0?at.getX(id):j===1?at.getY(id):j===2?at.getZ(id):at.getW(id));}return a;}
 // Ensure world XYZ are the first three values (the clipping helper interpolates all attributes).
 if(attrs[0]!=='position'){attrs.splice(attrs.indexOf('position'),1);attrs.unshift('position');}
 function add(r){const key=r.map(v=>v.toFixed(6)).join(',');if(map.has(key))return map.get(key);const id=map.size;map.set(key,id);let at=0;for(const k of attrs){const size=g.attributes[k].itemSize;arrays[k].push(...r.slice(at,at+size));at+=size;}return id;}
 // Fast rejection before allocating any new vertex arrays for a tile.
 let intersects=false;
 for(let i=0;i<n;i+=3){const a=posId(i),c=posId(i+1),d=posId(i+2);if(Math.max(p.getX(a),p.getX(c),p.getX(d))>b[0]&&Math.min(p.getX(a),p.getX(c),p.getX(d))<b[1]&&Math.max(p.getZ(a),p.getZ(c),p.getZ(d))>b[2]&&Math.min(p.getZ(a),p.getZ(c),p.getZ(d))<b[3]){intersects=true;break;}}
 if(!intersects)return 0;
 for(let i=0;i<n;i+=3){
  const ids=[posId(i),posId(i+1),posId(i+2)],poly=ids.map(row);
  if(Math.max(...poly.map(v=>v[0]))<=b[0]||Math.min(...poly.map(v=>v[0]))>=b[1]||Math.max(...poly.map(v=>v[2]))<=b[2]||Math.min(...poly.map(v=>v[2]))>=b[3]){
   indices.push(...poly.map(add));continue;
  }
  let inside=poly;const pieces=[];
  for(let k=0;k<4&&inside.length>=3;k++){
   const a=rect[k],c=rect[(k+1)%4],outside=half44(inside,a,c,false);
   if(outside.length>=3)pieces.push(outside);
   inside=half44(inside,a,c,true);
  }
  changed++;
  for(const piece of pieces)for(let k=1;k+1<piece.length;k++){if(Math.abs(cross44(piece[0],piece[k],piece[k+1]))<1e-8)continue;indices.push(add(piece[0]),add(piece[k]),add(piece[k+1]));}
 }
 if(!indices.length){o.visible=false;g.setIndex([]);return changed;}
 const compact=new THREE.BufferGeometry();
 for(const k of attrs)compact.setAttribute(k,new THREE.Float32BufferAttribute(arrays[k],g.attributes[k].itemSize));
 compact.setIndex(indices);compact.computeBoundingBox();compact.computeBoundingSphere();o.geometry=compact;valleyAudit70.clippedTiles++;return changed;
}

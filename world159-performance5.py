from pathlib import Path

GPU = r'''// WORLD159 stage 5: release only private, inactive forest GPU buffers. CPU geometry is retained verbatim.
const forestGpuRecords159=[];
const forestGpu159={residentBytes:0,peakBytes:0,registeredBytes:0,registeredTiles:0,residentTiles:0,evictions:0,reuploads:0,freedBytes:0,softBudgetBytes:(touchDevice40?96:192)*1048576};
perf159.forestGpu=forestGpu159;
function noteForestGpu159(r,now){
 if(!r.resident){r.resident=true;forestGpu159.residentBytes+=r.bytes;forestGpu159.residentTiles++;if(r.evicted)forestGpu159.reuploads++;forestGpu159.peakBytes=Math.max(forestGpu159.peakBytes,forestGpu159.residentBytes);}
 r.lastDraw=now;
}
function registerForestGpu159(mesh){
 const g=mesh.geometry,bytes=(g.index?.array.byteLength||0)+Object.values(g.attributes).reduce((n,a)=>n+a.array.byteLength,0);
 const r={mesh,bytes,resident:false,evicted:false,lastDraw:0};forestGpuRecords159.push(r);forestGpu159.registeredTiles++;forestGpu159.registeredBytes+=bytes;
 mesh.onAfterRender=()=>noteForestGpu159(r,performance.now());
}
function trimForestGpu159(now){
 // No visible tiles, textures, materials, source/shared attributes or collision objects are disposed.
 // A bounded number of cold tiles per scan limits release/re-upload spikes. The budget is a soft target.
 let released=0;
 while(released<2){
  const age=forestGpu159.residentBytes>forestGpu159.softBudgetBytes?10000:30000;
  let victim=null;
  for(const r of forestGpuRecords159){if(!r.resident||r.mesh.visible||now-r.lastDraw<age)continue;if(!victim||r.lastDraw<victim.lastDraw||(r.lastDraw===victim.lastDraw&&r.bytes>victim.bytes))victim=r;}
  if(!victim)break;
  victim.mesh.geometry.dispose();victim.resident=false;victim.evicted=true;forestGpu159.residentBytes-=victim.bytes;forestGpu159.residentTiles--;forestGpu159.evictions++;forestGpu159.freedBytes+=victim.bytes;released++;
 }
 return released;
}
'''

def performance5(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,(old[:100],html.count(old))
        html=html.replace(old,new,1)
    once('window.world159Performance=()=>JSON.parse(JSON.stringify(perf159));',GPU+'\nwindow.world159Performance=()=>JSON.parse(JSON.stringify(perf159));')
    once('residenceForestChunks145.push({mesh,bounds:t.box.clone().applyMatrix4(mesh.matrixWorld),range});','residenceForestChunks145.push({mesh,bounds:t.box.clone().applyMatrix4(mesh.matrixWorld),range});if(pack)registerForestGpu159(mesh);')
    once('perfFrames159=0;perfSeconds159=0;','if(!photos59.active&&!garage56.previous)trimForestGpu159(now);\n perfFrames159=0;perfSeconds159=0;')
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(performance5(src.read_bytes()))

from pathlib import Path

def performance4(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,(old[:100],html.count(old))
        html=html.replace(old,new,1)
    # Recycle pose buffers while preserving the previous displayed pose for jump blending.
    once('function pose(m,k,t){let count=', '''const posePool159=new WeakMap();let poseCursor159=0;
function poseBuffer159(m,N){let pool=posePool159.get(m);if(!pool){pool=[];posePool159.set(m,pool);}while(pool[poseCursor159]===shown&&shown)poseCursor159++;const i=poseCursor159++;return pool[i]||(pool[i]=new Float32Array(N));}
function pose(m,k,t){let count=''')
    once('let out=new Float32Array(N);for(let n=0;n<N;n++)','let out=poseBuffer159(m,N);for(let n=0;n<N;n++)')
    once('function step(dt){const showPlayer=game.show();','function step(dt){poseCursor159=0;const showPlayer=game.show();')
    # Normalize each shared vertex once, then scatter to the original UV-separated triangle corners.
    once('for(let i=0;i<ix.length;i++){let j=ix[i]*3,k=i*3,L=Math.hypot(nn[j],nn[j+1],nn[j+2])||1;for(let d=0;d<3;d++){q[k+d]=p[j+d];ns[k+d]=nn[j+d]/L;}}', '''for(let j=0;j<nn.length;j+=3){const L=Math.hypot(nn[j],nn[j+1],nn[j+2])||1;nn[j]/=L;nn[j+1]/=L;nn[j+2]/=L;}for(let i=0;i<ix.length;i++){const j=ix[i]*3,k=i*3;q[k]=p[j];q[k+1]=p[j+1];q[k+2]=p[j+2];ns[k]=nn[j];ns[k+1]=nn[j+1];ns[k+2]=nn[j+2];}''')
    # Avoid a large flattened JS array during selection; preserve the original index order.
    once('const ix=Uint32Array.from(m.faces.flat()),g=new T.BufferGeometry();','const ix=new Uint32Array(m.faces.length*3);for(let i=0;i<m.faces.length;i++)ix.set(m.faces[i],i*3);const g=new T.BufferGeometry();')
    once('new T.BufferAttribute(new Float32Array(ix.length*3),3));g.setAttribute(\'normal\',new T.BufferAttribute(new Float32Array(ix.length*3),3));',"new T.BufferAttribute(new Float32Array(ix.length*3),3).setUsage(T.DynamicDrawUsage));g.setAttribute('normal',new T.BufferAttribute(new Float32Array(ix.length*3),3).setUsage(T.DynamicDrawUsage));")
    once('const pos=new T.Vector3(),delta=new T.Vector3(),view=new T.Vector3();','const pos=new T.Vector3(),delta=new T.Vector3(),view=new T.Vector3(),nextWalk159=new T.Vector3();')
    once('const next=new T.Vector3(nx,y,nz);if(game.walkBlocked?.(pos,next))break;pos.copy(next);','nextWalk159.set(nx,y,nz);if(game.walkBlocked?.(pos,nextWalk159))break;pos.copy(nextWalk159);')
    once("status.textContent=riding?'BIKE · 乗車中':'車内 · Pで降車';","const caption159=riding?'BIKE · 乗車中':'車内 · Pで降車';if(status.textContent!==caption159)status.textContent=caption159;")
    once("updateMesh(p);status.textContent=label;","updateMesh(p);if(status.textContent!==label)status.textContent=label;")
    once("updateMesh(p);status.textContent=jump>=0?'ジャンプ':moving?(run?'走行':'歩行'):'徒歩待機';","updateMesh(p);const label159=jump>=0?'ジャンプ':moving?(run?'走行':'歩行'):'徒歩待機';if(status.textContent!==label159)status.textContent=label159;")
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(performance4(src.read_bytes()))

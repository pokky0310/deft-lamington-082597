def stage54(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage54 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Apply to Stage52, not Stage53: all original terrain heights and geometry retained.
    anchor="const coastKey139=mountainFinish118.customProgramCacheKey;mountainFinish118.customProgramCacheKey=()=>coastKey139()+'-coast139';"
    once(anchor,anchor+'\n'+r"""// WORLD159: single shared mipmapped short grass and soil material.
function makeGround54(){
 const N=512,c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d',{alpha:false});let seed=0x7213ac45;
 const rand=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return(seed>>>0)/4294967296;},tau=2*Math.PI;
 const density=(x,y)=>{const u=x/N*tau,v=y/N*tau;return THREE.MathUtils.smoothstep(.5+.22*Math.sin(3*u+2*v+1.3*Math.sin(v*2))+.13*Math.cos(7*u-4*v)+.08*Math.sin(13*v+5*u),.24,.68);};
 const im=g.createImageData(N,N);for(let y=0;y<N;y++)for(let x=0;x<N;x++){const d=density(x,y),n=(rand()-.5)*25,i=(y*N+x)*4;im.data[i]=113-35*d+n;im.data[i+1]=88+13*d+n;im.data[i+2]=54-11*d+n*.6;im.data[i+3]=255;}g.putImageData(im,0,0);
 for(let i=0;i<30000;i++){const x=rand()*N,y=rand()*N;if(rand()>.19+.76*density(x,y))continue;const l=rand(),dry=rand()<.23,len=2+rand()*7,a=rand()*tau,dx=Math.cos(a)*len,dy=Math.sin(a)*len;g.strokeStyle=dry?'rgba('+(143+l*42|0)+','+(128+l*31|0)+','+(67+l*26|0)+',.75)':'rgba('+(42+l*70|0)+','+(65+l*72|0)+','+(22+l*39|0)+',.84)';g.lineWidth=.55+rand()*.8;for(let ox=-1;ox<=1;ox++)for(let oy=-1;oy<=1;oy++){if((ox!==0&&x>10&&x<N-10)||(oy!==0&&y>10&&y<N-10))continue;const xx=x+ox*N,yy=y+oy*N;g.beginPath();g.moveTo(xx,yy);g.quadraticCurveTo(xx+dx*.45-dy*.2,yy+dy*.45+dx*.2,xx+dx,yy+dy);g.stroke();}}
 for(let i=0;i<1600;i++){const x=rand()*N,y=rand()*N,r=.3+rand()*1.4,l=83+rand()*55|0;g.fillStyle='rgba('+(l+9)+','+l+','+(l-17)+',.65)';g.fillRect(x,y,r*1.6,r);}
 const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;return t;
}
const groundTexture54=makeGround54(),previousGround54=mountainFinish118.onBeforeCompile,previousGroundKey54=mountainFinish118.customProgramCacheKey;
mountainFinish118.onBeforeCompile=shader=>{
 previousGround54(shader);shader.uniforms.groundTexture54={value:groundTexture54};
 shader.vertexShader='varying vec3 groundWorld54;\n'+shader.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ngroundWorld54=(modelMatrix*vec4(transformed,1.0)).xyz;');
 shader.fragmentShader='uniform sampler2D groundTexture54; varying vec3 groundWorld54;\n'+shader.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n {vec2 p=groundWorld54.xz;float slope=abs(normalize(cross(dFdx(groundWorld54),dFdy(groundWorld54))).y);float mask=smoothstep(-.018,.035,diffuseColor.g-diffuseColor.r)*smoothstep(.48,.88,slope);float fade=1.0-smoothstep(65.0,210.0,length(vViewPosition));vec3 grass=texture2D(groundTexture54,p*.53).rgb;float broad=.5+.25*sin(p.x*.31+sin(p.y*.16)*1.2)+.25*cos(p.y*.27-p.x*.13);vec3 tint=mix(vec3(.80,.72,.48),vec3(.72,.92,.50),smoothstep(.15,.8,broad));diffuseColor.rgb=mix(diffuseColor.rgb,grass*tint*2.05,mask*fade*.84);}');
};
mountainFinish118.customProgramCacheKey=()=>previousGroundKey54()+'-grass-earth54';
const groundCompile54=mountainFinish118.onBeforeCompile,groundKey54=mountainFinish118.customProgramCacheKey;
""")
    # Keep the beneficial interior prewarm from Stage53.
    once("['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1]],",
         """['room_1f',[6.4,2.4,1.65],[15,9,1.1]],
    ['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1]],""")
    once("warm52.done=warm52.views.length===4", "warm52.done=warm52.views.length===5")
    anchor="if(new URLSearchParams(location.search).has('verify48'))window.world159Verify48=()=>{"
    once(anchor,r"""if(new URLSearchParams(location.search).has('verify54'))window.world159Verify54=()=>{
 if(!ready||!collision159||!root.parent)return null;
 const saved={position:camera.position.clone(),quaternion:camera.quaternion.clone(),far:camera.far,fog:scene.fog,shadow:renderer.shadowMap.enabled,visible:root.visible};const rows=[];
 try{camera.far=650;camera.updateProjectionMatrix();renderer.shadowMap.enabled=false;root.visible=true;scene.fog=fog48;fog48.near=420;fog48.far=640;
 for(const [name,x,z,alt,dx,dz] of [['grass_close',120,-1010,1.8,3,-6],['grass_walk',120,-1010,3.1,13,-22],['grass_field',-70,-1030,5.5,38,-50]]){
  camera.position.set(x,joinedHeight36E(x,z)+alt,z);camera.lookAt(x+dx,joinedHeight36E(x+dx,z+dz)+.1,z+dz);camera.updateMatrixWorld(true);updateTreeLOD47();cityLod118?.update(camera);
  for(const mode of ['before','after']){mountainFinish118.onBeforeCompile=mode==='before'?previousGround54:groundCompile54;mountainFinish118.customProgramCacheKey=mode==='before'?previousGroundKey54:groundKey54;mountainFinish118.needsUpdate=true;renderer.render(scene,camera);rows.push({name:name+'_'+mode,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});}
 }return {rows,terrain:terrainAudit44};}finally{mountainFinish118.onBeforeCompile=groundCompile54;mountainFinish118.customProgramCacheKey=groundKey54;mountainFinish118.needsUpdate=true;camera.position.copy(saved.position);camera.quaternion.copy(saved.quaternion);camera.far=saved.far;camera.updateProjectionMatrix();scene.fog=saved.fog;renderer.shadowMap.enabled=saved.shadow;root.visible=saved.visible;}
};
"""+anchor)
    return html

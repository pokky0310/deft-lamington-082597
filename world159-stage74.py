from pathlib import Path
def stage74(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage74 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    once(" const limbCache73=new WeakMap();",Path(__file__).with_name("world159-motion74.js").read_text()+"\n const limbCache73=new WeakMap();")
    once("const q=prone42,c=Math.max(crouch42*(1-q),land42*.20);",
         "const q=prone42,c=crouch42*(1-q);if(q<.002&&c>.002){return flex74(p,data[person],c,crawlPhase73,moving,false);}")
    # No per-frame sole re-grounding in flight, only the authored launch and landing.
    once("airTime42+=dt;const t=Math.min(1,airTime42/airDuration42);air42=4*airPeak42*t*(1-t);",
         "airTime42+=dt;const t=Math.min(1,airTime42/airDuration42),u=Math.max(0,Math.min(1,(t-.22)/.57));air42=4*airPeak42*u*(1-u);")
    once("airDuration42=Math.max(.48,Math.min(.85,(m.counts.jump-1)/30));",
         "airDuration42=Math.max(.88,Math.min(1.12,(m.counts.jump-1)/30+.16));")
    once("airTime42=0;jumpFrom72=shown?.slice()||null;jump=0;return true;",
         "airTime42=0;jumpFrom72=shown?.slice()||null;jump=0;return true;")
    once("let p=kind==='walk'?walking(m,gaitClock30):kind==='run'?pose(m,'run',gaitClock30):pose(m,kind,clock);",
         "let p=kind==='walk'?walking(m,gaitClock30):kind==='run'?pose(m,'run',gaitClock30):pose(m,kind,clock),flightPose74=false;")
    start=html.index(b"if(jump>=0){jump=airTime42;")
    end=html.index(b"else {stancePose42",start)
    html=html[:start]+r"""if(jump>=0){jump=airTime42;const phase=Math.min(1,airTime42/airDuration42),j=jumpPose74(m,phase,airPeak42,moving);
  p=j.p;air42=j.h;flightPose74=j.airborne;
  if(jump<.11&&jumpFrom72)blend(p,jumpFrom72,1-ease(jump/.11));
  if(phase>=1){jump=-1;air42=0;airTime42=0;land42=1;jumpFrom72=null;prev=p.slice();blendTime=0;}
 }""".encode()+html[end:]
    once("groundPose72(p,air42);}motion72.frames++;",
         """if(!flightPose74)groundPose72(p,air42);else{let low=Infinity,high=-Infinity;for(let i=1;i<p.length;i+=3){low=Math.min(low,p[i]*2);high=Math.max(high,p[i]*2);}motion72.lastMin=low;motion72.lastHeight=high-low;}}motion72.frames++;""")
    once("capture('motion_jump_1','jump',8);capture('motion_jump_2','idle',12);capture('motion_land','idle',60);",
         """capture('motion_jump_1','jump',10);capture('motion_jump_takeoff','idle',10);capture('motion_jump_2','idle',9);capture('motion_jump_descent','idle',10);capture('motion_jump_touchdown','idle',12);capture('motion_land','idle',48);""")
    once("cam.position.copy(p).add(new THREE.Vector3(3.9,.85,2.7));",
         "cam.position.copy(p).add(new THREE.Vector3(2.65,.65,1.85));")
    return html

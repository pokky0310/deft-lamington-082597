def stage73(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage73 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Keep the published walk/run/jump clips and measured foot correction.
    # Add a rest-coordinate weighted arm bend and dedicated low crawling motion.
    # Weights use each original male/female rest mesh; no per-frame topology changes.
    once(" function stancePose42(p,t,moving){",
         r""" const limbCache73=new WeakMap();
 function limbs73(m){
  let a=limbCache73.get(m);if(a)return a;
  const rest=m.frames.idle,n=m.nv,span=(()=>{let x=0;for(let i=0;i<n;i++)if(rest[i*3+1]*2>-.25&&rest[i*3+1]*2<.60)x=Math.max(x,Math.abs(rest[i*3]*2));return x;})();
  const arms=new Float32Array(n),forearms=new Float32Array(n),legs=new Float32Array(n);
  for(let i=0;i<n;i++){const x=rest[i*3]*2,y=rest[i*3+1]*2,side=Math.abs(x)/Math.max(.2,span);
   const w=T.MathUtils.smoothstep(side,.52,.82)*T.MathUtils.smoothstep(y,-.30,-.13)*(1-T.MathUtils.smoothstep(y,.49,.68));
   arms[i]=w;forearms[i]=w*(1-T.MathUtils.smoothstep(y,.10,.36));legs[i]=1-T.MathUtils.smoothstep(y,-.49,-.18);
  }a={rest,arms,forearms,legs};limbCache73.set(m,a);return a;
 }
 let crawlPhase73=0;
 function stancePose42(p,t,moving){""")
    once("const c=Math.max(crouch42,land42*.20),q=prone42;",
         "const q=prone42,c=Math.max(crouch42*(1-q),land42*.20);")
    once("const S=(a,b,v)=>T.MathUtils.smoothstep(v,a,b);\n   // Preserve the ankle region and soften the knee/hip transitions.",
         """const S=(a,b,v)=>T.MathUtils.smoothstep(v,a,b),limbs=limbs73(data[person]),rest=limbs.rest;
   // A separate crawl posture gradually replaces the upright gait, with arms reaching forward.
   const q2=q*q*(3-2*q),wave=moving?Math.sin(crawlPhase73):0;
   // Preserve the ankle region and soften the knee/hip transitions.""")
    once("const thigh=S(-.91,-.47,y),hip=S(-.59,-.18,y),torso=S(-.12,.64,y);",
         """const j=i/3,rx=rest[i]*2,ry=rest[i+1]*2,rz=rest[i+2]*2,arm=limbs.arms[j],fore=limbs.forearms[j],leg=limbs.legs[j],side=rx<0?-1:1;
    if(q2>.001){
     x+=(rx-x)*q2;y+=(ry-y)*q2;z+=(rz-z)*q2;
     // Swing upper arms ahead of the shoulders. Bend elbows to place hands near the head.
     const reach=q2*arm*(1.38+.13*side*wave),dy=y-.48,cz=z+.025;
     y=.48+dy*Math.cos(reach)+cz*Math.sin(reach);z=-.025-dy*Math.sin(reach)+cz*Math.cos(reach);
     y+=q2*fore*(.22+.09*side*wave);z-=q2*fore*.10;
     x+=q2*arm*side*.055;
     y+=q2*leg*side*wave*.055;z+=q2*leg*(.045+.04*side*wave);
    }
    if(c>.002&&fore>.001){const bend=c*fore*.83,dy=y-.22,dz=z+.025;y=.22+dy*Math.cos(bend)+dz*Math.sin(bend);z=-.025-dy*Math.sin(bend)+dz*Math.cos(bend);}
    const thigh=S(-.91,-.47,y),hip=S(-.59,-.18,y),torso=S(-.12,.64,y);""")
    once("if(moving)gaitClock30+=dt*gaitRate31(actualSpeed,nextKind==='run');",
         "if(moving){gaitClock30+=dt*gaitRate31(actualSpeed,nextKind==='run');crawlPhase73=(crawlPhase73+dt*Math.min(7,actualSpeed*10))%(2*Math.PI);}")
    once("const k=1-Math.exp(-Math.min(.1,dt)*15);",
         "const k=1-Math.exp(-Math.min(.1,dt)*(stance42==='prone'||prone42>.05?8:12));")
    # Avoid reusing a previous jump source after respawn; respect all existing movement controls.
    once("function resetStance42(){stance42='stand';crouch42=prone42=air42=land42=airTime42=0;}",
         "function resetStance42(){stance42='stand';crouch42=prone42=air42=land42=airTime42=0;jumpFrom72=null;crawlPhase73=0;}")
    # Keep standing action visually distinct: preserve icons' shape, add upward cue to stand.
    once("stand:'<circle cx=\"17\" cy=\"6\" r=\"3.4\"/><path d=\"M17 12v10m0-9-7 6m7-6 7 6m-7 3-5 10m5-10 5 10\"/>'",
         "stand:'<circle cx=\"18\" cy=\"6\" r=\"3.4\"/><path d=\"M18 12v10m0-9-7 6m7-6 7 6m-7 3-5 10m5-10 5 10\"/><path class=\"arrow72\" d=\"M3 16V5m-3 4 3-4 3 4\"/>'")
    # Capture actual movement and stop after crouch/prone in the gameplay loop,
    # rather than judging only the static end pose.
    once("capture('motion_crouch','crouch',26);capture('motion_stand','crouch',28);capture('motion_prone','prone',30);capture('motion_recover','prone',30);",
         """capture('motion_crouch','crouch',40);
   capture('motion_crouch_walk','walk',30);capture('motion_crouch_stop','idle',30);
   capture('motion_stand','crouch',40);capture('motion_prone','prone',45);
   capture('motion_crawl_1','walk',25);capture('motion_crawl_2','walk',25);capture('motion_crawl_stop','idle',30);
   capture('motion_recover','prone',55);""")
    return html

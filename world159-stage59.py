from pathlib import Path
def stage59(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage59 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    anchor="function mergedGeometry47(records){"
    once(anchor,Path(__file__).with_name("world159-curve59.js").read_text()+"\n"+anchor)
    once("material==='bark'?curveTreeBark58(records,type):mergedGeometry47(rs)",
         "material==='bark'?curveTreeBark59(records,type):mergedGeometry47(rs)")
    once("bedRock52=curveRock58(old);old.dispose();","bedRock52=curveRock59(old);old.dispose();")
    once("float vein=smoothstep(.39,.62,c);vec3 stone=mix(vec3(.40,.43,.39),vec3(.95,.93,.86),fleck);stone*=.73+.43*vein;",
         "float vein=smoothstep(.39,.62,c);float strata=sin((p.y-.20*p.x+.115*p.z)*23.+c*2.2);float seam=1.-smoothstep(.025,.18,abs(p.y-.20*p.x+.115*p.z-.15+b*.10));vec3 stone=mix(vec3(.34,.36,.32),vec3(.91,.88,.79),fleck);stone*= (.75+.35*vein+.10*strata)*(1.-.28*seam);")
    # Don't repeatedly request the high-poly near forest when the camera isn't there.
    # Keep the earlier LOD distance, prewarm and collision behavior unchanged.
    return html

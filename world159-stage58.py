from pathlib import Path
def stage58(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage58 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    anchor="function mergedGeometry47(records){"
    once(anchor,Path(__file__).with_name("world159-curve58.js").read_text()+anchor)
    once("const shapes=Object.entries(parts).map(([material,rs])=>({material,geometry:mergedGeometry47(rs)}));let radius=0;",
         "const shapes=Object.entries(parts).map(([material,rs])=>({material,geometry:material==='bark'?curveTreeBark58(records,type):mergedGeometry47(rs)}));let radius=0;")
    anchor="bedRock52.computeVertexNormals();}"
    once(anchor,anchor+"\n {const old=bedRock52;bedRock52=curveRock58(old);old.dispose();}")
    # The diagnostic captures the actual near tree and seabed geometry and exposes boot readiness.
    once("leafTriangles:geometry47.leaf.index.count/3};",
         "leafTriangles:geometry47.leaf.index.count/3,curveRockTriangles:bedRock52.index.count/3};")
    once("if(new URLSearchParams(location.search).has('verify55'))window.world159Verify55=()=>{",
         "window.world159Boot58=()=>({ready,collision:!!collision159,houseAttached:!!root.parent,world47:window.world47Debug?.report,boot:window.boot47?.state});\nif(new URLSearchParams(location.search).has('verify55'))window.world159Verify55=()=>{")
    return html

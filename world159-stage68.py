def stage68(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage68 camera input anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Reverse the current vertical drag direction only. Keep yaw, zoom,
    # sensitivity, pitch clamps and camera smoothing unchanged.
    once("dx=e.clientX-mx,dy=my-e.clientY;",
         "dx=e.clientX-mx,dy=e.clientY-my;")
    once("orbitPitch+(e.clientY-ap159.drag.y)*.005",
         "orbitPitch-(e.clientY-ap159.drag.y)*.005")
    return html

from pathlib import Path
def stage66(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage66 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    anchor="function createResidenceCollision159(T,root,house){"
    once(anchor,Path(__file__).with_name("world159-static66.js").read_text()+"\n"+anchor)
    once('if(lift145.parts.length!==3)throw Error(\'Hリフトの実メッシュを取得できませんでした\');',
         'if(lift145.parts.length!==3)throw Error(\'Hリフトの実メッシュを取得できませんでした\');batchHouse66(gltf.scene);')
    once("renderer.render=function(s,c){if(s===scene&&ready&&c===camera)updateGrass56(c);return renderBeforeGrass56(s,c);};",
         """renderer.render=function(s,c){
 if(s===scene&&ready&&c===camera)updateGrass56(c);
 const replace=s===scene&&s.background===airSky52&&sceneTime63==='day';
 if(!replace)return renderBeforeGrass56(s,c);
 const background=s.background;s.background=daytimeSky66();
 try{return renderBeforeGrass56(s,c);}finally{s.background=background;}
};""")
    once("forestDensity:forestDensity63,leafVertexAttributes:",
         "houseBatch:houseBatch66,daySky:!!sky66,forestDensity:forestDensity63,leafVertexAttributes:")
    return html

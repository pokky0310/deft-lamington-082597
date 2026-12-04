def stage44(html):
    old=b"$('closeSettings38').onclick=()=>{settingsVisible=false;applySettingsVisibility();clearInput41();};"
    assert html.count(old)==1,("Stage44 settings anchor",html.count(old))
    addition=r"""
// Stage44: optional landscape host keeps the game viewport landscape under portrait OS lock.
(()=>{
 const section=document.getElementById('qualityQuick38');
 const row=document.createElement('div');row.style.cssText='display:flex;gap:6px;flex-wrap:wrap';
 const lock=document.createElement('button'),flip=document.createElement('button');
 lock.type=flip.type='button';lock.style.flex='1';flip.style.flex='1';flip.textContent='横向き反転';
 function host(){try{return parent!==window?parent.worldLandscape44:null;}catch{return null;}}
 function refresh(){const h=host();lock.textContent=h?(h.state().locked?'横画面固定：ON':'横画面固定：OFF'):'横画面固定で起動';flip.hidden=!h;}
 lock.onclick=()=>{clearInput41();const h=host();if(h){h.toggle();refresh();}else{location.href=new URL('world159-landscape.html',location.href).href;}};
 flip.onclick=()=>{clearInput41();host()?.flip();refresh();};
 row.append(lock,flip);section.append(row);refresh();
})();
"""
    return html.replace(old,old+addition.encode('utf-8'),1)

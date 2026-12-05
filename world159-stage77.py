def stage77(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage77 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    once("</head>",r"""<style>
html.settingsModal77,html.settingsModal77 body{touch-action:auto!important}
html.settingsModal77 #settingsModal77{touch-action:pan-y!important}
#settingsModal77{position:fixed!important;inset:0!important;margin:0!important;padding:0!important;border:0!important;width:100vw!important;height:100dvh!important;max-width:none!important;max-height:none!important;background:#0d171bd9!important;color:white!important;overflow:hidden!important;box-sizing:border-box!important;pointer-events:auto!important}
#settingsModal77:not([open]){display:none!important}
#settingsModal77[open]{display:flex!important;justify-content:center;align-items:center}
#settingsModal77::backdrop{background:#0005}
#settingsModal77 #settings:not(.hidden){position:relative!important;inset:auto!important;margin:0!important;transform:none!important;opacity:1!important;width:min(560px,calc(100vw - 24px))!important;max-width:none!important;height:calc(100dvh - 24px)!important;max-height:none!important;box-sizing:border-box!important;display:block!important;overflow-x:hidden!important;overflow-y:auto!important;overscroll-behavior:contain!important;-webkit-overflow-scrolling:touch;touch-action:pan-y!important;pointer-events:auto!important;padding:14px!important;background:#172b2e!important;color:#f5fafb!important}
#settingsModal77 #settings *{pointer-events:auto!important;touch-action:pan-y}
#settingsModal77 #settings :is(button,select,input[type=checkbox],input[type=radio]){touch-action:manipulation!important;min-height:44px}
#settingsModal77 #settings input[type=range]{touch-action:pan-x!important;min-height:44px}
#settingsModal77 #settings .panelHandle45{display:none!important}
#settingsModal77 #qualityQuick38{top:0!important;position:sticky!important;z-index:10!important}
html.settingsModal77 :is(#apView159,#viewTouch,#move,#mobile,#stanceActions42,#apQuick159,#apLiftPanel159){pointer-events:none!important}
</style></head>""")
    # The original settings controls keep their existing IDs, listeners and stored values.
    # Move the actual node, not a clone. Restore it when the modal closes.
    once("apSettingsDock38.onclick=openSettings76;",r"""apSettingsDock38.onclick=openSettings76;
 const panel77=$('settings'),placeholder77=document.createComment('settings original position'),modal77=document.createElement('dialog');
 panel77.before(placeholder77);modal77.id='settingsModal77';modal77.setAttribute('aria-label','ゲーム設定');document.body.append(modal77);
 const layout77=document.getElementById('layout43');
 let syncing77=false;
 function syncSettings77(){
  if(syncing77)return;syncing77=true;
  try{
   const shown=!panel77.classList.contains('hidden'),editing=!!layout77&&!layout77.hidden,want=shown&&!editing;
   if(want){
    if(panel77.parentNode!==modal77)modal77.append(panel77);
    document.documentElement.classList.add('settingsModal77');
    if(!modal77.open){if(typeof modal77.showModal==='function')modal77.showModal();else modal77.setAttribute('open','');}
   }else{
    if(modal77.open){if(typeof modal77.close==='function')modal77.close();else modal77.removeAttribute('open');}
    if(panel77.parentNode===modal77)placeholder77.after(panel77);
    document.documentElement.classList.remove('settingsModal77');
   }
  }finally{syncing77=false;}
 }
 const settingsObserver77=new MutationObserver(syncSettings77);
 settingsObserver77.observe(panel77,{attributes:true,attributeFilter:['class']});
 if(layout77)settingsObserver77.observe(layout77,{attributes:true,attributeFilter:['hidden']});
 modal77.addEventListener('cancel',e=>{e.preventDefault();settingsVisible=false;applySettingsVisibility();clearInput41();syncSettings77();});
 // Stop bubbling into gameplay handlers without cancelling native control or scroll defaults.
 for(const name of ['pointerdown','pointermove','pointerup','pointercancel','touchstart','touchmove','touchend','touchcancel','click','wheel','mousedown','mousemove','mouseup'])modal77.addEventListener(name,e=>e.stopPropagation(),{passive:true});
 syncSettings77();
""")
    # Opening/closing functions synchronize immediately, including within real QA probes.
    once("hudVisible=true;settingsVisible=true;applySettingsVisibility();clearInput41();}",
         "hudVisible=true;settingsVisible=true;applySettingsVisibility();clearInput41();syncSettings77();}")
    once("$('closeSettings38').onclick=()=>{settingsVisible=false;applySettingsVisibility();clearInput41();};",
         "$('closeSettings38').onclick=()=>{settingsVisible=false;applySettingsVisibility();clearInput41();queueMicrotask(()=>document.getElementById('settingsModal77')?.close?.());};")
    # During the inherited synchronous QA, allow the observer to remain asynchronous;
    # the new CDP test independently exercises the full dialog and native scroll.
    return html

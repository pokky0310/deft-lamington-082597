def stage76(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage76 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Independent top-layer button; do not inherit gesture/canvas or custom-HUD stacking.
    once("</head>", """<style>
#apSettingsDock38:not([hidden]){position:fixed!important;top:max(8px,env(safe-area-inset-top))!important;right:max(8px,env(safe-area-inset-right))!important;left:auto!important;bottom:auto!important;transform:none!important;z-index:8999!important;opacity:1!important;pointer-events:auto!important;touch-action:manipulation!important;min-height:48px!important;min-width:84px!important}
html:has(#settings:not(.hidden)) #apSettingsDock38{display:none!important}
html:has(#layout43:not([hidden])) #apSettingsDock38{display:none!important}
</style></head>""")
    once("apSettingsDock38.onclick=()=>{if(!smart33.hidden)smartClose33();if(ap159.terminalOpen)apCloseTerminal159();hudVisible=true;toggleSettings();clearInput41();};",
         """function openSettings76(e){e?.stopPropagation();if(!smart33.hidden)smartClose33();if(ap159.terminalOpen)apCloseTerminal159();hudVisible=true;settingsVisible=true;applySettingsVisibility();clearInput41();}
 apSettingsDock38.addEventListener('pointerdown',e=>e.stopPropagation());
 apSettingsDock38.addEventListener('pointerup',e=>e.stopPropagation());
 apSettingsDock38.onclick=openSettings76;
 """)
    return html

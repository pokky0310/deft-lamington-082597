def stage78(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage78 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # A single scroll surface. Only the small close toolbar stays outside it.
    once("</head>",r"""<style>
#settingsModal77[open]{flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:0!important;padding:8px 12px!important;box-sizing:border-box!important}
#settingsToolbar78{width:min(560px,100%)!important;flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:10px;box-sizing:border-box;padding:4px 10px;border:1px solid #63887c;border-radius:10px 10px 0 0;background:#213530;color:#fff;touch-action:pan-y}
#settingsToolbar78 strong{font:600 15px system-ui}
#settingsToolbar78 #closeSettings38{position:static!important;transform:none!important;width:auto!important;min-height:44px!important;min-width:88px!important;margin:0!important;pointer-events:auto!important;touch-action:manipulation!important}
#settingsModal77 #settings:not(.hidden){height:auto!important;min-height:0!important;flex:1 1 0!important;width:min(560px,100%)!important;border-radius:0 0 10px 10px!important;overflow-y:auto!important}
#qualityQuick38,#settingsModal77 #qualityQuick38{position:static!important;inset:auto!important;z-index:auto!important;transform:none!important;overflow:visible!important;max-height:none!important;touch-action:pan-y!important}
#settingsModal77 #qualityQuick38 > *{position:static!important;inset:auto!important;transform:none!important}
#settingsModal77 #settings{scroll-padding:8px;scrollbar-gutter:stable}
</style></head>""")
    once(" const layout77=document.getElementById('layout43');",
         """ const close78=$('closeSettings38'),closeHome78=document.createComment('close settings original position'),toolbar78=document.createElement('header');
 close78.before(closeHome78);toolbar78.id='settingsToolbar78';toolbar78.innerHTML='<strong>ゲーム設定</strong>';modal77.prepend(toolbar78);
 const layout77=document.getElementById('layout43');""")
    once("if(want){\n    if(panel77.parentNode!==modal77)modal77.append(panel77);",
         "if(want){\n    if(close78.parentNode!==toolbar78)toolbar78.append(close78);\n    if(panel77.parentNode!==modal77){modal77.append(panel77);panel77.scrollTop=0;}")
    once("if(panel77.parentNode===modal77)placeholder77.after(panel77);",
         "if(panel77.parentNode===modal77)placeholder77.after(panel77);\n    if(close78.parentNode===toolbar78)closeHome78.after(close78);")
    return html

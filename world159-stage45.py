def stage45(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage45 anchor",old[:100],html.count(old))
        html=html.replace(old,new,1)

    # Extend Stage43's existing persistent layout profiles without changing their key.
    once("map:{name:'ミニマップ',selector:'#miniMap59',x:.12,y:.18,size:90,group:true}",
         """map:{name:'ミニマップ',selector:'#miniMap59',x:.12,y:.18,size:90,group:true},
  settingsButton:{name:'設定ボタン',selector:'#apSettingsDock38',x:.88,y:.12,size:76,group:true},
  settingsPanel:{name:'設定パネル',selector:'#settings',x:.76,y:.50,size:132,group:true,panel:true},
  garagePanel:{name:'カスタマイズ',selector:'#garageControls56',x:.76,y:.50,size:132,group:true,panel:true},
  parkingPanel:{name:'駐車端末',selector:'#autoPark159',x:.50,y:.54,size:132,group:true,panel:true},
  liftPanel:{name:'昇降機',selector:'#apLiftPanel159',x:.76,y:.54,size:110,group:true,panel:true},
  homePanel:{name:'住宅操作',selector:'#smart33',x:.50,y:.50,size:132,group:true,panel:true}""")
    once("const keys={walk:['move','jump','crouch','prone','quick','bottom','map'],drive:['move','quick','bottom','map']};",
         """const shared45=['settingsButton','settingsPanel','garagePanel','parkingPanel','liftPanel','homePanel'];
 const keys={walk:['move','jump','crouch','prone','quick','bottom','map',...shared45],drive:['move','quick','bottom','map',...shared45]};""")
    once("設定ボタンは固定。ミニマップと操作メニューは表示中のみ反映されます。",
         "設定ボタンも移動可能。専用パネルは実際に開いた状態で上部の持ち手をドラッグできます。")
    # Keep the settings access independent of the original HUD; existing settings remain a fallback.
    once("apSettingsDock38.hidden=!on;if(!on)", "apSettingsDock38.hidden=!(on||ready);if(!on)")
    once(" #layout43 .save43{", """ #apSettingsDock38:not([hidden]){display:block!important}
 body:has(#garageUi56:not([hidden])) #apSettingsDock38{display:none!important}
 #apSettingsDock38.hudCustom43{position:fixed!important;left:var(--hudX43)!important;top:var(--hudY43)!important;right:auto!important;bottom:auto!important;transform:translate(-50%,-50%) scale(var(--hudScale43,1))!important;min-width:44px!important;min-height:44px!important}
 .panelHandle45{display:block;box-sizing:border-box;width:100%;min-height:30px;padding:6px;margin:0 0 8px;border:1px solid #73968c;border-radius:7px;background:#263c37;color:#cfe8dc;text-align:center;cursor:grab;touch-action:none;user-select:none;font:600 11px system-ui}
 .panelHandle45:active{cursor:grabbing;background:#45675b}
 #garageUi56 #garageControls56.hudCustom43,html #ui #settings.hudCustom43,html.autoParking159 #ui #settings.hudCustom43:not(.hidden),html #autoPark159.hudCustom43,html #autoPark159.apLayoutEdit159.hudCustom43,html #apLiftPanel159.hudCustom43,html #smart33.hudCustom43{position:fixed!important;left:var(--hudX43)!important;top:var(--hudY43)!important;right:auto!important;bottom:auto!important;transform:translate(-50%,-50%) scale(var(--hudScale43,1))!important;transform-origin:center!important;max-width:calc((100vw - 28px)/var(--hudScale43,1))!important;max-height:calc((100dvh - 28px)/var(--hudScale43,1))!important;box-sizing:border-box;overflow:auto;opacity:var(--hudOpacity43,1)!important}
 #garageUi56 #garageControls56.hudCustom43{height:auto!important;min-height:0!important}
 #garageUi56:has(#garageControls56.hudCustom43) #garageSurface56{inset:0!important}
 #autoPark159.apLayoutEdit159 > .panelHandle45:not(#apFavPanel159){display:block!important}
 #garageUi56 #garageControls56.hudCustom43 #garageExit56{position:sticky!important;bottom:0!important;right:auto!important;width:100%!important}
 #layout43 .save43{""")
    # Avoid hidden-node size guesses on panels and re-clamp when the panel opens/resizes.
    once("const d=valid(p[k],k);e.classList.add('hudCustom43');",
         """const d=valid(p[k],k);e.classList.add('hudCustom43');
   if(s.panel){e.style.setProperty('--hudScale43',String(d.scale));}
""")
    once("const w=e.offsetWidth||s.size,h=e.offsetHeight||s.size,margin=8;",
         "const w=e.offsetWidth||s.size,h=e.offsetHeight||s.size,margin=k==='settingsButton'?Math.min(24,innerHeight*.06):12;")
    # Direct drag on a dedicated header. Preserve content, existing button listeners and scroll behavior.
    once(" function draftProfile(){return profile(modeSel.value,oriSel.value);}",
         """ const attached45=new WeakSet();let panelDrag45=null,queued45=false;
 function positionPanel45(e,k,x,y){
  const d=valid(profiles[profile()]?.[k],k),s=d.scale,w=e.offsetWidth*s,h=e.offsetHeight*s;
  const pad=12,cx=clamp(x,Math.min(innerWidth/2,w/2+pad),Math.max(innerWidth/2,innerWidth-w/2-pad)),cy=clamp(y,Math.min(innerHeight/2,h/2+pad),Math.max(innerHeight/2,innerHeight-h/2-pad));
  d.x=cx/innerWidth;d.y=cy/innerHeight;
  const p=profiles[profile()]||(profiles[profile()]={});p[k]=d;
  e.classList.add('hudCustom43');e.style.setProperty('--hudX43',cx+'px');e.style.setProperty('--hudY43',cy+'px');e.style.setProperty('--hudScale43',String(s));e.style.setProperty('--hudOpacity43',String(d.opacity));
 }
 const panelResize45=typeof ResizeObserver==='function'?new ResizeObserver(entries=>{
  for(const {target:e} of entries){const k=e.dataset.panelKey45,d=profiles[profile()]?.[k];if(d&&e.offsetWidth&&e.offsetHeight&&panelDrag45?.e!==e)positionPanel45(e,k,d.x*innerWidth,d.y*innerHeight);}
 }):null;
 function attachPanels45(){
  for(const [k,s] of Object.entries(spec)){
   if(!s.panel)continue;const e=document.querySelector(s.selector);if(!e)continue;
   if(!attached45.has(e)){attached45.add(e);e.dataset.panelKey45=k;panelResize45?.observe(e);}
   if(e.querySelector(':scope > .panelHandle45'))continue;
   const h=document.createElement('div');h.className='panelHandle45';h.textContent='⋮⋮  '+s.name+'  ·  ドラッグ移動';h.setAttribute('aria-label',s.name+'の位置を移動');e.prepend(h);
   h.addEventListener('pointerdown',ev=>{
    if(panelDrag45||ev.button!==0)return;ev.preventDefault();ev.stopPropagation();clearInput41();
    const r=e.getBoundingClientRect();panelDrag45={id:ev.pointerId,e,k,dx:ev.clientX-r.left-r.width/2,dy:ev.clientY-r.top-r.height/2,moved:false};h.setPointerCapture(ev.pointerId);
   });
   h.addEventListener('pointermove',ev=>{const d=panelDrag45;if(d?.id!==ev.pointerId||d.e!==e)return;ev.preventDefault();ev.stopPropagation();positionPanel45(e,k,ev.clientX-d.dx,ev.clientY-d.dy);d.moved=true;});
   const end=ev=>{if(panelDrag45?.id!==ev.pointerId||panelDrag45.e!==e)return;ev.stopPropagation();const moved=panelDrag45.moved;panelDrag45=null;if(moved)save();};
   for(const type of ['pointerup','pointercancel','lostpointercapture'])h.addEventListener(type,end);
  }
 }
 function queuePanels45(){if(queued45)return;queued45=true;requestAnimationFrame(()=>{queued45=false;attachPanels45();});}
 new MutationObserver(records=>{if(records.some(r=>Array.from(r.addedNodes).some(n=>n.nodeType===1&&!n.classList.contains('panelHandle45')&&(n.id==='smart33'||n.id==='autoPark159'||n.id==='apLiftPanel159'||n.id==='garageControls56'||n.parentElement?.id==='smart33'||n.querySelector?.('#smart33,#autoPark159,#apLiftPanel159,#garageControls56')))))queuePanels45();}).observe(document.body,{childList:true,subtree:true});
 attachPanels45();
 function draftProfile(){return profile(modeSel.value,oriSel.value);}""")
    # Extra controls are selectable from a compact list, keeping the miniature screen uncluttered.
    once('<p id="layoutSelected43" style="margin:4px 0;font-weight:700">移動スティック</p>',
         '<p id="layoutSelected43" style="margin:4px 0;font-weight:700">移動スティック</p><select id="layoutPick45" aria-label="編集対象"></select>')
    once("function choose(k){selected=k;const d=draft[k]||valid(null,k);",
         "function choose(k){selected=k;el('layoutPick45').value=k;const d=draft[k]||valid(null,k);")
    once("for(const k of keys[modeSel.value]){const s=spec[k],d=draft[k]||valid(null,k),b=document.createElement('button');",
         """const pick=el('layoutPick45');pick.replaceChildren();for(const k of keys[modeSel.value]){const o=document.createElement('option');o.value=k;o.textContent=spec[k].name;pick.append(o);}
  for(const k of keys[modeSel.value].filter(k=>!spec[k].panel||k===selected)){const s=spec[k],d=draft[k]||valid(null,k),b=document.createElement('button');""")
    once("modeSel.onchange=oriSel.onchange=loadDraft;",
         "modeSel.onchange=oriSel.onchange=loadDraft;el('layoutPick45').onchange=e=>{selected=e.target.value;render();};")
    once("n.id==='stanceActions42'||n.id==='apQuick159'||n.id==='miniMap59'",
         "n.id==='stanceActions42'||n.id==='apQuick159'||n.id==='miniMap59'||n.id==='apSettingsDock38'||n.id==='autoPark159'||n.id==='apLiftPanel159'||n.id==='smart33'")
    return html

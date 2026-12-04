def stage43(html):
    old=b"$('closeSettings38').onclick=()=>{settingsVisible=false;applySettingsVisibility();clearInput41();};"
    assert html.count(old)==1,("Stage43 settings anchor",html.count(old))
    addition=r"""
// Stage43: HUD layout editor; positions are normalized to the current viewport.
(()=>{
 const key='world159-hud-layout43-v1',clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
 let profiles={};try{const p=JSON.parse(localStorage.getItem(key)||'{}');if(p&&typeof p==='object'&&!Array.isArray(p))profiles=p;}catch{}
 const spec={
  move:{name:'移動スティック',selector:'#move',x:.14,y:.76,size:82},
  jump:{name:'跳ぶ',selector:'#stanceActions42 [data-action42="jump"]',x:.89,y:.48,size:48},
  crouch:{name:'しゃがむ',selector:'#stanceActions42 [data-action42="crouch"]',x:.80,y:.65,size:48},
  prone:{name:'伏せる',selector:'#stanceActions42 [data-action42="prone"]',x:.91,y:.65,size:48},
  quick:{name:'乗降・操作',selector:'#apQuick159',x:.76,y:.88,size:90,group:true},
  bottom:{name:'操作メニュー',selector:'#bottom',x:.50,y:.90,size:110,group:true},
  map:{name:'ミニマップ',selector:'#miniMap59',x:.12,y:.18,size:90,group:true}
 };
 const keys={walk:['move','jump','crouch','prone','quick','bottom','map'],drive:['move','quick','bottom','map']};
 const orientation=()=>innerWidth>=innerHeight?'landscape':'portrait';
 const mode=()=>document.documentElement.classList.contains('walking159')?'walk':'drive';
 const profile=(m=mode(),o=orientation())=>m+'-'+o;
 const valid=(d,k)=>{const s=spec[k];return {x:clamp(Number.isFinite(d?.x)?d.x:s.x,.04,.96),y:clamp(Number.isFinite(d?.y)?d.y:s.y,.06,.94),scale:clamp(Number.isFinite(d?.scale)?d.scale:1,.8,1.5),opacity:clamp(Number.isFinite(d?.opacity)?d.opacity:1,.35,1)};};
 const save=()=>{try{localStorage.setItem(key,JSON.stringify(profiles));return true;}catch{return false;}};
 const style=document.createElement('style');style.textContent=`
 #layoutOpen43{width:100%;min-height:44px;margin:5px 0;touch-action:manipulation}
 #layout43[hidden]{display:none!important}
 #layout43{position:fixed;inset:0;z-index:300;display:grid;place-items:center;background:#071316c9;padding:8px;box-sizing:border-box;touch-action:none;color:#f3f8f5;font:13px system-ui;pointer-events:auto}
 #layout43 .sheet43{width:min(660px,100%);max-height:calc(100dvh - 16px);overflow:auto;overscroll-behavior:contain;touch-action:pan-y;padding:12px;box-sizing:border-box;border:1px solid #759b91;border-radius:14px;background:#192b2bf7;display:grid;gap:9px}
 #layout43 button,#layout43 select{min-height:38px;padding:6px 9px;border:1px solid #62877d;border-radius:7px;background:#2c4640;color:#f3f8f5;touch-action:manipulation;font:inherit}
 #layout43 .row43{display:flex;gap:7px;align-items:center;flex-wrap:wrap}#layout43 .row43 strong{flex:1}
 #layoutBoard43{position:relative;width:100%;aspect-ratio:2.05;max-height:42dvh;min-height:110px;overflow:hidden;background:linear-gradient(155deg,#3d5553,#192c2d);border:1px solid #78918b;border-radius:10px;touch-action:none;box-sizing:border-box}
 #layoutBoard43.portrait43{aspect-ratio:.58;width:auto;height:min(40dvh,310px);max-width:100%;justify-self:center}
 #layoutBoard43:before{content:'GAME VIEW';position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);font-size:10px;letter-spacing:.2em;color:#b4c7c04d;pointer-events:none}
 #layoutBoard43 .tile43{position:absolute;transform:translate(-50%,-50%);min-width:0;min-height:0;border-radius:50%;padding:3px;display:grid;place-items:center;line-height:1.1;font-size:10px;touch-action:none;cursor:grab;box-sizing:border-box;white-space:normal}
 #layoutBoard43 .tile43.group43{border-radius:8px}#layoutBoard43 .tile43.selected43{outline:2px solid #c2f6dc;outline-offset:2px;background:#407263}
 #layout43 label{display:grid;grid-template-columns:83px 1fr 46px;gap:6px;align-items:center}#layout43 input[type=range]{width:100%;touch-action:pan-x;accent-color:#9bd9bd}
 #layout43 .save43{background:#4a806d;font-weight:700;flex:1}#layout43 small{color:#bcd0c7}
 .hudCustom43{position:fixed!important;left:var(--hudX43)!important;top:var(--hudY43)!important;right:auto!important;bottom:auto!important;margin:0!important;transform:translate(-50%,-50%) scale(var(--hudScale43,1))!important;transform-origin:center!important;opacity:var(--hudOpacity43,1)!important}
 #stanceActions42 .hudCustom43{z-index:134;min-width:44px!important;min-height:44px!important}
 html.walking159.touch42 #mobile #move.hudCustom43:not(.walkHeld30){position:fixed!important;left:var(--hudX43)!important;top:var(--hudY43)!important;right:auto!important;bottom:auto!important;transform:translate(-50%,-50%) scale(var(--hudScale43,1))!important}
 html.walking159.touch42 #mobile #move.hudCustom43.walkHeld30{left:var(--stickX30)!important;top:var(--stickY30)!important;transform:translate(-50%,-50%) scale(var(--hudScale43,1))!important}
 html.walking159.touch42 #mobile #walkTouch30.hudZone43{position:fixed!important;left:var(--hudX43)!important;top:var(--hudY43)!important;bottom:auto!important;right:auto!important;width:var(--hudZoneSize43,150px)!important;height:var(--hudZoneSize43,150px)!important;transform:translate(-50%,-50%)!important}
 @media(orientation:landscape) and (max-height:520px){#layout43 .sheet43{grid-template-columns:1.25fr 1fr;gap:7px}#layout43 .head43,#layout43 .footer43{grid-column:1/-1}#layoutBoard43{max-height:50dvh}#layout43 .controls43{display:grid;align-content:start;gap:8px}}
 `;document.head.append(style);
 const openButton=document.createElement('button');openButton.type='button';openButton.id='layoutOpen43';openButton.textContent='操作レイアウト編集';document.getElementById('qualityQuick38').append(openButton);
 const overlay=document.createElement('section');overlay.id='layout43';overlay.hidden=true;overlay.setAttribute('role','dialog');overlay.setAttribute('aria-modal','true');overlay.setAttribute('aria-label','操作レイアウト編集');
 overlay.innerHTML='<div class="sheet43"><div class="row43 head43"><strong>操作レイアウト</strong><select id="layoutMode43" aria-label="操作モード"><option value="walk">徒歩</option><option value="drive">運転</option></select><select id="layoutOrientation43" aria-label="画面の向き"><option value="landscape">横画面</option><option value="portrait">縦画面</option></select><button id="layoutCancel43" type="button">閉じる</button></div><div id="layoutBoard43"></div><div class="controls43"><small>ボタンをドラッグして配置。タップで選択。</small><p id="layoutSelected43" style="margin:4px 0;font-weight:700">移動スティック</p><label>大きさ<input id="layoutScale43" type="range" min="80" max="150" step="5"><span id="layoutScaleValue43"></span></label><label>透明度<input id="layoutOpacity43" type="range" min="35" max="100" step="5"><span id="layoutOpacityValue43"></span></label><small>設定ボタンは固定。ミニマップと操作メニューは表示中のみ反映されます。</small></div><div class="row43 footer43"><button id="layoutReset43" type="button">初期配置</button><button id="layoutSave43" class="save43" type="button">保存して適用</button></div></div>';
 document.body.append(overlay);
 const el=id=>document.getElementById(id),board=el('layoutBoard43'),modeSel=el('layoutMode43'),oriSel=el('layoutOrientation43'),size=el('layoutScale43'),opacity=el('layoutOpacity43');
 let draft={},selected='move',drag=null,dirty=false,reset=false;
 const clearElement=e=>{if(!e)return;e.classList.remove('hudCustom43','hudZone43');for(const k of ['--hudX43','--hudY43','--hudScale43','--hudOpacity43','--hudZoneSize43'])e.style.removeProperty(k);};
 function apply(){
  const m=mode(),p=profiles[profile(m)]||{};
  for(const [k,s] of Object.entries(spec)){
   const e=document.querySelector(s.selector);if(!e)continue;clearElement(e);
   if(!keys[m].includes(k)||!p[k])continue;
   const d=valid(p[k],k);e.classList.add('hudCustom43');
   const w=e.offsetWidth||s.size,h=e.offsetHeight||s.size,margin=8;
   const xx=clamp(d.x*innerWidth,Math.min(innerWidth/2,w*d.scale/2+margin),Math.max(innerWidth/2,innerWidth-w*d.scale/2-margin)),yy=clamp(d.y*innerHeight,Math.min(innerHeight/2,h*d.scale/2+margin),Math.max(innerHeight/2,innerHeight-h*d.scale/2-margin));
   e.style.setProperty('--hudX43',xx+'px');e.style.setProperty('--hudY43',yy+'px');e.style.setProperty('--hudScale43',String(d.scale));e.style.setProperty('--hudOpacity43',String(d.opacity));
  }
  const zone=el('walkTouch30');clearElement(zone);
  if(m==='walk'&&p.move&&zone){const e=el('move');zone.classList.add('hudZone43');zone.style.setProperty('--hudX43',e.style.getPropertyValue('--hudX43'));zone.style.setProperty('--hudY43',e.style.getPropertyValue('--hudY43'));zone.style.setProperty('--hudZoneSize43',Math.round(155*valid(p.move,'move').scale)+'px');}
 }
 function draftProfile(){return profile(modeSel.value,oriSel.value);}
 function choose(k){selected=k;const d=draft[k]||valid(null,k);el('layoutSelected43').textContent=spec[k].name;size.value=Math.round(d.scale*100);opacity.value=Math.round(d.opacity*100);el('layoutScaleValue43').textContent=size.value+'%';el('layoutOpacityValue43').textContent=opacity.value+'%';for(const b of board.children)b.classList.toggle('selected43',b.dataset.key===k);}
 function render(){
  board.classList.toggle('portrait43',oriSel.value==='portrait');board.replaceChildren();
  for(const k of keys[modeSel.value]){const s=spec[k],d=draft[k]||valid(null,k),b=document.createElement('button');b.type='button';b.className='tile43'+(s.group?' group43':'');b.dataset.key=k;b.textContent=s.name;b.style.left=d.x*100+'%';b.style.top=d.y*100+'%';b.style.width=Math.max(27,s.size*.62*d.scale)+'px';b.style.height=Math.max(27,(s.group?36:s.size*.62)*d.scale)+'px';b.style.opacity=d.opacity;
   b.addEventListener('pointerdown',e=>{e.preventDefault();choose(k);drag={id:e.pointerId,k};b.setPointerCapture(e.pointerId);});
   b.addEventListener('pointermove',e=>{if(drag?.id!==e.pointerId||drag.k!==k)return;const r=board.getBoundingClientRect(),d0=valid(draft[k],k);const padX=Math.min(.45,b.offsetWidth/2/r.width),padY=Math.min(.45,b.offsetHeight/2/r.height);d0.x=clamp((e.clientX-r.left)/r.width,padX,1-padX);d0.y=clamp((e.clientY-r.top)/r.height,padY,1-padY);draft[k]=d0;b.style.left=d0.x*100+'%';b.style.top=d0.y*100+'%';dirty=true;reset=false;});
   for(const ev of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(ev,()=>{drag=null;});b.addEventListener('click',()=>choose(k));board.append(b);
  }choose(keys[modeSel.value].includes(selected)?selected:'move');
 }
 function loadDraft(){draft=JSON.parse(JSON.stringify(profiles[draftProfile()]||{}));dirty=false;reset=false;selected='move';render();}
 function close(){overlay.hidden=true;drag=null;clearInput41();}
 openButton.onclick=()=>{clearInput41();modeSel.value=mode();oriSel.value=orientation();overlay.hidden=false;loadDraft();};
 modeSel.onchange=oriSel.onchange=loadDraft;
 size.oninput=opacity.oninput=()=>{const d=valid(draft[selected],selected);d.scale=Number(size.value)/100;d.opacity=Number(opacity.value)/100;draft[selected]=d;dirty=true;reset=false;render();};
 el('layoutCancel43').onclick=close;
 el('layoutReset43').onclick=()=>{draft={};dirty=true;reset=true;render();};
 el('layoutSave43').onclick=()=>{if(dirty){if(reset)delete profiles[draftProfile()];else profiles[draftProfile()]=draft;}const persisted=save();apply();close();toast(persisted?'レイアウトを保存しました':'レイアウトを適用しました（端末保存不可）');};
 overlay.addEventListener('pointerdown',e=>e.stopPropagation());overlay.addEventListener('pointermove',e=>e.stopPropagation());overlay.addEventListener('pointerup',e=>e.stopPropagation());
 window.addEventListener('keydown',e=>{if(overlay.hidden)return;if(e.code==='Escape'){close();e.preventDefault();}e.stopImmediatePropagation();},true);
 let last=profile();const refresh=()=>{const p=profile();if(p!==last){last=p;apply();}};
 new MutationObserver(refresh).observe(document.documentElement,{attributes:true,attributeFilter:['class']});
 window.addEventListener('resize',()=>{last=profile();apply();});window.addEventListener('orientationchange',()=>setTimeout(apply,150));
 // Some garage and avatar controls are created after the settings panel.
 const observer=new MutationObserver(records=>{if(records.some(r=>Array.from(r.addedNodes).some(n=>n.nodeType===1&&(n.id==='stanceActions42'||n.id==='apQuick159'||n.id==='miniMap59'||n.querySelector?.('#stanceActions42,#apQuick159,#miniMap59')))))apply();});
 observer.observe(document.body,{childList:true,subtree:true});
 apply();
})();
"""
    return html.replace(old,old+addition.encode('utf-8'),1)

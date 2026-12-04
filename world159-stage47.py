def stage47(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage47 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # One recognizable interaction icon, even if only one nearby action exists.
    once("homeMore31.textContent='他の操作';",r"""homeMore31.type='button';homeMore31.setAttribute('aria-label','近くでできる操作');homeMore31.innerHTML='<svg width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 13V5a1.5 1.5 0 0 1 3 0v6-7a1.5 1.5 0 0 1 3 0v7-5a1.5 1.5 0 0 1 3 0v6-2a1.5 1.5 0 0 1 3 0v5c0 4-2.5 7-6.5 7H13c-2.5 0-4-1.1-5.5-3L4 14.5a1.7 1.7 0 0 1 2.5-2.2L8 14z"/></svg><span id="homeMoreCount47"></span>';""")
    once("homeMore31.hidden=candidates.length<2;homeMore31.textContent='その他の動作 ('+candidates.length+')';homeActionButton29.hidden=!item;",
         """homeMore31.hidden=!item;const count47=String(candidates.length),counter47=homeMore31.querySelector('#homeMoreCount47');if(counter47.textContent!==count47)counter47.textContent=count47;homeActionButton29.hidden=true;""")
    once("if(!item||!ap159.atHouse||homeActionButton29.hidden)return false;",
         "if(!item||!ap159.atHouse||homeMore31.hidden)return false;")
    once(" #homeMore31,#homeAction29{pointer-events:auto!important;",
         """ #homeMore31{left:auto;right:max(72px,calc(env(safe-area-inset-right) + 70px));bottom:max(150px,calc(env(safe-area-inset-bottom) + 138px));transform:none;width:54px;height:54px;min-height:54px;box-sizing:border-box;border-radius:50%;display:grid;place-items:center;padding:0;background:#203b35ed;box-shadow:0 3px 10px #0005}
 #homeMore31:not(.hudCustom43){left:auto!important;right:max(72px,calc(env(safe-area-inset-right) + 70px))!important;bottom:max(150px,calc(env(safe-area-inset-bottom) + 138px))!important;transform:none!important;padding:0!important;border-radius:50%!important}
 #homeMore31.hudCustom43{padding:0!important;border-radius:50%!important}
 #homeMoreCount47{position:absolute;right:-3px;top:-3px;min-width:18px;height:18px;border-radius:10px;background:#cbe5d5;color:#20362e;font:700 10px/18px system-ui;text-align:center;pointer-events:none}
 #homeMore31,#homeAction29{pointer-events:auto!important;""")
    once("move:{name:'移動スティック',selector:'#move',x:.14,y:.76,size:82},",
         """move:{name:'移動スティック',selector:'#move',x:.14,y:.76,size:82},
  hand:{name:'手・設備操作',selector:'#homeMore31',x:.78,y:.40,size:54},""")
    once("walk:['move','jump','crouch','prone','quick','bottom','map',...shared45]",
         "walk:['move','jump','crouch','prone','hand','quick','bottom','map',...shared45]")
    once("n.id==='stanceActions42'||n.id==='apQuick159'||n.id==='miniMap59'",
         "n.id==='homeMore31'||n.id==='stanceActions42'||n.id==='apQuick159'||n.id==='miniMap59'")
    # Refresh proximity at 10 Hz instead of every render. A tap still forces immediate validation.
    once(" function homeActionUpdate29(){const actor=human119.actor();",
         """ let lastHomeScan47=-Infinity;
 function homeActionFrame47(){const now=performance.now();if(now-lastHomeScan47<100)return;lastHomeScan47=now;homeActionUpdate29();}
 function homeActionUpdate29(){const actor=human119.actor();""")
    once("secretFade36.style.opacity=String(Math.min(1,(1.6-transfer36)*3,transfer36*3));homeActionUpdate29();",
         "const fade47=String(Math.min(1,(1.6-transfer36)*3,transfer36*3));if(secretFade36.style.opacity!==fade47)secretFade36.style.opacity=fade47;homeActionFrame47();")
    once("for(const b of stanceButtons42.children){const a=b.dataset.action42,on=stance42===a;b.classList.toggle('active42',on);b.setAttribute('aria-pressed',String(on));b.textContent=a==='jump'?'跳ぶ':on?'立つ':a==='crouch'?'しゃがむ':'伏せる';}",
         """for(const b of stanceButtons42.children){const a=b.dataset.action42,on=stance42===a,pressed=String(on),label=a==='jump'?'跳ぶ':on?'立つ':a==='crouch'?'しゃがむ':'伏せる';if(b.getAttribute('aria-pressed')!==pressed){b.classList.toggle('active42',on);b.setAttribute('aria-pressed',pressed);}if(b.textContent!==label)b.textContent=label;}""")
    # Mobile adaptive framebuffer: no mesh/texture simplification, no changes to collision.
    once("$('closeSettings38').onclick=()=>{settingsVisible=false;applySettingsVisibility();clearInput41();};",r"""$('closeSettings38').onclick=()=>{settingsVisible=false;applySettingsVisibility();clearInput41();};
(()=>{
 const key='world159-stability47',mobile=touchDevice40;let enabled=mobile;
 try{const v=localStorage.getItem(key);if(v!==null)enabled=v==='1';}catch{}
 const nativeRatio=renderer.setPixelRatio.bind(renderer),nativeRender=renderer.render.bind(renderer),nativeSize=renderer.setSize.bind(renderer);
 let desired=renderer.getPixelRatio(),factor=1,last=0,frames=0,elapsed=0,slow=0,fast=0,contextLost=false,resizePending=false,restoredRatio=0;
 const diag={enabled,factor,renderFps:0,changes:0,contextLosses:0,bufferPixels:0};
 window.world159Stability47=()=>({...diag,actualRatio:renderer.getPixelRatio(),desiredRatio:desired});
 const status=document.createElement('small');status.textContent='安定化：計測中';
 const label=document.createElement('label'),toggle=document.createElement('input');toggle.type='checkbox';toggle.checked=enabled;label.append(toggle,document.createTextNode(' 自動安定化（描画解像度）'));
 document.getElementById('qualityQuick38').append(label,status);
 function capture(){try{return !!photos59.active;}catch{return false;}}
 function effective(){if(!enabled||capture())return desired;const pixels=Math.max(1,innerWidth*innerHeight),budget=mobile?2200000:5500000;return Math.min(desired,Math.max(Math.min(desired,.65),Math.min(desired*factor,Math.sqrt(budget/pixels))));}
 function applyRatio(){if(contextLost)return;const target=effective();if(Math.abs(renderer.getPixelRatio()-target)>.025){nativeRatio(target);diag.changes++;}diag.bufferPixels=renderer.domElement.width*renderer.domElement.height;}
 renderer.setPixelRatio=function(value){if(Number.isFinite(value)&&value>0)desired=value;return nativeRatio(effective());};
 renderer.setSize=function(w,h,updateStyle){const result=nativeSize(w,h,updateStyle);if(!resizePending){resizePending=true;requestAnimationFrame(()=>{resizePending=false;applyRatio();});}return result;};
 function resetSample(){last=0;frames=0;elapsed=0;slow=fast=0;}
 toggle.onchange=()=>{enabled=toggle.checked;factor=1;diag.enabled=enabled;diag.factor=factor;resetSample();try{localStorage.setItem(key,enabled?'1':'0');}catch{}applyRatio();status.textContent=enabled?'安定化：計測中':'安定化：OFF';};
 renderer.render=function(...args){
  if(contextLost)return;
  if(capture()){if(Math.abs(renderer.getPixelRatio()-desired)>.025)nativeRatio(desired);resetSample();restoredRatio=1;return nativeRender(...args);}
  if(restoredRatio){restoredRatio=0;applyRatio();}
  const now=performance.now(),delta=last?now-last:0;last=now;
  if(document.hidden||delta>800){resetSample();last=now;}
  else if(enabled&&delta>0){frames++;elapsed+=delta;if(elapsed>=2400){
   const fps=frames*1000/elapsed;diag.renderFps=Math.round(fps);frames=0;elapsed=0;
   if(fps<24){slow++;fast=0;}else if(fps>48){fast++;slow=0;}else slow=fast=0;
   if(slow>=2){factor=Math.max(.58,factor*.85);slow=0;applyRatio();}
   else if(fast>=5&&factor<1){factor=Math.min(1,factor+.08);fast=0;applyRatio();}
   diag.factor=factor;status.textContent='安定化：'+diag.renderFps+' fps / 解像度 '+Math.round(renderer.getPixelRatio()/Math.max(.01,desired)*100)+'%';
  }}
  return nativeRender(...args);
 };
 document.addEventListener('visibilitychange',resetSample);
 const lost=document.createElement('div');lost.hidden=true;lost.style.cssText='position:fixed;inset:0;z-index:1000;background:#10201ff5;color:#edf5f2;display:grid;place-content:center;text-align:center;padding:24px;gap:14px;font:14px system-ui';lost.innerHTML='<strong>描画メモリの復旧を試みています</strong><span>復旧しない場合は再起動してください。</span><button type="button" style="min-height:44px">ゲームを再起動</button>';lost.style.display='none';lost.querySelector('button').onclick=()=>location.reload();document.body.append(lost);
 renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();contextLost=true;diag.contextLosses++;lost.hidden=false;lost.style.display='grid';resetSample();});
 renderer.domElement.addEventListener('webglcontextrestored',()=>{contextLost=false;factor=enabled?Math.min(factor,.7):1;diag.factor=factor;lost.hidden=true;lost.style.display='none';resetSample();requestAnimationFrame(applyRatio);});
 applyRatio();
})();""")
    return html

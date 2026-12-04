def stage46(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage46 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Replace the opaque "next action" cycle with a direct, stable list of nearby actions.
    once("homeMore31.onclick=()=>{const h=homeAction29,i=h.nearby.indexOf(h.near);h.chosen=h.nearby[(i+1)%h.nearby.length]?.name;homeActionUpdate29();};",r"""const homeMoreMenu46=document.createElement('section');homeMoreMenu46.id='homeMoreMenu46';homeMoreMenu46.hidden=true;homeMoreMenu46.setAttribute('role','dialog');homeMoreMenu46.setAttribute('aria-modal','true');homeMoreMenu46.setAttribute('aria-label','近くでできる操作');
 homeMoreMenu46.innerHTML='<div class="homeMoreSheet46"><div class="homeMoreHead46"><strong>近くでできる操作</strong><button type="button" id="homeMoreClose46">閉じる ×</button></div><small>操作したい設備を選んでください</small><div id="homeMoreList46"></div></div>';
 document.body.append(homeMoreMenu46);
 const homeMoreStyle46=document.createElement('style');homeMoreStyle46.textContent=`
 #homeMore31,#homeAction29{pointer-events:auto!important;z-index:174!important;touch-action:manipulation!important}
 #homeMoreMenu46[hidden]{display:none!important}
 #homeMoreMenu46{position:fixed;inset:0;z-index:250;background:#0006;display:grid;place-items:center;padding:12px;box-sizing:border-box;pointer-events:auto;touch-action:pan-y;color:#f0f6f3;font:14px system-ui}
 #homeMoreMenu46 .homeMoreSheet46{width:min(430px,100%);max-height:calc(100dvh - 32px);overflow:auto;overscroll-behavior:contain;touch-action:pan-y;background:#1c2e2cf7;border:1px solid #8aa99f;border-radius:14px;padding:13px;box-sizing:border-box;display:grid;gap:9px}
 #homeMoreMenu46 .homeMoreHead46{display:flex;justify-content:space-between;align-items:center;gap:10px}#homeMoreMenu46 small{color:#b9d1c7}
 #homeMoreMenu46 button{min-height:44px;border:1px solid #658c80;border-radius:9px;background:#2c4640;color:#f3f7f4;padding:10px;touch-action:manipulation;font:inherit;pointer-events:auto}
 #homeMoreList46{display:grid;gap:7px}#homeMoreList46 button{text-align:left;display:flex;justify-content:space-between;align-items:center;gap:8px}#homeMoreList46 button:active{background:#4c7567}
 #homeMoreList46 button span:last-child{color:#c2e2d5;font-size:11px;white-space:nowrap}
 @media(orientation:landscape) and (max-height:520px){#homeMoreMenu46 .homeMoreSheet46{width:min(580px,100%)}#homeMoreList46{grid-template-columns:repeat(2,minmax(0,1fr))}}
 `;document.head.append(homeMoreStyle46);
 let homeMenuSignature46='';
 function homeLabel46(item){
  if(item.kind==='door')return item.on?'玄関扉を閉じる':'玄関扉を開く';
  if(item.kind==='screen')return item.on?'画面を消す':item.label;
  if(item.kind==='lamp')return item.on?'照明を消す':'照明をつける';
  if(item.kind==='tap')return item.on?'水を止める':item.label;
  if(item.kind==='shower')return item.on?'シャワーを止める':item.label;
  if(item.kind==='bath')return item.on?'浴槽の水を抜く':'浴槽に水を張る';
  return item.label||'操作';
 }
 function homeMenuClose46(){if(homeMoreMenu46.hidden)return;homeMoreMenu46.hidden=true;homeMenuSignature46='';clearInput41();}
 function homeMenuRefresh46(){
  if(homeMoreMenu46.hidden)return;
  const items=homeAction29.nearby;
  if(!items.length||homeAction29.rest){homeMenuClose46();return;}
  const labels=items.map(homeLabel46),signature=JSON.stringify(items.map((v,i)=>[homeAction29.items.indexOf(v),labels[i]]));
  if(signature===homeMenuSignature46)return;homeMenuSignature46=signature;
  const list=homeMoreMenu46.querySelector('#homeMoreList46');list.replaceChildren();
  items.forEach((item,i)=>{
   const b=document.createElement('button');b.type='button';
   const name=document.createElement('span');name.textContent=labels[i]+(labels.filter(v=>v===labels[i]).length>1?' ('+(labels.slice(0,i+1).filter(v=>v===labels[i]).length)+')':'');
   const action=document.createElement('span');action.textContent='実行 ›';b.append(name,action);
   b.onclick=e=>{
    e.stopPropagation();homeActionUpdate29();
    if(homeMoreMenu46.hidden||!homeAction29.nearby.includes(item)){homeMenuClose46();toast('設備の近くで操作してください');return;}
    homeMenuClose46();homeAction29.chosen=item;homeAction29.near=item;
    if(!homeActionUse29())toast('現在は操作できません');
    homeActionUpdate29();
   };list.append(b);
  });
 }
 homeMore31.onclick=e=>{e.stopPropagation();homeActionUpdate29();if(!homeAction29.nearby.length)return;clearInput41();homeMenuSignature46='';homeMoreMenu46.hidden=false;homeMenuRefresh46();};
 homeMoreMenu46.querySelector('#homeMoreClose46').onclick=homeMenuClose46;
 homeMoreMenu46.addEventListener('click',e=>{e.stopPropagation();if(e.target===homeMoreMenu46)homeMenuClose46();});
 for(const target of [homeMore31,homeMoreMenu46])for(const type of ['pointerdown','pointermove','pointerup','touchstart','touchmove','touchend'])target.addEventListener(type,e=>e.stopPropagation(),{passive:true});
 window.addEventListener('keydown',e=>{if(homeMoreMenu46.hidden)return;if(e.code==='Escape'){e.preventDefault();homeMenuClose46();}else if(e.code!=='Tab'&&!(e.target?.tagName==='BUTTON'&&['Enter','Space'].includes(e.code)))e.preventDefault();e.stopImmediatePropagation();},true);
""")
    once("if(!active){homeActionButton29.hidden=true;homeMore31.hidden=true;homeAction29.near=null;",
         "if(!active){homeMenuClose46();homeActionButton29.hidden=true;homeMore31.hidden=true;homeAction29.near=null;homeAction29.nearby=[];homeAction29.chosen=null;")
    once("if(homeAction29.rest){homeActionButton29.textContent=",
         "if(homeAction29.rest){homeMenuClose46();homeActionButton29.textContent=")
    once("const item=homeAction29.near=homeAction29.nearby.find(v=>v.name===homeAction29.chosen)||homeAction29.nearby[0];",
         "if(!homeAction29.nearby.includes(homeAction29.chosen))homeAction29.chosen=null;const item=homeAction29.near=homeAction29.chosen||homeAction29.nearby[0];")
    once("homeMore31.textContent='他の操作 ('+candidates.length+')';",
         "homeMore31.textContent='その他の動作 ('+candidates.length+')';")
    once("if(item)homeActionButton29.textContent=(item.kind==='door'?(item.on?'玄関扉を閉じる':'玄関扉を開く'):item.kind==='screen'?(item.on?'画面を消す':item.label):item.kind==='lamp'?(item.on?'照明を消す':'照明をつける'):item.kind==='tap'?(item.on?'水を止める':item.label):item.kind==='shower'?(item.on?'シャワーを止める':item.label):item.kind==='bath'?(item.on?'浴槽の水を抜く':'浴槽に水を張る'):item.label)+' · F';}",
         "if(item)homeActionButton29.textContent=homeLabel46(item)+' · F';homeMenuRefresh46();}")
    once("homeActionButton29.onclick=()=>{homeActionUpdate29();homeActionUse29();};",
         "homeActionButton29.onclick=e=>{e.stopPropagation();if(!homeMoreMenu46.hidden)return;homeActionUpdate29();if(homeActionUse29())homeActionUpdate29();};")
    once("&&!ap159.terminalOpen&&smart33.hidden&&!secret36?.busy&&!homeAction29.rest&&",
         "&&!ap159.terminalOpen&&smart33.hidden&&homeMoreMenu46.hidden&&!secret36?.busy&&!homeAction29.rest&&")
    once("if(!on){homeMore31.hidden=true;homeActionButton29.hidden=true;",
         "if(!on){homeMenuClose46();homeMore31.hidden=true;homeActionButton29.hidden=true;")
    return html

from pathlib import Path

def mobile_player_ui(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, old[:100]
        html=html.replace(old,new,1)
    once("const gender=panel.querySelector('select'),button=panel.querySelector('button'),status=panel.querySelector('#humanStatus119');", """const gender=panel.querySelector('select'),button=panel.querySelector('button'),status=panel.querySelector('#humanStatus119');
 const mobilePlayer=document.documentElement.classList.contains('touch42');
 if(mobilePlayer){
  panel.style.cssText='';panel.className='section';panel.querySelector('div').textContent='キャラクター選択';
  const label=document.createElement('label');label.htmlFor=gender.id;label.textContent='プレイヤー';gender.before(label);
  panel.querySelector('small').textContent='キャラクター変更は乗車中のみ可能です。';
  const settings=document.getElementById('settings');settings.querySelector('h3').after(panel);
  const bottom=document.getElementById('bottom');bottom.append(button);button.type='button';button.textContent='下車';button.setAttribute('aria-label','下車');button.hidden=true;
 }
""")
    once("function step(dt){panel.hidden=!game.show();", """function step(dt){const showPlayer=game.show();panel.hidden=!showPlayer;if(mobilePlayer){button.hidden=!showPlayer;const caption=state==='car'?'下車':state==='mount'?'乗車中':'乗車';if(button.textContent!==caption){button.textContent=caption;button.setAttribute('aria-label',caption);}button.disabled=state==='mount';gender.disabled=state!=='car';}""")
    once("status.textContent='陸上で停止してから降車';return", "status.textContent='陸上で停止してから降車';if(mobilePlayer)game.notify?.('陸上で停止してから下車してください');return")
    once("status.textContent='車両の近くへ戻ってください';return", "status.textContent='車両の近くへ戻ってください';if(mobilePlayer)game.notify?.('車両の近くへ戻ってください');return")
    once("human119=createHumanWorld119(THREE,{scene,rig,camera,", "human119=createHumanWorld119(THREE,{scene,rig,camera,notify:toast,")
    css="""
/* WORLD159: compact player controls within the existing mobile HUD */
.touch42 #settings #human119{position:static;max-width:none;font:inherit;color:inherit}
.touch42 #settings #human119>div:first-child{font-size:12px;font-weight:700;color:#dce7f2}
.touch42 #settings #humanStatus119,.touch42 #settings #human119 small{display:block;font-size:11px;line-height:1.45;margin-top:5px;color:#b5d4e5}
.touch42 #bottom #humanToggle119{font-size:12px;line-height:1.1;font-weight:700;touch-action:manipulation}
.touch42 #bottom #humanToggle119[hidden]{display:none!important}
.touch42 #bottom #humanToggle119:disabled{opacity:.55;pointer-events:none!important}
@media(orientation:landscape) and (max-height:520px){
 .touch42 #bottom{max-width:calc(100dvw - 220px - env(safe-area-inset-left) - env(safe-area-inset-right))!important;gap:5px!important;flex-wrap:wrap!important}
 .touch42 #bottom #humanToggle119{min-width:46px!important;width:46px!important}
}
@media(orientation:portrait) and (max-width:520px){.touch42 #bottom{flex-wrap:wrap!important;gap:5px!important}}
"""
    assert b'</style>' in html
    return html.replace(b'</style>',css.encode()+b'</style>',1)

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(mobile_player_ui(src.read_bytes()))

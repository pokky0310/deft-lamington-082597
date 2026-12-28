"""Read only the pinned user-owned source. Emit isolated, unchanged original parking rules."""
import pathlib,hashlib,json,re
p=pathlib.Path(__file__).resolve().parent
b=pathlib.Path(__import__('sys').argv[1]).read_bytes()
assert hashlib.sha256(b).hexdigest()=="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"
s=b.decode()
catalog=s[s.index('IC=[["manta"')+3:s.index(',tC={land:',s.index('IC=[["manta"'))]
rules=s[s.index('let Hi=null;function Ki('):s.index('const qi=new WeakMap;',s.index('let Hi=null;function Ki('))]
start=s.index('pose:function(P,D){const v=function(A,P)')+len('pose:function(P,D){const v=')
end=s.index('(P,D);oP.position',start)
pose=s[start:end]
assert 'cradleY:-4.6*' in pose
out='// Extracted from the exact SHA-verified source, unchanged function bodies.\nexport const catalog='+catalog+';\n'+rules+'\nexport const pose='+pose+';\nexport { Ki, Zi, Xi };\nexport function setFavorites(a,p){Hi=Ki(a,p);return Hi;}\n'
(p/'tests/original-parking-source.mjs').write_text(out)
print('SHA verified; catalog count',catalog.count('],[')+1, 'parking functions',len(rules),'pose',len(pose))

  // WORLD159: replace only the surveyed 60 x 68 m former Sagrada parcel.
  const civic=new THREE.Group();civic.name='WORLD159 Seaside community campus';civic.position.set(basilica.x,.18,basilica.z);landscape58.add(civic);
  const C={pave:mat(0xc9c2b1,.94),lawn:mat(0x83996e,.95),white:mat(0xf1ede3,.85),stone:mat(0xd7c3a6,.9),roof:mat(0x526570,.85),glass:mat(0x547b8a,.38,.12),wood:mat(0xb28a63,.9),red:mat(0xb86546,.86),court:mat(0x547d70,.94),blue:mat(0x549fb8,.55),water:mat(0x469db7,.35),dark:mat(0x435c5b,.88),leaf:mat(0x547c4c,.94),sand:mat(0xd5bb91,.95)};
  const box=(m,x,y,z,w,h,d)=>trafficBoxPart55(civic,C[m],x,y,z,w,h,d);
  const mark=(x,z,w,d)=>{const o=box('white',x,.195,z,w,.026,d);o.userData.noCollision62=true;};
  const ground=(m,x,z,w,d,top=.14)=>{const o=box(m,x,top-.025,z,w,.05,d);o.userData.noCollision62=true;};
  const tree=(x,z)=>{box('wood',x,1.25,z,.3,2.5,.3);const o=new THREE.Mesh(new THREE.IcosahedronGeometry(1,2),C.leaf);o.position.set(x,3.2,z);o.scale.set(1.6,1.9,1.6);civic.add(o);};
  const fence=(x1,z1,x2,z2,h)=>{let dx=x2-x1,dz=z2-z1,len=Math.hypot(dx,dz),n=Math.ceil(len/2.8);for(let i=0;i<=n;i++){let t=i/n;box('dark',x1+dx*t,h/2,z1+dz*t,.085,h,.085);}for(const y of [.18,h-.1]){let o=box('dark',(x1+x2)/2,y,(z1+z2)/2,len,.06,.06);o.rotation.y=-Math.atan2(dz,dx);} };
  ground('pave',0,0,59.5,67.5,.11);
  ground('lawn',-14,-19,29,25);ground('sand',-14,-15,24,9,.155);
  // Kindergarten, low two-storey scale, south-facing entrance and covered veranda.
  box('stone',-14,3,-25,25,5.8,11);box('roof',-14,6.08,-25,25.5,.35,11.5);
  box('white',-14,3.1,-19.44,25,.22,.12);box('wood',-14,2.9,-18.45,25,.2,2.05);
  for(let x=-25;x<=-3;x+=3.1){for(const y of [1.75,4.4])box('glass',x,y,-19.43,2.15,1.45,.1);box('white',x,1.45,-17.45,.16,2.9,.16);box('glass',x,4.4,-30.56,2.15,1.45,.1);}
  box('red',-14,1.2,-19.36,2.15,2.4,.15);box('white',-14,2.7,-19.25,3.3,.4,.2);
  // Enclosed play garden with slide, swings and sandbox instead of decorative boxes.
  for(const x of [-25,-19]){box('wood',x,1.0,-15,.16,2,.16);box('wood',x,1.0,-12,.16,2,.16);}
  box('red',-22,2.06,-13.5,6.2,.18,.22);
  for(const x of [-23.5,-20.5]){box('dark',x-.36,1.24,-13.5,.045,1.55,.045);box('dark',x+.36,1.24,-13.5,.045,1.55,.045);box('wood',x,.46,-13.5,.86,.13,.42);}
  box('wood',-13,1.4,-15,2.8,.18,2.6);for(const x of [-14.2,-11.8])for(const z of [-16,-14])box('wood',x,.75,z,.16,1.5,.16);
  const slide=box('red',-13,.87,-12.2,1.05,.12,3.1);slide.rotation.x=.44;
  for(let i=0;i<5;i++)box('wood',-13, .25+i*.25,-17.8+i*.31,1.2,.12,.36);
  ground('sand',-5,-13,4.5,4,.18);for(const x of [-7.25,-2.75])box('wood',x,.30,-13,.22,.28,4.2);for(const z of [-15,-11])box('wood',-5,.30,z,4.7,.28,.22);
  fence(-27,-9,-4,-9,1.1);fence(-27,-18,-27,-9,1.1);fence(-2,-18,-2,-9,1.1);
  // Full doubles tennis court, with run-off and open gate on the east.
  ground('court',-14,14,27,36);ground('red',-14,14,13.97,25.77,.155);ground('court',-14,14,10.97,23.77,.17);
  const tx=-14,tz=14,tw=10.97,td=23.77;
  for(const sign of [-1,1]){mark(tx+sign*tw/2,tz,.11,td);mark(tx+sign*4.115,tz,.085,td);mark(tx,tz+sign*td/2,tw,.11);mark(tx,tz+sign*6.4,8.23,.10);}mark(tx,tz,.10,12.8);
  box('dark',tx,.53,tz,11.9,1.02,.06);box('white',tx,1.06,tz,11.9,.08,.10);
  fence(-27.5,-4,-27.5,32,2.7);fence(-27.5,-4,-.5,-4,2.7);fence(-27.5,32,-.5,32,2.7);fence(-.5,-4,-.5,10,2.7);fence(-.5,14,-.5,32,2.7);
  // Outdoor 25 m pool, raised coping and a changing pavilion.
  ground('pave',15,10,25,39);ground('blue',13.5,9,12.5,25,.16);box('water',13.5,.18,9,12.2,.03,24.7).userData.noCollision62=true;
  for(const x of [7.25,19.75])box('white',x,.18,9,.32,.16,25.6);for(const z of [-3.5,21.5])box('white',13.5,.18,z,12.8,.16,.32);
  for(const x of [9.75,12.25,14.75,17.25])box('white',x,.215,9,.045,.025,24.5).userData.noCollision62=true;
  box('stone',17,1.6,28,18,3.1,6);box('roof',17,3.35,28,18.5,.30,6.5);for(const x of [12,17,22])box('glass',x,1.3,24.94,1.75,2.25,.1);
  // Open entrance along the existing east side; path within the original parcel.
  ground('pave',14,-17,25,19);ground('lawn',8,-24,10,9,.155);ground('lawn',20,-24,10,9,.155);tree(8,-24);tree(20,-24);
  ground('lawn',9,-10,8,5,.155);ground('lawn',21,-10,8,5,.155);
  box('wood',14,2.75,-19,18,.22,4);for(const x of [5.5,14,22.5])box('dark',x,1.4,-19,.18,2.8,.18);
  for(const x of [8,20]){box('wood',x,.52,-12.8,3,.14,.6);for(const a of [-1,1])box('dark',x+a*1.1,.26,-12.8,.12,.48,.48);}
  for(const z of [-26,-17,-8]){const lamp=box('dark',28.2,1.8,z,.12,3.6,.12);box('white',28.2,3.62,z,.45,.14,.45);}
  for(const z of [-29,-11,1,13,25])tree(27,z);for(const z of [-29,-8,8,26])tree(-28,z);
  for(const z of [-11,0,12]){box('wood',24,.55,z,2.2,.13,.55);for(const x of [23.25,24.75])box('dark',x,.28,z,.12,.5,.48);}
  fence(2,-5,2,24,1.4);fence(2,24,26,24,1.4);fence(26,-5,26,24,1.4);fence(2,-5,19,-5,1.4);
  sites58.landmarks.basilica={...basilica,w:48,d:56,towers:0,lod:false,plaza:{w:plazaWidth,d:plazaDepth},kind:'community-campus'};

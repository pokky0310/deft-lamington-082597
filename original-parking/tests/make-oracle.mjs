import {catalog,Ki,Zi,Xi,pose,setFavorites} from "./original-parking-source.mjs";
import fs from "node:fs";
const ids=catalog.map(x=>x[0]).filter(x=>x!=="arc");
const configurations=[["nexus01","aconcept95","morphis01","manta","manta-classic"],[],["ore","ore","unknown","helix",null,"manta"],["parcel","rill","nexus01","manta","harbor","concept"]];
const tests=[];
for(const favorite of configurations){
 const slots=setFavorites(ids,favorite);
 const cars=ids.map(id=>{const plan=Zi(ids,id),times=[0,.1,.5,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,19.5,20,21,-1];return {plan,poses:times.map(t=>({t,p:pose(plan,t)}))}});
 tests.push({favorite,slots,cars});
}
const decks=[0,1,2].map(Xi);
fs.writeFileSync(process.argv[2],JSON.stringify({schema:"W159_U10_PARKING_ORACLE_1",catalog:catalog.map(([id,name,dimensions])=>({id,name,dimensions})),ids,tests,decks}));
console.log("original parking oracle",ids.length,"catalog parking IDs",tests.reduce((n,t)=>n+t.cars.length,0),"bay plans",tests.reduce((n,t)=>n+t.cars.reduce((m,c)=>m+c.poses.length,0),0),"poses");

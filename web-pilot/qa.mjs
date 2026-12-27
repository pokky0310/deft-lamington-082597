import { chromium } from 'playwright';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const context=await browser.newContext({viewport:{width:844,height:390},deviceScaleFactor:1,hasTouch:true,isMobile:true});
const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
fs.mkdirSync('qa-results',{recursive:true});
const snap=()=>page.evaluate(()=>window.WORLD159_TRIAL.snapshot());
try{
 await page.goto('http://127.0.0.1:8765/?qa=1',{waitUntil:'domcontentloaded'});
 await page.waitForFunction(()=>window.WORLD159_TRIAL?.snapshot().ready&&window.WORLD159_TRIAL.snapshot().frame>8,{},{timeout:90000});
 await page.waitForFunction(()=>window.WORLD159_TRIAL.snapshot().grounded,{},{timeout:20000});
 const start=await snap();console.log('READY',start);assert(start.draws>0&&start.triangles>1000&&start.webglError===0);
 await page.screenshot({path:'qa-results/1F_initial.png'});
 const cdp=await context.newCDPSession(page);
 let rect=await page.locator('#joystick').boundingBox(),x=rect.x+rect.width/2,y=rect.y+rect.height/2;
 await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:1}]});
 await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x,y:y-42,id:1}]});
 await page.waitForFunction(z=>Math.abs(window.WORLD159_TRIAL.snapshot().z-z)>.65,start.z,{timeout:25000});
 await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 const moved=await snap();console.log('TOUCH_WALK',moved);assert(Math.abs(moved.z-start.z)>.65&&moved.grounded);
 // Look: right and upward gesture = yaw up, pitch down (inverted).
 const before=await snap();await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:440,y:190,id:1}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:500,y:155,id:1}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 await page.waitForFunction(b=>window.WORLD159_TRIAL.snapshot().yaw>b.yaw+.1&&window.WORLD159_TRIAL.snapshot().pitch<b.pitch-.05,before,{timeout:15000});
 const look=await snap();console.log('TOUCH_LOOK',look);await page.screenshot({path:'qa-results/1F_walk.png'});
 await page.locator('#floor2').tap();await page.waitForFunction(()=>{let s=window.WORLD159_TRIAL.snapshot();return s.floor===2&&s.grounded&&s.y>3.9},{},{timeout:20000});
 let second=await snap();await page.keyboard.down('w');await page.waitForFunction(x=>window.WORLD159_TRIAL.snapshot().x>x+.6,second.x,{timeout:25000});await page.keyboard.up('w');console.log('FLOOR2_WALK',await snap());
 await page.locator('#crouch').tap();await page.waitForFunction(()=>window.WORLD159_TRIAL.snapshot().crouch,{},{timeout:10000});await page.locator('#crouch').tap();await page.waitForFunction(()=>!window.WORLD159_TRIAL.snapshot().crouch,{},{timeout:10000});
 const sy=(await snap()).y;await page.locator('#jump').tap();await page.waitForFunction(y=>window.WORLD159_TRIAL.snapshot().y>y+.12,sy,{timeout:15000});await page.waitForFunction(()=>window.WORLD159_TRIAL.snapshot().grounded,{},{timeout:20000});await page.screenshot({path:'qa-results/2F_walk.png'});
 await page.locator('#floor1').tap();await page.waitForFunction(()=>window.WORLD159_TRIAL.snapshot().grounded,{},{timeout:20000});await page.locator('#view').tap();await page.waitForFunction(()=>{let s=window.WORLD159_TRIAL.snapshot();return !s.first&&s.gender==='male'},{},{timeout:90000});await page.waitForFunction(()=>window.WORLD159_TRIAL.snapshot().frame>20);await page.screenshot({path:'qa-results/3rd_person.png'});
 let end=await snap();assert(end.webglError===0&&end.draws>0);assert.deepEqual(errors,[]);fs.writeFileSync('qa-results/results.json',JSON.stringify({pass:true,start,moved,look,second,end,errors,real_iPhone:false},null,2));console.log('U02_WEB_PLAYTEST_PASS',end);
}catch(e){console.error(e,errors);await page.screenshot({path:'qa-results/failure.png'}).catch(()=>{});fs.writeFileSync('qa-results/results.json',JSON.stringify({pass:false,error:String(e),errors,snapshot:await snap().catch(()=>null)},null,2));throw e}finally{await browser.close()}

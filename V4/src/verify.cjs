const path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const {chromium}=require(path.join(process.env.TEMP,'droplet-v3-tools','node_modules','playwright-core'));
const flags=process.argv.slice(2);
(async()=>{
 const browser=await chromium.launch({channel:flags.includes('edge')?'msedge':'chrome',headless:true});
 try{
 const ctx=await browser.newContext({viewport:{width:1440,height:900},offline:true});
 const p=await ctx.newPage();
 const errors=[],remote=[];
 p.on('console',m=>{if(['error','warning'].includes(m.type())){console.log(m.type(),m.text().slice(0,2200));if(m.type()==='error')errors.push(m.text())}});
 p.on('pageerror',e=>{console.log(e);errors.push(e.message)});
 p.on('request',r=>{if(/^https?:/i.test(r.url()))remote.push(r.url())});
 await p.goto(pathToFileURL(path.resolve(__dirname,'../threebody_droplet_v4.html')).href+'#verify');
 await p.waitForSelector('#wait.hidden,#wait.error',{state:'attached',timeout:35000});
 const gpu=await p.evaluate(()=>{const gl=document.querySelector('canvas').getContext('webgl2'),ex=gl.getExtension('WEBGL_debug_renderer_info');return ex&&gl.getParameter(ex.UNMASKED_RENDERER_WEBGL)});
 console.log('Renderer',gpu);
 const settle=async(ms=1900)=>p.evaluate(async ms=>{const start=performance.now();let n=0;do{await new Promise(requestAnimationFrame);n++}while(performance.now()-start<ms||n<3);return n*1e3/(performance.now()-start)},ms);
 const view=async name=>{console.log(name,await p.locator('#fps').textContent());await p.screenshot({path:path.join(__dirname,'checks',name+'.jpg'),quality:91})};
 const state=()=>p.evaluate(()=>window.inspectScene());
 const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));
 const cameras=await p.evaluate(()=>window.ARCHIVE.cams);
 await settle(2150);await view('web2');
 assert(!errors.length);
 for(const i of [3,1,4]){
    await p.locator('.shot').nth(i-1).click();await settle(1950);await view('web'+i);
    assert.equal(await p.locator('.shot').nth(i-1).getAttribute('aria-pressed'),'true');
    assert(dist((await state()).eye,cameras[i-1][0])<.001);
 }
 if(!flags.includes('quick')){
   for(const wheel of [false,true]){
     await p.keyboard.press('3');await settle(260);assert((await state()).flying);
     if(wheel)await p.mouse.wheel(0,-126);else await p.mouse.move(710,380);
     await settle(160);const stopped=await state();assert(!stopped.flying);
     await settle(1000);assert(dist((await state()).eye,stopped.eye)<.001);
   }
   for(const k of 'wasdqe'){
     const a=await state();
     await p.keyboard.down(k);await settle(160);await p.keyboard.up(k);
     assert(dist((await state()).target,a.target)>.01,k);
   }
   const anchors=await p.evaluate(()=>window.ARCHIVE.focus);
   for(const i of [3,1,0,2]){
     await p.click('#focus');await p.locator('#options button').nth(i).click();await settle(1370);
     assert(dist((await state()).target,anchors[i])<.001);
   }
   await view('cut');
   const initial=await state();assert.equal(initial.elapsed,0);
   await p.click('#time');await settle(1140);
   await p.keyboard.press('Space');const frozen=await state();
   assert(frozen.elapsed>.035&&frozen.elapsed<.15&&frozen.scale>1);
   const changed=(a,b)=>a.flatMap((x,i)=>dist(x,b[i])>1e-6?[i]:[]);
   assert.deepEqual(changed(initial.rotations,frozen.rotations),[5,8],'only debris clouds rotate');
   assert.deepEqual(changed(initial.lights,frozen.lights),[0,1,2,3],'only navigation lights blink');
   await settle(520);assert.equal((await state()).elapsed,frozen.elapsed);
   await p.click('#sound');await settle(320);assert.equal((await state()).sound,'running');
   await p.click('#sound');await settle(250);assert.equal((await state()).sound,'suspended');
   await p.click('#wire');await settle(340);assert((await state()).wire);await p.click('#wire');
   await p.keyboard.press('2');await settle(1600);
   await p.click('#cruise');console.log('Cruise measured fps',await settle(3800));assert((await state()).cruise);
   await p.mouse.move(712,386);assert(!(await state()).cruise);
   for(const button of ['left','right']){
     const before=await state();
     await p.mouse.move(704,387);await p.mouse.down({button});await p.mouse.move(792,421,{steps:5});await p.mouse.up({button});
     await settle(480);const after=await state();
     assert(dist(before.eye,after.eye)>1);
     if(button==='right')assert(dist(before.target,after.target)>1);
   }
   const a=await state();await p.mouse.wheel(0,-155);await settle(440);const b=await state();
   assert(dist(b.eye,b.target)<dist(a.eye,a.target));
   await p.click('#full');await settle(400);assert(await p.evaluate(()=>!!document.fullscreenElement));
   await p.click('#full');await settle(300);assert(await p.evaluate(()=>!document.fullscreenElement));
   await p.keyboard.press('3');await settle(2000);await p.keyboard.press('h');await settle(340);
   for(const el of ['header','footer','#toast'])assert(!await p.locator(el).isVisible());
   await p.keyboard.press('Space');console.log('Macro slow motion fps',await settle(3200),await state());
   assert((await state()).reflection>0);
   await p.keyboard.press('Space');
   await p.keyboard.press('h');await p.setViewportSize({width:390,height:844});await settle(600);await view('phone');
   for(const width of [320,360,390,768,900,1280]){
     await p.setViewportSize({width,height:844});await settle(160);
     assert(await p.locator('footer button:visible').evaluateAll(els=>els.every(e=>e.getBoundingClientRect().right<=innerWidth&&e.getBoundingClientRect().left>=0)),`HUD width ${width}`);
   }
 }
 console.log('Errors:',errors.length,'Remote requests:',remote.length);
 assert.equal(remote.length+errors.length,0);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

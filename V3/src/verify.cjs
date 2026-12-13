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
 await p.goto(pathToFileURL(path.resolve(__dirname,'../threebody_droplet_v3.html')).href);
 await p.waitForSelector('#wait.hidden,#wait.error',{state:'attached',timeout:35000});
 const gpu=await p.evaluate(()=>{const gl=document.querySelector('canvas').getContext('webgl2'),ex=gl.getExtension('WEBGL_debug_renderer_info');return ex&&gl.getParameter(ex.UNMASKED_RENDERER_WEBGL)});
 console.log('Renderer',gpu);
 const settle=async(ms=1900)=>p.evaluate(async ms=>{const start=performance.now();let n=0;do{await new Promise(requestAnimationFrame);n++}while(performance.now()-start<ms||n<3);return n*1e3/(performance.now()-start)},ms);
 const view=async name=>{console.log(name,await p.locator('#fps').textContent());await p.screenshot({path:path.join(__dirname,'checks',name+'.jpg'),quality:91})};
 await settle(2150);await view('web3');
 assert(!errors.length);
 for(const i of [1,2,4]){
    await p.locator('.shot').nth(i-1).click();await settle(1950);await view('web'+i);
    assert.equal(await p.locator('.shot').nth(i-1).getAttribute('aria-pressed'),'true');
 }
 if(!flags.includes('quick')){
   await p.click('#activate');await settle(720);await view('powered');
   assert.equal(await p.locator('#activate span').textContent(),'重置水滴');
   await p.click('#activate');await settle();
   assert.equal(await p.locator('#activate span').textContent(),'启动水滴');
   await p.click('#wire');await settle(340);await view('wire');await p.click('#wire');
   await p.click('#cruise');console.log('Cruise measured fps',await settle(3800));await p.click('#cruise');
   for(const button of ['left','right']){
     await p.mouse.move(704,387);await p.mouse.down({button});await p.mouse.move(792,421,{steps:5});await p.mouse.up({button});
   }
   await p.mouse.wheel(0,-155);await settle(440);await view('orbit');
   await p.click('#full');await settle(400);assert(await p.evaluate(()=>!!document.fullscreenElement));
   await p.click('#full');await settle(300);assert(await p.evaluate(()=>!document.fullscreenElement));
   await p.keyboard.press('3');await settle(2000);await p.keyboard.press('h');await settle(340);
   assert(await p.locator('header').evaluate(el=>el.classList.contains('hidden')));
   await p.keyboard.press('h');await p.setViewportSize({width:390,height:844});await settle(600);await view('phone');
   assert(await p.locator('.panel').evaluate(e=>e.getBoundingClientRect().right<=innerWidth));
 }
 console.log('Errors:',errors.length,'Remote requests:',remote.length);
 assert.equal(remote.length+errors.length,0);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

const path = require('node:path');
const fs = require('node:fs');
const {pathToFileURL} = require('node:url');
const assert = require('node:assert/strict');
const {chromium} = require(path.join(process.env.TEMP, 'droplet-v3-tools', 'node_modules', 'playwright-core'));
const flags = process.argv.slice(2);
const channel = flags.includes('edge') ? 'msedge' : 'chrome';
const html = path.resolve(__dirname, '../threebody_droplet_v5.html');
const checks = path.join(__dirname, 'checks');
const dist = (a,b) => Math.hypot(...a.map((x,i) => x - b[i]));
const near = (a,b) => dist(a,b) < .001;

async function run() {
  fs.mkdirSync(checks, {recursive: true});
  const browser = await chromium.launch({channel, headless: true});
  try {
    const ctx = await browser.newContext({viewport: {width: 1440, height: 900}, offline: true});
    const p = await ctx.newPage();
    const errors = [], remote = [];
    p.on('console', m => {
      if (m.type() === 'error') errors.push(m.text());
      if (['warning','error'].includes(m.type())) console.log(m.type(), m.text().slice(0,2200));
    });
    p.on('pageerror', e => {
      console.error(e);
      errors.push(e.message);
    });
    ctx.on('request', r => {
      if (/^https?:/i.test(r.url())) remote.push(r.url());
    });
    await p.goto(pathToFileURL(html).href + '#verify');
    await p.waitForSelector('#wait.hidden,#wait.error', {state: 'attached', timeout: 45000});
    assert.equal(await p.locator('#wait.error').count(), 0, errors.join('\n'));
    const gpu = await p.evaluate(() => {
      const gl = document.querySelector('canvas').getContext('webgl2');
      const ex = gl.getExtension('WEBGL_debug_renderer_info');
      return ex ? gl.getParameter(ex.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
    });
    console.log(`${channel}: ${gpu}`);
    const state = () => p.evaluate(() => window.inspectScene());
    const settle = ms => p.evaluate(async duration => {
      const start = performance.now();
      let n = 0;
      do {
        await new Promise(requestAnimationFrame);
        n++;
      } while (performance.now() - start < duration || n < 3);
      return n * 1000 / (performance.now() - start);
    }, ms);
    const arrived = async () => {
      await p.waitForFunction(() => !window.inspectScene().flying);
      await settle(110);
    };
    const view = name => p.screenshot({path: path.join(checks, `${name}.jpg`), quality: 92});
    const cameras = await p.evaluate(() => window.ARCHIVE.cams);
    const shots = p.locator('.shot'), choices = p.locator('#options button');
    assert.equal(await shots.count(), 4);
    assert.equal(await p.locator('#time').count(), 0);
    assert.deepEqual(await choices.allTextContents(), ['水滴','主舰 K-01','轨道全景']);
    assert(await shots.locator('img').evaluateAll(images => images.length === 4 && images.every(i => i.naturalWidth > 0)));
    await settle(1300);
    for (let i = 0; i < cameras.length; i++) {
      if (i) {
        await shots.nth(i).click();
        await settle(490);
        const {ndc} = await state();
        assert(Math.abs(ndc[0]) < 1 && Math.abs(ndc[1]) < 1 && ndc[2] < 1, `Foreground in transit ${i+1}`);
        await arrived();
      }
      const s = await state();
      const [eye, target, focal, roll, pos, q] = cameras[i];
      assert(near(s.eye,eye) && near(s.target,target), `Camera pose ${i+1}`);
      assert.equal(s.focal,focal);
      assert(Math.abs(s.roll-roll) < .001);
      assert(near(s.drop,pos) && near(s.reflection,pos), `Mirror position ${i+1}`);
      assert(near(s.attitude,q) || near(s.attitude,q.map(x => -x)), `Mirror orientation ${i+1}`);
      assert(s.resolution >= 1024);
      assert.equal(await shots.nth(i).getAttribute('aria-pressed'), 'true');
      await view('web'+(i+1));
      assert.equal(errors.length,0);
    }
    console.log(`Four cameras and ${ (await state()).resolution }px reflections verified.`);
    if (!flags.includes('quick')) {
      for (const wheel of [false,true]) {
        await p.keyboard.press(wheel ? '2' : '1');
        await settle(270);
        assert((await state()).flying);
        if (wheel) await p.mouse.wheel(0,-126);
        else await p.mouse.move(710,380);
        await settle(170);
        const stopped = await state();
        assert(!stopped.flying && near(stopped.reflection,stopped.drop));
        await settle(1050);
        const still = await state();
        assert(near(still.eye,stopped.eye) && near(still.drop,stopped.drop), 'Interrupted flight kept moving');
      }
      for (const key of 'wasdqe') {
        const before = await state();
        await p.keyboard.down(key);
        await settle(155);
        await p.keyboard.up(key);
        assert(dist((await state()).target,before.target) > .01,key);
      }
      const fixed = (await state()).drop;
      let previousRange = 0;
      for (const i of [0,1,2]) {
        await p.click('#focus');
        await choices.nth(i).click();
        await arrived();
        const s = await state();
        assert(near(s.target, i === 0 ? fixed : [0,0,0]));
        assert(near(s.drop,fixed) && near(s.reflection,fixed), 'Focus moved the droplet');
        const range = dist(s.eye,s.target);
        assert(range > previousRange);
        previousRange = range;
        if (!i) assert(Math.hypot(s.ndc[0],s.ndc[1]) < .001);
        await view(['drop','ship','orbit'][i]);
      }
      await p.click('#sound');
      await settle(240);
      assert.equal((await state()).sound,'running');
      await p.keyboard.press('m');
      await settle(180);
      assert.equal((await state()).sound,'suspended');
      await p.click('#wire');
      await settle(280);
      assert((await state()).wire);
      await p.keyboard.press('x');
      assert(!(await state()).wire);
      await p.keyboard.press('2');
      await arrived();
      const start = await state();
      assert(near(start.eye,cameras[1][0]));
      await p.click('#cruise');
      const fps = await settle(3600);
      const orbit = await state();
      assert(orbit.cruise && dist(orbit.eye,start.eye) > .01 && near(orbit.target,start.target));
      console.log(`Cruise: ${fps.toFixed(1)} FPS at ${(orbit.quality*100).toFixed(0)}% render scale`);
      await p.mouse.move(712,386);
      assert(!(await state()).cruise);
      for (const button of ['left','right']) {
        const before = await state();
        await p.mouse.move(704,387);
        await p.mouse.down({button});
        await p.mouse.move(792,421,{steps:5});
        await p.mouse.up({button});
        await settle(540);
        const after = await state();
        assert(dist(before.eye,after.eye) > .01, button);
        if (button === 'right') assert(dist(before.target,after.target) > .01);
      }
      const a = await state();
      await p.mouse.wheel(0,-155);
      await settle(350);
      const b = await state();
      assert(dist(b.eye,b.target) < dist(a.eye,a.target));
      await p.click('#full');
      await p.waitForFunction(() => !!document.fullscreenElement);
      await p.click('#full');
      await p.waitForFunction(() => !document.fullscreenElement);
      await p.keyboard.press('3');
      await arrived();
      await p.keyboard.press('h');
      for (const selector of ['header','footer','#toast']) assert(!await p.locator(selector).isVisible());
      console.log(`Mirror close-up: ${(await settle(2150)).toFixed(1)} FPS`);
      await view('cinema');
      await p.keyboard.press('h');
      await p.keyboard.press('4');
      await arrived();
      assert(near((await state()).eye,cameras[3][0]));
      for (const [width,height] of [[320,700],[360,780],[390,844],[768,844],[900,844],[1280,844],[640,360],[844,390]]) {
        await p.setViewportSize({width,height});
        await settle(200);
        const fits = await p.locator('footer button:visible,header button').evaluateAll(buttons =>
          buttons.every(b => {
            const r = b.getBoundingClientRect();
            return r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight;
          }));
        assert(fits,`HUD ${width}×${height}`);
        if (width === 390) await view('phone');
      }
    }
    console.log(`Errors: ${errors.length}; remote requests: ${remote.length}`);
    assert.equal(remote.length + errors.length,0);
  } finally {
    await browser.close();
  }
}
run().catch(e => {
  console.error(e);
  process.exitCode = 1;
});

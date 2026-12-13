const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const tools = path.join(process.env.TEMP, 'droplet-v3-tools', 'node_modules');
const esbuild = require(path.join(tools, 'esbuild'));

process.chdir(__dirname);
const assets = JSON.parse(fs.readFileSync('assets.json', 'utf8'));
if (assets.cams.length !== 4 || assets.cams.some(c => c[4]?.length !== 3 || c[5]?.length !== 4)) {
  throw new Error('Expected four Orbit cameras, each with a droplet position and quaternion.');
}
const base64 = name => fs.readFileSync(name).toString('base64');
assets.planet = base64('PIA07782.jpg');
const decals = new Set(assets.marks.map(([name]) => name));
assets.images = Object.fromEntries(Array.from(decals, name => [name, base64(name)]));
assets.stills = assets.cams.map((_, i) => {
  const name = `Orbit_0${i + 1}.png`;
  const full = path.join('..', 'frames', name);
  const input = fs.existsSync(full) ? full : path.join('checks', name);
  return execFileSync('ffmpeg', [
    '-v', 'error', '-i', input, '-vf', 'scale=240:135:flags=lanczos',
    '-frames:v', '1', '-q:v', '3', '-f', 'mjpeg', 'pipe:1'
  ]).toString('base64');
});

const js = esbuild.buildSync({
  absWorkingDir: __dirname, entryPoints: ['./console.js'], nodePaths: [tools],
  bundle: true, format: 'iife', target: 'es2021', minify: true, write: false,
  legalComments: 'inline'
}).outputFiles[0].text;
const license = fs.readFileSync(path.join(tools, 'three', 'LICENSE'), 'utf8');
const html = fs.readFileSync('layout.html', 'utf8')
  .replace('<!--data-->', () => `<script>window.ARCHIVE=${JSON.stringify(assets).replace(/</g, '\\u003c')}</script>`)
  .replace('<!--bundle-->', () => `<!-- Three.js\n${license}\nJupiter PIA07782 NASA/JPL/Space Science Institute -->\n<script>${js.replace(/<\/script/gi, '<\\/script')}</script>`);
fs.writeFileSync('../threebody_droplet_v5.html', html);
console.log(`Offline V5: ${(Buffer.byteLength(html) / 1048576).toFixed(2)} MiB, ${assets.groups.length} groups, ${decals.size} decals.`);

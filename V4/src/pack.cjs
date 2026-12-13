const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process');
const tools=path.join(process.env.TEMP,'droplet-v3-tools','node_modules');
const esbuild=require(path.join(tools,'esbuild'));
process.chdir(__dirname);
const assets=JSON.parse(fs.readFileSync('assets.json','utf8'));
assets.planet=fs.readFileSync('PIA07782.jpg').toString('base64');
assets.stills=assets.cams.map((_,i)=>{
  const name=`Eclipse_0${i+1}.png`,full=`../frames/${name}`;
  return cp.execFileSync('ffmpeg',['-v','error','-i',fs.existsSync(full)?full:`checks/${name}`,'-vf','scale=240:135:flags=lanczos','-frames:v','1','-q:v','3','-f','mjpeg','pipe:1']).toString('base64');
});
const js=esbuild.buildSync({absWorkingDir:__dirname,entryPoints:['./console.js'],nodePaths:[tools],bundle:true,format:'iife',target:'es2021',minify:true,write:false,legalComments:'inline'}).outputFiles[0].text;
const license=fs.readFileSync(path.join(tools,'three','LICENSE'),'utf8');
const html=fs.readFileSync('layout.html','utf8')
 .replace('<!--data-->',()=>`<script>window.ARCHIVE=${JSON.stringify(assets)}</script>`)
 .replace('<!--bundle-->',()=>`<!-- Three.js\n${license}\nJupiter PIA07782 NASA/JPL/Space Science Institute -->\n<script>${js.replace(/<\/script/gi,'<\\/script')}</script>`);
fs.writeFileSync('../threebody_droplet_v4.html',html);
console.log('Offline archive:',Buffer.byteLength(html),'bytes;',assets.ships.length,'escorts.');

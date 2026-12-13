const fs=require('fs'),{chromium}=require('playwright-core'),assert=require('node:assert/strict')
const src=fs.readFileSync('indicator.js','utf8'),screen=fs.readFileSync('screen','utf8')
const activity=eval('('+src.slice(src.indexOf('function activity'),src.indexOf('function paint'))+')')
const focusView=eval('('+screen.slice(screen.indexOf('async function focusView'),screen.indexOf('const home='))+')')
const folder=process.env.XDG_RUNTIME_DIR=fs.mkdtempSync('/tmp/fit-test-')
const renderer=eval('(()=>{'+src.slice(src.indexOf('function drawWindows'),src.indexOf('// Isolated from site')).replace('catch{if(sessions','catch(e){console.error(e);if(sessions')+';return windowRenderer})()')
;(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true})
try{
const c=await b.newContext({viewport:{width:1024,height:768}})
await c.route('**/*',r=>r.fulfill({contentType:'text/html',body:r.request().url().includes('8090')?'<canvas width="400" height="400" role="img"></canvas>':'<style>body{margin:0}</style><main style="width:1600px;height:3300px">Test</main>'}))
const p=await c.newPage()
await p.goto('https://example.org/')
const measure=()=>p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth,Number(getComputedStyle(document.body).zoom),document.documentElement.scrollHeight])
await p.evaluate(activity,{})
let m=await measure()
console.log('fit',m);assert(m[1]<=m[0]+3&&m[2]<1&&m[3]>768)
await focusView(p,'zoom','200');await p.evaluate(activity,{});assert.equal((await measure())[2],2)
await focusView(p,'fit');await p.evaluate(activity,{});m=await measure();console.log('reset',m);assert(m[1]<=m[0]+3)
await p.setViewportSize({width:1800,height:768});await p.evaluate(activity,{});m=await measure();console.log('resize',m);assert.equal(m[2],1)
const home=await c.newPage();await home.goto('http://127.0.0.1:8090/')
await home.evaluate(activity,{})
await home.mouse.move(210,210)
assert.equal(await home.evaluate(activity,{}),'tickle')
await home.waitForTimeout(450)
await home.mouse.move(670,280)
assert.notEqual(await home.evaluate(activity,{}),'tickle')
const cdp=await c.newCDPSession(p),id=(await cdp.send('Target.getTargetInfo')).targetInfo.targetId
await p.evaluate(()=>Object.defineProperty(document,'hidden',{value:true}))
const render=renderer(c)
const panel={id,host:'example.org',zoom:1,title:'Test',bounds:[1,5,65,80]}
async function draw(version){
 fs.writeFileSync(folder+'/jarvis-panels',JSON.stringify({version,current:id,panels:[panel]}))
 await render(home,true)
 const ack=JSON.parse(fs.readFileSync(folder+'/jarvis-panels-ready'))
 console.log(ack,await measure())
 assert.equal(ack.version,version);assert(!ack.failed.length)
 return ack.zooms[id]
}
assert(await draw(1)<1)
panel.manualZoom=true;panel.zoom=2
assert.equal(await draw(2),2)
panel.manualZoom=false;panel.fitEpoch=1;panel.zoom=1
assert(await draw(3)<1)
}finally{await b.close();fs.rmSync(folder,{recursive:true})}
})().catch(e=>{console.error(e);process.exitCode=1})

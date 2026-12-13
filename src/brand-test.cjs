const fs=require('fs'),{chromium}=require('playwright-core'),assert=require('node:assert/strict')
const src=fs.readFileSync('indicator.js','utf8'),homeSource=fs.readFileSync('home.html','utf8')
const version=eval(src.match(/const appVersion=(.*)/)[1])
const paint=eval('('+src.slice(src.indexOf('function paint'),src.indexOf('const fs='))+')')
const sound=eval('('+src.slice(src.indexOf('function soundControls'),src.indexOf('async function installSound'))+')')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const p=await browser.newPage()
 const errors=[];p.on('pageerror',e=>errors.push(e.message))
 const state={state:'listen',level:0,version,scene:null,cards:[],wakePhrase:'Hey Jill'}
 await p.route('**/*',r=>r.fulfill(r.request().url().endsWith('/visual')?{json:state}:{contentType:'text/html',body:r.request().url().includes('8090')?homeSource:'<body style="background:#072536">'}))
 for(const [w,h] of [[1366,768],[800,600],[390,844]]){
  await p.setViewportSize({width:w,height:h})
  for(const home of [true,false]){
   await p.goto(home?'http://127.0.0.1:8090/':'https://example.org/')
   await p.evaluate(sound)
   await p.evaluate(paint,state)
   await p.waitForTimeout(170)
   const brand=p.locator('#thomos-brand')
   const box=await brand.boundingBox()
   assert.equal((await brand.innerText()).replace(/\s/g,''),'ThomOS'+version)
   assert(box.x>w/2&&box.y>h*.84&&box.x+box.width<w&&box.y+box.height<h)
   if(!home){
    const dock=await p.locator('canvas.orb').boundingBox()
    assert(dock.y+dock.height<box.y)
   }
   if(w===1366)await p.screenshot({path:'/tmp/tbuild/brand'+home+'.png',clip:{x:w-235,y:h-80,width:235,height:80}})
  }
 }
 console.log('Home and browser version',version,'passed at 3 sizes. Page errors',errors.slice(0,3));assert(!errors.length)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

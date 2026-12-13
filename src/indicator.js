// A transient illustration layer keeps the current website in place.
const {chromium} = require('/opt/voice/playwright')
const pause = ms => new Promise(resolve=>setTimeout(resolve,ms))
function activity(theme){
  // Browser cursors follow the hardware pointer, including at page zoom.
  if(document.head&&!document.getElementById('thomos-large-cursors')){
    const style=document.createElement('style')
    style.id='thomos-large-cursors'
    const cursor=(path,x,y,fallback)=>{
      const svg='<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48"><path d="'+path+'" stroke="#061b28" stroke-width="3" stroke-linejoin="round" fill="#c6fff6"/></svg>'
      return 'url("data:image/svg+xml,'+encodeURIComponent(svg)+'") '+x+' '+y+', '+fallback
    }
    style.textContent='html,body{cursor:'+cursor('M5 4L37 28L23 29L30 42L23 45L16 31L5 41Z',5,4,'default')+'}'+
      'a[href],button:enabled,[role="button"],summary,select:enabled,input[type="submit"]{cursor:'+cursor('M14 26V7a4 4 0 0 1 8 0v12q3-6 8-1q5-3 7 2q7-1 6 7l-4 16H17L5 27q-1-7 5-5Z',18,4,'pointer')+'}'+
      'textarea:enabled,input:not([type]),input:is([type="text"],[type="search"],[type="password"],[type="email"],[type="number"]),[contenteditable="true"]{cursor:'+cursor('M14 5H34V10H27V38H34V43H14V38H21V10H14Z',24,24,'text')+'}'
    document.head.append(style)
  }
  // Fit the actual content width. Keep vertical scrolling and leave intentional
  // manual zoom alone. Fullscreen transitions and SPA navigation remeasure.
  if(document.body&&!document.hidden&&/^https?:$/.test(location.protocol)&&
     !['http://127.0.0.1:8090','http://127.0.0.1:8091'].includes(location.origin)){
    const body=document.body,root=document.documentElement
    const fit=window.__thomosFit??={next:0}
    const key=location.href+'|'+innerWidth+'|'+innerHeight
    if(fit.key!==key||fit.body!==body||performance.now()>=fit.next){
      if(fit.body!==body||fit.key!==key){
        if(fit.body===body&&window.__jarvisZoom===undefined)body.style.zoom=fit.original
        fit.original=window.__jarvisZoom??body.style.zoom
        fit.body=body;fit.key=key
      }
      fit.next=performance.now()+650
      if(window.__jarvisZoom===undefined){
        const width=root.clientWidth
        for(let i=0;i<3&&width>0&&root.scrollWidth>width+3;i++){
          const current=parseFloat(getComputedStyle(body).zoom)||1
          const next=Math.max(.35,current*(width-2)/root.scrollWidth)
          if(next>=current-.001)break
          body.style.zoom=String(next)
        }
      }
    }
  }
  // All pointer work stays in the renderer. No position data leaves the page.
  if(!window.__jarvisActivity?.resonant){
    if(window.__jarvisActivity)window.__jarvisActivity.last=Infinity
    const events=window.__jarvisActivity={last:-5000,pending:false,resonant:true}
    const touch=e=>{
      if(!e.isTrusted||document.hidden)return
      const now=performance.now()
      const home=location.origin==='http://127.0.0.1:8090'
      const surface=home?document.querySelector('canvas[role=img]'):document.getElementById('jarvis-illustration')?.shadowRoot?.querySelector('.orb')
      const box=e.type.startsWith('pointer')&&surface?.getBoundingClientRect()
      const near=box&&Math.hypot(e.clientX-box.x-box.width/2,e.clientY-box.y-box.height/2)<.33*Math.min(box.width,box.height)
      if(now-events.last<(near?420:2200))return
      events.last=now
      events.pending=near?'tickle':events.pending||'activity' 
      if(matchMedia('(prefers-reduced-motion: reduce)').matches)return
      if(location.origin==='http://127.0.0.1:8090')window.dispatchEvent(new Event('jarvis-resonate'))
      else{
        const orb=document.getElementById('jarvis-illustration')?.shadowRoot?.querySelector('.orb')
        orb?.animate([{boxShadow:'0 0 0 0 #aafcffaa'},{boxShadow:'0 0 20px 12px #aafcff55',offset:.28},{boxShadow:'0 0 42px 26px #aafcff00'}],{duration:1100,easing:'ease-out'})
      }
    }
    for(const name of ['pointermove','pointerdown','keydown','wheel'])window.addEventListener(name,touch,{capture:true,passive:true})
  }
  const signal=window.__jarvisActivity.pending
  window.__jarvisActivity.pending=false
  return signal
}
function paint({archive="",version="",frameReport=false,hue,scene,notice,cards=[],icon,state,level=0,index=0,busy='',art=null,morph=null,orbMotion}) {
  if(!document.body)return
  const home=location.origin==='http://127.0.0.1:8090'&&location.pathname==='/'
  let host=document.getElementById('jarvis-illustration')
  const local=state.startsWith('local')
  const slide=scene?.number
  const work=!home&&!local&&typeof busy==='string'?busy.trim().slice(0,48):''
  const active=(home&&notice)||['listen','talk','wait'].includes(state)||local||work
  if(!active){host?.remove();return}
  if(host?.shadowRoot&&!host.shadowRoot.querySelector('canvas.orb')){host.remove();host=null}
  if(!host){
    host=document.createElement('div')
    host.id='jarvis-illustration'
    host.style.cssText='all:initial;position:fixed;inset:0;z-index:2147483647;pointer-events:none'
    document.body.appendChild(host)
    const root=host.attachShadow({mode:'open'})
    root.innerHTML=`<style>
      :host{color-scheme:dark}
      .dock{position:absolute;bottom:calc(2.2vmin + clamp(15px,2.2vmin,29px) + 10px);right:clamp(12px,2.4vw,48px);display:flex;align-items:center;gap:1.5vmin;max-width:90vw}
      .home{left:50%;right:auto;bottom:9%;transform:translateX(-50%)}
      .dock .orb{width:clamp(122px,21vmin,246px);height:auto;display:block;pointer-events:none;filter:drop-shadow(0 2px 4px #001522aa)}
      .home .orb{display:none}
      .cue{display:flex;align-items:center;gap:.65em;border-radius:2em;background:#0c1225ed;border:1px solid #ffffff20;box-shadow:0 4px 18px #0002;color:#f4f8ff;font:600 clamp(14px,2.1vmin,32px)/1.25 Quicksand,sans-serif;padding:.55em 1em;max-width:min(70vw,22em);box-sizing:border-box;overflow-wrap:anywhere}
      .home .cue{font-size:clamp(18px,3vmin,48px);background:transparent;box-shadow:none;border:0;white-space:nowrap}
      .cue span{font:1.6em/1.25 "Noto Color Emoji",emoji}
      .stage{position:absolute;inset:0;overflow:hidden;pointer-events:none}
      .stage div{position:absolute;left:0;top:0;font:clamp(34px,8vmin,136px)/1.2 "Noto Color Emoji",emoji;filter:drop-shadow(0 .08em .15em #02051455)}
      .progress{position:absolute;bottom:3vh;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:7px;padding:10px 15px;border-radius:25px;color:white;background:#0b1122ee;font:600 clamp(15px,2.1vmin,30px)/1.3 Quicksand,sans-serif}
      .progress i{display:block;width:7px;height:7px;background:#ffffff42;border-radius:5px;transition:width .25s}
      .progress i[data-here]{width:20px;background:#72f1df;box-shadow:0 0 8px #52d3ef66}
      .notice{position:absolute;top:9%;left:50%;transform:translateX(-50%);color:#f1ffff;font:600 clamp(15px,2.6vmin,36px)/1.3 Quicksand,sans-serif;text-align:center}
      .progress:empty,.cue[hidden]{display:none}
    </style><div class="notice"></div><div class="progress"></div><div class="stage"></div><div class="dock"><div class="cue" hidden><span></span><div></div></div><canvas width="640" height="640" class="orb" role="img" aria-label="Jarvis"></canvas></div>`
  }
  if(!home&&host?.shadowRoot&&!host.shadowRoot.getElementById('thomos-brand')){
    const mark=document.createElement('div');mark.id='thomos-brand'
    mark.style.cssText='position:fixed;bottom:2.2vmin;right:2.6vmin;z-index:2147483646;font:700 clamp(15px,2.2vmin,29px) Quicksand,sans-serif;letter-spacing:.015em;color:#e3f6ff;text-shadow:0 1px 5px #00111e,0 0 3px #00111e;pointer-events:none;user-select:none'
    mark.innerHTML='Thom<span style="color:#62ecd5">OS</span>'
    const label=document.createElement('span')
    label.style.cssText='margin-left:.48em;font-size:.82em;font-weight:600;color:#b5d6df'
    label.textContent=version
    mark.appendChild(label)
    host.shadowRoot.appendChild(mark)
  }
  if(!home){
    const mark=host.shadowRoot.getElementById('thomos-brand')
    if(mark){
      mark.style.borderLeft=archive?'7px solid #ff999e':''
      mark.style.paddingLeft=archive?'9px':''
      mark.title=archive==='error'?'Recording incomplete':archive?'Local recording':''
    }
  }
  if(home)host.style.zIndex='2147483646'
  const mount=document.fullscreenElement||document.body
  if(host.parentElement!==mount)mount.appendChild(host)
  const root=host.shadowRoot
  const dock=root.querySelector('.dock')
  dock.className=home?'dock home':'dock'
  const orb=root.querySelector('.orb')
  orb.dataset.state=state
  orb.dataset.level=String(level)
  orb.dataset.busy=work
  const message=root.querySelector('.notice')
  const note=notice?(home?notice.icon+' '+notice.title:notice.icon):''
  if(message.textContent!==note)message.textContent=note
  if(home&&!local&&notice&&!['talk','listen','wait'].includes(state)){
    root.querySelector('.dock').style.display='none'
  }else root.querySelector('.dock').style.display=''
  const card=cards[index]||cards[0]
  if(!home)orb.cue={icon:card?.icon||icon||'',motion:card?.motion,beat:card?.beat,art,morph,orbMotion,hue}
  function placeGlyph(node,key){
    if(!/^(?:@[0-9]{1,6}|~[a-f0-9]{8})$/.test(key)){node.textContent=key;return}
    const image=document.createElement('img')
    image.style.cssText='display:inline-block;width:1em;height:1em;object-fit:contain;vertical-align:middle'
    image.alt=''
    image.src='http://127.0.0.1:8090'+(key[0]==='~'?'/online-icon/':'/icon/')+key.slice(1)
    node.replaceChildren(image)
  }
  const symbol=local?'🔒':card?.icon||icon
  const label=local?state:card?.label||''
  const stage=root.querySelector('.stage')
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
  const defaults={'🚀':'launch','✈️':'fly','🦋':'flutter','⚽':'bounce','🌙':'orbit','🪐':'orbit','🌍':'orbit','🐬':'dive','🐋':'dive','🐠':'swim','🚗':'drive','🚂':'drive','⭐':'sparkle','❤️':'pulse','👋':'wave'}
  const motion=defaults[symbol]||'float'
  const cast=local?[]:scene?.actors||(symbol&&home?[{icon:symbol,motion:"float",duration:2800}]:[])
  // When home is already drawing a single shape, avoid layering a second copy.
  const merged=home&&!scene&&cast.length===1
  if(stage.hasAttribute('hidden')!==merged)stage.toggleAttribute('hidden',merged)
  const sceneKey=JSON.stringify([scene?.id,cast,reduced])
  const progress=root.querySelector('.progress')
  const progressKey=JSON.stringify([slide,scene?.id,scene?.paused])
  if(progress.dataset.key!==progressKey){
    progress.dataset.key=progressKey
    progress.replaceChildren()
    if(slide&&!scene.follow){
      progress.textContent=(scene.paused?'Ⅱ  ':'')+scene.label+'  '
      for(let n=1;n<=scene.total;n++){
        const dot=document.createElement('i')
        if(n===slide)dot.dataset.here=''
        progress.append(dot)
      }
      progress.setAttribute('aria-label',scene.label+' '+slide+' / '+scene.total)
    }
  }
  // Sample after the animation callback has applied a pose. Never acknowledge
  // merely inserting a node, or the previous scene during a dissolve.
  function verified(live){
    const id=scene.id,total=cast.length,now=performance.now()
    const report=(visible,issue,ready=false)=>frameReport?{id,visible,total,issue,ready}:ready?id:null
    if(document.hidden||!stage.isConnected)return report(0,'stage hidden')
    if(live&&live.drawn!==sceneKey)return report(0,'awaiting frame')
    const actors=live?.actors||Array.from(stage.children,el=>({el}))
    if(!live&&actors.length!==total){
      delete stage.dataset.key
      return report(0,'restoring static actors')
    }
    const camera=live?.camera
    const focus=live&&['center','nose','exhaust'].includes(camera?.target)&&actors[camera.index??0]?camera.index??0:-1
    const close=focus>=0||live?.zooming
    const issues=new Set(),boxes=[]
    let visible=0,blocked=false,due=0
    const w=innerWidth,h=innerHeight
    const controls=[home?document.querySelector('canvas[role=img]'):orb,progress,message]
      .filter(el=>el&&el.offsetWidth&&el.offsetHeight)
      .map(el=>el.getBoundingClientRect()).filter(r=>r.width<w*.55)
    const overlap=(a,b)=>Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*
      Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top))
    const screen={left:0,top:0,right:w,bottom:h}
    if(stage.checked!==sceneKey){stage.checked=sceneKey;stage.repairs=new Set()}
    const repaired=stage.repairs
    for(const [i,p] of actors.entries()){
      const el=p.el
      const expected=focus<0||focus===i
      // Camera crops are intentional. New or delayed actors only count once
      // their entrance begins. A fully delayed cast must wait for first light.
      if(live&&live.time<p.start&&!live.paused)continue
      if(expected)due++
      const fail=why=>{if(expected){blocked=true;issues.add(why)}}
      if(!el.isConnected){
        if(live)live.world.append(el)
        repaired.add('restored missing actor');fail('restoring actor');continue
      }
      const img=el.querySelector('img')
      if(img&&(!img.complete||!img.naturalWidth)){
        img.since??=now
        if(img.complete||now-img.since>860){
          el.textContent='🖼️'
          el.dataset.substitute='true'
          repaired.add('image unavailable, placeholder shown')
        }
        fail('loading image');continue
      }
      if(el.dataset.substitute)repaired.add('image unavailable, placeholder shown')
      if(!el.textContent.trim()&&!el.querySelector('canvas,img')){
        el.textContent='🖼️';el.dataset.substitute='true';fail('missing artwork');continue
      }
      if(!el.checkVisibility({opacityProperty:true,visibilityProperty:true})||Number(getComputedStyle(el).opacity)<.18){
        fail('waiting for actor');continue
      }
      const r=el.getBoundingClientRect(),area=r.width*r.height
      const clipped=!area||overlap(r,screen)<area*(close ? .08 : .72)
      const covered=controls.find(b=>overlap(r,b)>area*.42)
      const collision=boxes.find(b=>overlap(r,b)>Math.min(area,b.width*b.height)*.85)
      const conflict=covered||collision
      if(clipped||conflict){
        if(!expected)continue
        if(!close&&area){
          // Avoid chasing natural crossings, or second-guessing an explicit
          // stacked layout. Correct persistent overlaps and viewport edges.
          el.conflictSince??=now
          if(clipped||now-el.conflictSince>190&&!live?.paused&&(!collision||!scene.placement)){
            const margin=6
            let dx=Math.max(margin-r.left,Math.min(w-margin-r.right,0))
            let dy=Math.max(margin-r.top,Math.min(h-margin-r.bottom,0))
            if(conflict){
              const options=[[conflict.right+margin-r.left,0],[conflict.left-margin-r.right,0],
                             [0,conflict.bottom+margin-r.top],[0,conflict.top-margin-r.bottom]]
              const free=options.find(([x,y])=>r.left+x>=0&&r.right+x<=w&&r.top+y>=0&&r.bottom+y<=h)
              if(free)[dx,dy]=free
            }
            if((dx||dy)&&(el.attempts||0)<4){
              el.attempts=(el.attempts||0)+1
              el.shiftX=(el.shiftX||0)+dx;el.shiftY=(el.shiftY||0)+dy
              el.style.translate=el.shiftX+'px '+el.shiftY+'px'
              repaired.add('adjusted actor placement')
            }
          }
        }
        fail(clipped?'actor outside frame':'actor obscured')
        continue
      }
      el.conflictSince=null
      boxes.push(r)
      visible++
    }
    const ready=due>0&&visible>0&&!blocked&&actors.length===total
    return report(visible,[...issues,...repaired].join(', ')||(!ready?'awaiting actor':''),ready)
  }
  if((scene?.placement||scene?.automatic||slide)&&reduced){
    stage.live=null
    if(stage.dataset.key!==sceneKey){
      stage.dataset.key=sceneKey
      stage.replaceChildren()
      for(const [i,a] of cast.entries()){
        const el=document.createElement("div")
        placeGlyph(el,a.icon)
        const [x,y,size]=a.pin||[(i+1)*100/(cast.length+1),50,8]
        Object.assign(el.style,{left:x+"%",top:y+"%",fontSize:size+"vmin",transform:"translate(-50%,-50%)",zIndex:String(a.z??i+1)})
        stage.append(el)
      }
    }
    root.querySelector(".cue").hidden=true
    return verified(null)
  }
  if((slide||home&&scene?.actors?.length)&&!reduced){
    if(!stage.live){
      stage.replaceChildren();delete stage.dataset.key
      const tau=Math.PI*2,clamp=n=>Math.max(0,Math.min(1,n))
      const ease=n=>clamp(n)**2*(3-2*clamp(n))
      // Transform only the scene. The dock, progress, notice and home orb
      // remain in screen space, including during camera moves between slides.
      const world=document.createElement('section')
      world.style.cssText='position:absolute;inset:0;transform-origin:0 0'
      stage.append(world)
      const sky=document.createElement('canvas')
      sky.width=1200;sky.height=760
      sky.style.cssText='position:absolute;inset:0;width:100%;height:100%;transition:opacity .9s;opacity:0'
      world.append(sky)
      const skyCtx=sky.getContext('2d')
      for(let i=0;i<450;i++){
        const x=Math.random()*1200,y=Math.random()*760
        skyCtx.fillStyle='rgba(189,222,255,'+(.15+Math.random()*.65)+')'
        skyCtx.beginPath();skyCtx.arc(x,y,.25+Math.random()**4*1.35,0,tau);skyCtx.fill()
      }
      const drift=sky.animate([{transform:'scale(1.03)'},{transform:'scale(1.11) translateX(-3%)'}],{duration:39000,iterations:Infinity,direction:'alternate',easing:'ease-in-out'})
      // Guides share the actors' coordinate space and update on a scene change.
      const ns='http://www.w3.org/2000/svg'
      const guides=document.createElementNS(ns,'svg')
      guides.style.cssText='position:absolute;inset:0;width:100%;height:100%;overflow:visible'
      world.append(guides)
      function guideScene(actors,topic){
        guides.replaceChildren()
        function line(points,color,width=2){
          const stroke=document.createElementNS(ns,'polyline')
          stroke.setAttribute('points',points.map(pt=>pt.join(',')).join(' '))
          stroke.setAttribute('fill','none')
          stroke.setAttribute('stroke',color)
          stroke.setAttribute('stroke-width',width)
          stroke.setAttribute('vector-effect','non-scaling-stroke')
          stroke.setAttribute('pathLength','1')
          stroke.style.strokeDasharray='1'
          guides.append(stroke)
          stroke.animate([{strokeDashoffset:'1'},{strokeDashoffset:'0'}],{duration:1900,easing:'ease-out',fill:'both'})
        }
        guides.setAttribute('viewBox','0 0 100 100')
        guides.setAttribute('preserveAspectRatio','none')
        if(topic==='sky'){
          if(actors.some(p=>p.icon==='🔵'))line([[21,24],[48,45]],'#fff4c888',3)
          for(const p of actors.slice(1))line(p.path,p.icon==='🟠'?'#ffac59aa':p.icon==='🔵'?'#56caffaa':'#fff4c8aa',3)
        }else if(topic==='orbit'&&actors.some(p=>p.motion==='orbit')){
          guides.removeAttribute('viewBox')
          const ring=document.createElementNS(ns,'circle')
          ring.style.cssText='cx:50%;cy:50%;r:35.6vmin;fill:none;stroke:#8fdcff55;stroke-width:1.5;stroke-dasharray:5 7'
          guides.append(ring)
        }
      }
      const live=stage.live={actors:[],time:0,prev:performance.now(),sky,drift,world}
      let view={x:.5,y:.5,z:1},from=view,shot='',cut=0
      function frameCamera(w,h){
        const camera=live.camera
        const actor=live.actors[camera?.index??0]
        const target=actor&&['nose','exhaust','center'].includes(camera?.target)?camera.target:'wide'
        const z=target==='wide'?1:Math.max(1,Math.min(5,Number(camera.zoom)||2.2))
        const key=target==='wide'?target:[target,actor.n,actor.icon,z].join(':')
        if(key!==shot){
          shot=key;cut=live.time;from=view
          if(target!=='wide')for(const {el} of live.actors){
            el.style.translate='';el.shiftX=el.shiftY=el.attempts=0
          }
        }
        let x=.5,y=.5
        if(target!=='wide'){
          x=actor.position[0]/w;y=actor.position[1]/h
          // The custom ship points straight up in its 480px texture.
          // Rotate the plume/nose from that local frame into scene space.
          if(actor.icon==='🚀'&&target!=='center'){
            const offset=(target==='nose'?-164:145)*.16*Math.min(w,h)*actor.scale/480
            x-=Math.sin(actor.rotation)*offset/w
            y+=Math.cos(actor.rotation)*offset/h
          }
        }
        const blend=ease((live.time-cut)/(target==='wide'?950:780))
        view={x:from.x+(x-from.x)*blend,y:from.y+(y-from.y)*blend,z:from.z+(z-from.z)*blend}
        const tx=w*(.5-view.x*view.z),ty=h*(.5-view.y*view.z)
        live.zooming=target!=='wide'||blend<1&&(from.z!==1||from.x!==.5||from.y!==.5)
        world.style.transform=target==='wide'&&blend===1?'none':
          'translate3d('+tx+'px,'+ty+'px,0) scale('+view.z+')'
      }
      function artwork(icon){
        const el=document.createElement('div')
        el.style.cssText='position:absolute;left:0;top:0;will-change:transform;line-height:1;filter:none'
        el.setAttribute('aria-label',icon)
        const globe='🌍🌏🌎'.includes(icon),saturn=icon==='🪐',moon=['🌕','🌙','🌑'].includes(icon)
        if(!globe&&!moon&&!saturn&&icon!=='🚀'){
          placeGlyph(el,icon)
          return el
        }
        const c=document.createElement('canvas')
        const width=saturn?43:globe?31:moon?11:16
        c.width=c.height=480
        c.style.cssText='display:block;width:'+width+'vmin;height:'+width+'vmin'
        el.append(c)
        const g=c.getContext('2d')
        g.translate(240,240)
        if(icon==='🚀'){
          function shape(d,color){g.fillStyle=color;g.fill(new Path2D(d))}
          shape('M-27 70 Q-95 205 0 231 Q95 205 27 70','#ff974333')
          shape('M-23 70 Q-48 140 0 202 Q48 140 23 70','#ff9652')
          shape('M-16 70 Q-34 120 0 172 Q34 120 16 70','#fff7bf')
          shape('M-37 -23 Q-97 18 -82 103 L-20 55 L20 55 L82 103 Q97 18 37 -23','#ff595a')
          shape('M-33 38 L-28 89 H28 L33 38','#7288a9')
          const metal=g.createLinearGradient(-57,0,57,0)
          metal.addColorStop(0,'#bcdaf9');metal.addColorStop(.32,'white');metal.addColorStop(1,'#7799c1')
          shape('M0 -185 Q-87 -108 -40 62 H40 Q87 -108 0 -185',metal)
          shape('M0 -185 Q-30 -154 -39 -117 H39 Q30 -154 0 -185','#fc5650')
          for(const [r,col] of [[33,'#6883a5'],[26,'#0d315c'],[21,'#3facd3']]){
            g.beginPath();g.arc(0,-45,r,0,tau);g.fillStyle=col;g.fill()
          }
          g.beginPath();g.arc(-6,-52,7,0,tau);g.fillStyle='#dffbff';g.fill()
          return el
        }
        const R=saturn?112:185
        function rings(front){
          g.save();g.rotate(-.36)
          for(let i=138;i<=229;i+=2){
            if(i>193&&i<201)continue
            g.strokeStyle='rgba(255,210,155,'+(.35+.47*Math.sin(i*2)**2)+')'
            g.lineWidth=1.65;g.beginPath();g.ellipse(0,0,i,i*.255,0,front?0:Math.PI,front?Math.PI:tau);g.stroke()
          }
          g.restore()
        }
        if(saturn)rings(false)
        const img=g.createImageData(R*2,R*2)
        for(let j=0;j<R*2;j++)for(let i=0;i<R*2;i++){
          const x=(i-R)/R,y=(j-R)/R,q=1-x*x-y*y
          if(q<0)continue
          const z=Math.sqrt(q),a=Math.atan2(x,z),b=Math.asin(y)
          const lum=.16+.86*clamp(.48*z-.77*x-.42*y)
          const rim=(1-z)**3
          const wave=(u,v)=>Math.sin(3*u+Math.sin(v*4))+Math.cos(5*v-u)+.46*Math.sin(9*u+7*v)+.18*Math.cos(23*u-11*v)+.09*Math.sin(39*u+33*v)
          let rgb
          if(saturn){
            const u=y+.3*x,band=12*Math.cos(32*u)+6*Math.sin(72*u)+2*Math.sin(131*u)
            rgb=[253+band,194+band,126+band]
          }else if(moon){
            const dust=wave(a*2,b*2)*12+wave(a*6,b*7)*5
            rgb=[201+dust,207+dust,226+dust]
          }else{
            const land=wave(a+.46,b+.16)
            rgb=land>.48?[72+land*22,180+land*12,146]:[13,98+land*10,201+land*17]
            const cloud=clamp((wave(a*1.5+b,b*3.8)-1.1)*.73)
            rgb=rgb.map(v=>v+(255-v)*cloud)
          }
          const k=4*(i+2*R*j)
          for(let m=0;m<3;m++)img.data[k+m]=rgb[m]*lum+rim*(globe?[44,124,172][m]:52)
          img.data[k+3]=255
        }
        const surface=document.createElement('canvas')
        surface.width=surface.height=R*2
        surface.getContext('2d').putImageData(img,0,0)
        g.shadowBlur=globe?27:13;g.shadowColor=globe?'#40caff99':'#ffc7a455'
        g.drawImage(surface,-R,-R)
        g.shadowBlur=0
        if(saturn)rings(true)
        return el
      }
      // Sample spline by distance so a tight cluster of control points won't stall the flight.
      function route(points,w,h){
        const pts=points.map(([x,y])=>[x*w/100,y*h/100])
        const samples=[]
        let length=0
        for(let k=0;k<pts.length-1;k++)for(let j=0;j<=32;j++){
          const f=j/32
          const xy=[0,1].map(m=>{
            const [a,b,c,d]=[-1,0,1,2].map(i=>pts[Math.min(pts.length-1,Math.max(0,k+i))][m])
            return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
          })
          const prev=samples.at(-1)
          if(prev)length+=Math.hypot(xy[0]-prev.xy[0],xy[1]-prev.xy[1])
          samples.push({xy,length})
        }
        return t=>{
          const distance=clamp(t)*length
          const i=samples.findIndex(p=>p.length>=distance)
          const a=samples[Math.max(0,i-1)],b=samples[i]
          const f=(distance-a.length)/(b.length-a.length||1)
          return a.xy.map((v,m)=>v+(b.xy[m]-v)*f)
        }
      }
      // Use scene time for both sides of a dissolve. A paused scene freezes
      // the outgoing layers as well, and a quick back-step can reclaim them.
      const leaving=new Set(),fadeMs=680
      live.configure=(actors,number,paused)=>{
        const remaining=new Set(live.actors)
        const replay=number&&number===live.number&&live.cast===JSON.stringify(actors)
        live.number=number;live.cast=JSON.stringify(actors)
        live.actors=actors.map((spec,n)=>{
          const signature=JSON.stringify(spec)
          const old=[...remaining].find(p=>p.signature===signature)||
                    [...remaining,...leaving].find(p=>p.icon===spec.icon)
          remaining.delete(old)
          leaving.delete(old)
          const el=old?.el||artwork(spec.icon)
          if(!old){el.style.opacity=0;world.append(el)}
          el.style.translate=''
          el.shiftX=el.shiftY=el.attempts=0;el.conflictSince=null
          el.style.zIndex=String(spec.z??n+1)
          const keep=old?.signature===signature&&!replay
          const start=keep?old.start:live.time+(spec.delay||0)
          const fixed=keep&&old.n===n&&(spec.path?.length||spec.pin||['launch','fly','drive','bounce'].includes(spec.motion))
          const pose=!paused&&!fixed&&old?.position&&{xy:old.position,rotation:old.rotation,scale:old.scale}
          return {...spec,el,start,n,signature,pose,change:Math.max(start,live.time),
            opacity:paused?1:Number(el.style.opacity),fade:live.actors.length?fadeMs:400}
        })
        if(paused){
          for(const p of [...remaining,...leaving])p.el.remove()
          remaining.clear();leaving.clear()
        }
        for(const p of remaining){
          p.opacity=Number(p.el.style.opacity)
          p.change=live.time
          leaving.add(p)
        }
        guideScene(actors,live.topic)
        sky.style.opacity=actors.some(a=>['🚀','🌍','🌎','🌏','🌙','🌕','🪐','⭐'].includes(a.icon))?'1':'0'
      }
      function frame(now){
        if(!stage.isConnected||stage.live!==live)return
        requestAnimationFrame(frame)
        if(!live.paused)live.time+=Math.min(65,now-live.prev)
        live.prev=now
        if((live.paused&&!live.redraw)||document.hidden||stage.hidden)return
        live.redraw=false
        const w=innerWidth,h=innerHeight,m=Math.min(w,h),actors=live.actors
        for(const p of leaving){
          const mix=ease((live.time-p.change)/fadeMs)
          p.el.style.opacity=p.opacity*(1-mix)
          if(mix===1){p.el.remove();leaving.delete(p)}
        }
        const anchor=actors.find(p=>p.motion==='float')
        const stationary=actors.filter(p=>['float','pulse','sparkle','wave'].includes(p.motion)&&!p.path?.length)
        for(const p of actors){
          const age=Math.max(0,live.time-p.start),t=clamp(age/p.duration),s=age/1000
          const phase=tau*age/Math.max(2200,p.duration)+p.n*1.23
          let x=w*.5,y=h*.5,scale=1,rotation=0
          const slot=stationary.indexOf(p)
          if(slot>=0&&stationary.length>1){
            x=w*.5+(slot%3-(Math.min(3,stationary.length)-1)/2)*m*(slide?.24:.11)
            y=h*.5+(stationary.length>3?(slot<3?-1:1)*m*(slide?.17:.06):0)
          }
          if(p.path?.length>=2){
            if(p.w!==w||p.h!==h){p.route=route(p.path,w,h);p.w=w;p.h=h}
            const q=t*(2-t)*.32+t*.68
            ;[x,y]=p.route(q)
            const a=p.route(Math.max(0,q-.015)),b=p.route(Math.min(1,q+.015))
            if(Math.hypot(b[0]-a[0],b[1]-a[1])>.01){
              const angle=Math.atan2(b[1]-a[1],b[0]-a[0])
              if(p.icon==='🚀')rotation=angle+Math.PI/2
              if(p.motion==='fly')rotation=angle+Math.PI/4
            }
          }else switch(p.motion){
            case 'orbit':{
              const centre=anchor?.position||[w*.5,h*.5]
              const angle=phase*.54
              const radius=Math.min(m*.356,centre[0]-.08*m,w-centre[0]-.08*m,centre[1]-.08*m,h-centre[1]-.08*m)
              x=centre[0]+radius*Math.cos(angle);y=centre[1]+radius*Math.sin(angle)
              scale=.94+.12*Math.sin(angle);break
            }
            case 'launch':x=w*(.27+.53*t*t);y=h*(.68-.53*t);rotation=Math.atan2(1.06*w*t,.53*h);break
            case 'fly':x=w*(.12+.76*t);y=h*(.64-.31*Math.sin(t*Math.PI));rotation=.7-.6*Math.cos(Math.PI*t);break
            case 'flutter':x=w*(.5-.32*Math.cos(phase*.62));y=h*(.5+.2*Math.sin(phase*1.24));rotation=.22*Math.sin(phase*3);scale=.92+.1*Math.cos(phase*8);break
            case 'bounce':{
              const q=t*4,j=Math.floor(q),u=q-j
              x=w*(.13+.74*t);y=h*(.77-.56*.57**j*4*u*(1-u));rotation=t*9;break
            }
            case 'dive':case 'swim':case 'drive':x=w*(.89-.78*t);y=h*(p.motion==='drive'?.73:p.motion==='dive'?.72-.43*Math.sin(t*tau)**2:.55+.13*Math.sin(phase));break
            case 'wave':rotation=.32*Math.sin(phase*3);break
            case 'pulse':case 'sparkle':scale=1+.13*Math.sin(phase*2);break
          }
          if(p.motion!=='bounce'&&p.motion!=='drive'&&p.motion!=='orbit'){
            y+=m*.009*Math.sin(s*1.5+p.n)
            rotation+=.023*Math.sin(s*1.1+p.n)
          }
          if(p.pin){
            const [px,py,diameter]=p.pin
            x=w*px/100;y=h*py/100
            const nativeWidth=p.el.firstElementChild?.tagName==='CANVAS'?parseFloat(p.el.firstElementChild.style.width)*m/100:Math.max(34,Math.min(136,.08*m))
            scale=diameter*m/100/nativeWidth
          }
          const elapsed=live.time-p.change
          if(p.pose){
            const blend=ease(elapsed/740),old=p.pose
            x=old.xy[0]+blend*(x-old.xy[0]);y=old.xy[1]+blend*(y-old.xy[1])
            const delta=rotation-old.rotation
            rotation=old.rotation+blend*Math.atan2(Math.sin(delta),Math.cos(delta))
            scale=old.scale+blend*(scale-old.scale)
            if(blend===1)p.pose=null
          }
          p.position=[x,y]
          p.rotation=rotation;p.scale=scale
          p.el.style.opacity=p.opacity+(1-p.opacity)*ease(elapsed/p.fade)
          p.el.style.transform='translate3d('+x+'px,'+y+'px,0) translate(-50%,-50%) rotate('+rotation+'rad) scale('+scale+')'
        }
        frameCamera(w,h)
        live.drawn=live.key
      }
      requestAnimationFrame(frame)
    }
    const live=stage.live
    live.camera=scene.camera
    live.topic=scene.topic
    if(live.key!==sceneKey){live.key=sceneKey;live.configure(cast,slide,scene.paused);live.redraw=true}
    if(live.paused!==scene.paused){
      for(const anim of live.world.querySelector('svg')?.getAnimations({subtree:true})||[]){
        if(scene.paused)anim.pause();else if(anim.playState==='paused')anim.play()
      }
      live.paused=scene.paused
      if(live.paused)live.drift.pause();else live.drift.play()
    }
    root.querySelector('.cue').hidden=true
    return verified(live)
  }
  if(stage.live){
    stage.live=null;stage.replaceChildren();delete stage.dataset.key;delete host.dataset.key
  }
  if(stage.dataset.key!==sceneKey){
    stage.dataset.key=sceneKey
    stage.replaceChildren()
    if(!reduced)for(const actor of cast){
      const sprite=document.createElement('div')
      placeGlyph(sprite,actor.icon)
      stage.appendChild(sprite)
      const path=actor.path||[]
      const frames=[]
      for(let i=0;i<=90;i++){
        const t=i/90,u=t*Math.PI*2
        let x=50,y=home?50:79,s=1,r=0
        if(path.length>=2){
          // Interpolate through the supplied waypoints with continuous tangents.
          const q=t*(path.length-1),k=Math.min(path.length-2,Math.floor(q)),f=q-k
          const sample=axis=>{
            const [a,b,c,d]=[-1,0,1,2].map(j=>path[Math.min(path.length-1,Math.max(0,k+j))][axis])
            return Math.max(7,Math.min(93,b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))))
          }
          x=sample(0);y=sample(1)
        }else switch(actor.motion){
          case 'launch':x=14+71*t*t;y=84-70*t;r=-28+49*t;s=.72+.42*Math.sin(u/2);break
          case 'fly':x=8+84*t;y=62-33*Math.sin(u/2);r=25-28*Math.cos(u/2);break
          case 'orbit':x=50+32*Math.sin(u);y=50+29*Math.cos(u);s=.9+.24*Math.cos(u);break
          case 'flutter':x=50-33*Math.cos(u);y=48+18*Math.sin(2*u)+3*Math.cos(5*u);r=18*Math.sin(4*u);s=.9+.14*Math.cos(10*u);break
          case 'bounce':{
            const n=t*3.5,j=Math.floor(n),p=n-j
            x=12+76*t;y=80-54*Math.pow(.54,j)*4*p*(1-p);r=t*530;break
          }
          case 'dive':x=87-74*t;y=75-47*Math.abs(Math.sin(u));r=42*Math.sin(2*u);break
          case 'swim':x=90-80*t;y=59+12*Math.sin(2*u);r=-12*Math.cos(2*u);break
          case 'drive':x=90-80*t;y=74+.65*Math.sin(9*u);break
          case 'pulse':s=1+.24*Math.pow(Math.sin(u*2),6);break
          case 'wave':r=22*Math.sin(4*u);break
          case 'sparkle':y=78-54*t;s=.95+.23*Math.sin(u*4);r=35*Math.sin(u);break
          default:y=(home?50:77)+1.4*Math.cos(2*u);r=6*Math.sin(u)
        }
        const fade=slide?Math.min(1,t*10):Math.min(1,t*10,(1-t)*8)
        frames.push({transform:'translate('+x+'vw,'+y+'vh) translate(-50%,-50%) rotate('+r+'deg) scale('+s*(.65+.35*fade)+')',opacity:fade})
      }
      sprite.animate(frames,{duration:actor.duration,delay:actor.delay||0,fill:'both'})
    }
  }

  const cue=root.querySelector('.cue')
  const badge=(!home&&!local)||merged?'':scene?(reduced?scene.actors.map(a=>a.icon).join(''):''):home&&!reduced?'':symbol
  const key=JSON.stringify([badge,label,scene?.id])
  if(host.dataset.key===key)return slide&&!document.hidden?scene.id:null
  host.dataset.key=key
  cue.hidden=(!home&&!local)|| (scene?!badge:!badge&&!label)
  const glyph=cue.querySelector('span')
  if(scene&&reduced&&badge){
    glyph.replaceChildren()
    for(const a of scene.actors){
      const item=document.createElement('b')
      placeGlyph(item,a.icon)
      glyph.append(item)
    }
  }else placeGlyph(glyph,badge)
  cue.querySelector('div').textContent=scene?'':label
  if(!cue.hidden&&!matchMedia('(prefers-reduced-motion: reduce)').matches)
    cue.animate([{opacity:0,transform:'translateY(4px)'},{opacity:1,transform:'none'}],{duration:150})
  return slide&&!document.hidden?scene.id:null
}
const fs=require('node:fs')
// External pages use the same packaged renderer with a small viewport.
 // No page content or model text is evaluated as code.
const homeSource=fs.readFileSync(require('path').join(__dirname,'home.html'),'utf8')
const appVersion=homeSource.match(/id="thomos-version"[^>]*>(v[0-9]+)</)?.[1]||''
const sharedSource=homeSource.split('<script>')[1].split('</script>')[0]
const dockSource="()=>{const host=document.getElementById('jarvis-illustration');const dock=host?.shadowRoot?.querySelector('.dock:not(.home) canvas.orb');if(!dock||dock.dataset.running)return;dock.dataset.running='1';"+
  sharedSource.replace('const embedded=false','const embedded=true').replace("const canvas=document.querySelector('canvas')","const canvas=dock")+"\n}"
const graphics=new Map()
async function dockArt(token){
  const name=token?.slice(1)
  if(!token||!(/^(?:@[0-9]{1,6}|~[a-f0-9]{8}|\^[a-f0-9]{12})$/.test(token)))return null
  if(graphics.has(token))return graphics.get(token)
  const route=token[0]==='^'?'outline':token[0]==='@'?'icon':'online-icon'
  const response=await fetch('http://127.0.0.1:8090/'+route+'/'+name,{signal:AbortSignal.timeout(700)})
  if(!response.ok)return null
  const graphic=route==='outline'?await response.json():'data:image/svg+xml;base64,'+Buffer.from(await response.arrayBuffer()).toString('base64')
  if(graphics.size>=32)graphics.delete(graphics.keys().next().value)
  graphics.set(token,graphic)
  return graphic
}
const feedback=process.env.XDG_RUNTIME_DIR+'/jarvis-view'
function describe(){
  if(document.hidden || !/^https?:$/.test(location.protocol))return null
  if(location.origin==='http://127.0.0.1:8091')return {screen:'feedback board'}
  if(location.origin==='http://127.0.0.1:8090')return {screen:location.pathname==='/chart'?'chart':'home'}
  const preview=location.origin==='http://127.0.0.1:8080'
  const screen=preview?'local preview':location.hostname.slice(0,70)
  if(document.querySelector('input[type=password],input[autocomplete*=one-time-code],input[autocomplete*=cc-]'))
    return {screen,private:true}
  // Observe transient status elements between samples. Keep only the fact of a change.
  if(!window.__voiceChanges){
    const signals=window.__voiceChanges={until:0}
    new MutationObserver(records=>{
      if(document.hidden)return
      for(const r of records){
        if(r.target.closest?.('[role=alert],[role=status]')||[...r.addedNodes].some(el=>el.matches?.('[role=alert],[role=status]'))){
          signals.until=performance.now()+1700
          break
        }
      }
    }).observe(document.body,{subtree:true,childList:true,characterData:true})
  }
  const clean=s=>s.replace(/https?:\/\/\S+|\S+@\S+|[\w-]{24,}|\d{5,}/gi,'…').replace(/\s+/g,' ').trim().slice(0,42)
  function labels(selector,max){
    const list=[]
    for(const el of document.querySelectorAll(selector)){
      if(el.isContentEditable || el.querySelector('input,textarea,[contenteditable]'))continue
      const r=el.getBoundingClientRect()
      if(!r.width||!r.height||r.bottom<=0||r.top>=innerHeight||r.right<=0||r.left>=innerWidth||!el.checkVisibility({visibilityProperty:true,opacityProperty:true}))continue
      const label=clean(el.innerText||el.getAttribute('aria-label')||'')
      if(label&&!list.includes(label))list.push(label)
      if(list.length===max)break
    }
    return list
  }
  // Keep the local preview receipt ahead of text, which may be truncated.
  const render=preview?{
    document:Math.round(performance.timeOrigin),
    ready:document.readyState==='complete',
    painted:performance.getEntriesByType('paint').some(e=>e.name==='first-contentful-paint'),
    overflow:document.documentElement.scrollWidth>innerWidth+4
  }:undefined
  const zoom=Math.round((parseFloat(getComputedStyle(document.body).zoom)||1)*100)
  return {screen,render,zoom,changed:window.__voiceChanges.until>performance.now()?'status changed':undefined,
    title:clean(document.title),notice:labels('[role=alert],[role=status]',2),
    headings:labels('h1,h2,[role=heading]',2),buttons:labels('button,[role=button],[role=tab][aria-selected=true]',3)}
}
function monitor(page){
  const issues=new Set()
  const add=issue=>{
    if(page.url().startsWith('http://127.0.0.1:8080/')&&issues.size<4)issues.add(issue)
  }
  page.on('framenavigated',frame=>{if(frame===page.mainFrame())issues.clear()})
  page.on('pageerror',err=>add(['TypeError','ReferenceError','SyntaxError','RangeError'].includes(err.name)?err.name:'script error'))
  page.on('console',msg=>{if(msg.type()==='error')add('console error')})
  page.on('response',res=>{if(res.status()>=400&&!res.url().endsWith('/favicon.ico'))add(res.request().resourceType()+' HTTP '+res.status())})
  page.on('requestfailed',req=>{if(req.failure()?.errorText!=='net::ERR_ABORTED')add(req.resourceType()+' failed')})
  return issues
}
// Panels are only ever drawn over the trusted local home document.
function drawWindows(state){
  if(location.origin!=='http://127.0.0.1:8090'||(state&&document.hidden))return false
  let host=document.getElementById('jarvis-windows')
  if(!state){host?.remove();return true}
  if(!host){
    host=document.createElement('div')
    host.id='jarvis-windows'
    host.style.cssText='position:fixed;inset:0;pointer-events:none;z-index:100'
    document.body.append(host)
    host.attachShadow({mode:'open'}).innerHTML=`<style>
      article{box-sizing:border-box;position:absolute;display:flex;flex-direction:column;overflow:hidden;border-radius:clamp(12px,2.2vmin,36px);background:#0d1423;border:1px solid #b3cdf540;color:#d2e1fa;box-shadow:0 1.8vmin 7vmin #0008;transition:top .55s,left .55s,width .55s,height .55s,opacity .4s,border-color .4s;animation:arrive .42s ease-out}
      article.current{border-color:#84f7e3a0;box-shadow:0 0 3vmin #43b9db1c,0 1.8vmin 7vmin #0008}
      header{display:flex;flex-shrink:0;align-items:center;padding:0 1.8vmin;height:clamp(30px,5vmin,72px);gap:1.2vmin;font:600 clamp(12px,1.75vmin,30px) Quicksand,sans-serif;white-space:nowrap;overflow:hidden}
      header svg{width:1.4em;flex:none;color:#a4b8da}
      .current header svg{color:#7cf4db}
      header span{overflow:hidden;text-overflow:ellipsis}
      iframe{border:0;background:black;pointer-events:auto}
      iframe,img,pre{min-height:0;flex:1;width:100%;margin:0;box-sizing:border-box}
      img{object-position:top center;object-fit:contain}
      pre{padding:2vmin;overflow:hidden;background:#090f1b;color:#9eeed5;white-space:pre-wrap;overflow-wrap:anywhere;font:clamp(12px,1.85vmin,32px)/1.65 monospace}
      @keyframes arrive{from{opacity:0;transform:scale(.96)}}
      @media(prefers-reduced-motion:reduce){article{transition:none;animation:none}}
    </style>`
  }
  const root=host.shadowRoot
  for(const old of root.querySelectorAll('article'))if(!state.panels.some(p=>p.id===old.id))old.remove()
  for(const p of state.panels){
    let panel=root.getElementById(p.id)
    const kind=p.terminal||p.failure?'pre':/^[A-Za-z0-9_-]{11}$/.test(p.youtube||'')?'iframe':'img'
    if(!panel){
      panel=document.createElement('article');panel.id=p.id
      panel.append(document.createElement('header'),document.createElement(kind));root.append(panel)
    }
    if(panel.lastChild.localName!==kind)panel.lastChild.replaceWith(document.createElement(kind))
    const header=panel.firstChild
    const role=p.failure?'error':p.terminal?'terminal':'web'
    if(header.dataset.icon!==role||header._badge!==p.favicon){
      header._badge=p.favicon
      header.dataset.icon=role
      const glyph={
        terminal:'<rect x="2" y="4" width="20" height="16" rx="4"/><path d="m6 9 3 3-3 3m6 0h5"/>',
        web:'<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
        error:'<path d="M10 4q2-3 4 0l8 14q1 3-2 3H4q-3 0-2-3zM12 9v5m0 3v.1"/>'
      }[role]
      header.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="1.8">'+glyph+'</svg><span></span>'
    }
    if(role==='web'&&p.favicon&&header.firstChild.localName==='svg'&&/^data:image\/(png|svg\+xml);base64,/.test(p.favicon)){
      const icon=new Image();icon.alt='';icon.style='flex:none;width:1.37em;height:1.37em;object-fit:contain;background:#f8fcff;border-radius:22%;padding:2px'
      icon.onload=()=>{if(header.dataset.icon===role&&header._badge===p.favicon)header.firstChild.replaceWith(icon)}
      icon.src=p.favicon
    }
    const caption=(state.panels.indexOf(p)+1)+' · '+p.title
    if(header.lastChild.textContent!==caption)header.lastChild.textContent=caption
    panel.style.zIndex=String(p.z??state.panels.indexOf(p)+1)
    panel.className=p.id===state.current?'current':''
    const [x,y,w,h]=p.box
    Object.assign(panel.style,{left:x+'%',top:y+'%',width:w+'%',height:h+'%',opacity:!state.focus||p.id===state.focus?'1':'.67'})
    const body=panel.lastChild
    if(kind==='iframe'){
      const origin='https://www.youtube-nocookie.com'
      if(!body.hasAttribute('src')){
        body.title='YouTube'
        body.allow='autoplay; encrypted-media; fullscreen; picture-in-picture'
        body.referrerPolicy='strict-origin-when-cross-origin'
        body.src=origin+'/embed/'+p.youtube+'?enablejsapi=1&playsinline=1&autoplay=1&origin='+encodeURIComponent(location.origin)
      }
      if(p.videoCommand&&body.dataset.sent!==p.videoCommand[0]){
        const func={video_play:'playVideo',video_pause:'pauseVideo',video_mute:'mute',video_unmute:'unMute'}[p.videoCommand[1]]
        if(func)body.contentWindow.postMessage(JSON.stringify({event:'command',func,args:[]}),origin)
        body.dataset.sent=p.videoCommand[0]
      }
    }else if(kind==='pre'){
      body.textContent=p.failure||p.terminal
      body.style.fontSize=(1.85*p.zoom)+'vmin'
      body.scrollTop=Math.max(0,p.scroll||0)*body.clientHeight*.7
    }else if(p.frame)body.src='data:image/jpeg;base64,'+p.frame
  }
  return true
}
function panelLayout(state,width,height){
  const n=state.panels.length
  const vertical=width<height
  let other=0
  for(const [i,p] of state.panels.entries()){
    const cols=n===1||vertical&&n===2?1:2
    const rows=Math.ceil(n/cols)
    if(!state.focus&&p.bounds)p.box=p.bounds.slice()
    else if(n===1)p.box=[10,6,80,87]
    else if(state.focus){
      const main=p.id===state.focus
      const slot=other
      if(!main)other++
      p.box=vertical?(main?[4,4,92,65]:[4+94*slot/(n-1),72,94/(n-1)-2,23]):
        (main?[3,6,71,88]:[76,6+90*slot/(n-1),21,90/(n-1)-2])
    }else if(state.layout==='wide_top'||state.layout==='wide_bottom'){
      const top=state.layout==='wide_top'
      const span=96/(n-1)
      p.box=i?[3+(i-1)*span,top?58:5,span-2,37]:[3,top?5:44,94,51]
    }else if(state.layout==='stack'){
      p.box=[5+8*i,5+8*i,90-8*(n-1),90-8*(n-1)]
    }else if(state.layout==='columns'){
      p.box=[3+i*96/n,6,96/n-2,88]
    }else if(state.layout==='rows'){
      p.box=[3,5+i*92/n,94,92/n-2]
    }else{
      const extra=n===3&&i===2
      p.box=[3+i%cols*48,6+Math.floor(i/cols)*90/rows,extra?94:96/cols-2,90/rows-2]
    }
  }
}
function panelSize(panel,w,h,dpr=1){
  const header=Math.min(72,Math.max(30,.05*Math.min(w,h)))
  const innerW=Math.max(1,panel.box[2]*w/100-2)
  const innerH=Math.max(1,panel.box[3]*h/100-2-header)
  // A single scale preserves the panel ratio at every zoom, including the narrow rail.
  const density=panel.chart?Math.max(1,Math.min(2,Math.max(w,h)/1920)):1
  const scale=Math.max(240/innerW,140/innerH,1/(density*panel.zoom))
  const width=Math.round(innerW*scale), height=Math.round(innerH*scale)
  const deviceScaleFactor=Math.min(dpr/scale,Math.sqrt(6400000/(width*height)))
  return {width,height,deviceScaleFactor}
}
function windowRenderer(context){
  const folder=process.env.XDG_RUNTIME_DIR
  const file=folder+'/jarvis-panels'
  const sessions=new Map()
  let busy=false,next=0,previous='',owner=null,cleaned=null
  async function release(id){
    const entry=sessions.get(id)
    sessions.delete(id)
    if(!entry)return
    await entry.cdp.send('Emulation.clearDeviceMetricsOverride').catch(()=>{})
    await entry.cdp.detach().catch(()=>{})
  }
  async function capture(panel,w,h,dpr,changed,selected){
    if(panel.terminal||panel.youtube)return
    const chartUrl='http://127.0.0.1:8090/chart'+(panel.chart_id?'?chart='+panel.chart_id:'')
    try{
      let entry=sessions.get(panel.id)
      if(!entry){
        for(const tab of context.pages()){
          if(tab.url().startsWith('http://127.0.0.1:8090/')&&!(panel.chart&&tab.url()===chartUrl))continue
          const cdp=await context.newCDPSession(tab)
          const {targetInfo}=await cdp.send('Target.getTargetInfo')
          if(targetInfo.targetId===panel.id){
            entry={tab,cdp};sessions.set(panel.id,entry);break
          }
          await cdp.detach()
        }
      }
      if(!entry)throw Error('Page unavailable')
      if(!changed&&!selected&&Date.now()<entry.next)return
      const {tab,cdp}=entry
      if(!await tab.evaluate(()=>document.hidden))throw Error('Page in foreground')
      // A wider virtual viewport fits fixed-width layouts without stretching
      // the bitmap or changing the target panel's aspect ratio.
      const fitKey=JSON.stringify([tab.url(),panel.box,w,h,dpr,panel.fitEpoch])
      if(entry.fitKey!==fitKey){entry.fitKey=fitKey;entry.fitZoom=1}
      const auto=panel.host&&!panel.manualZoom
      for(let i=0;i<3;i++){
        panel.effectiveZoom=auto?entry.fitZoom:panel.zoom
        const metrics=panelSize({...panel,zoom:panel.effectiveZoom},w,h,dpr)
        const size=JSON.stringify(metrics)
        if(entry.size!==size){
          await cdp.send('Emulation.setDeviceMetricsOverride',{...metrics,mobile:false})
          entry.size=size
        }
        if(!auto||i===2)break
        const ratio=await tab.evaluate(()=>{
          const el=document.documentElement
          return el?.clientWidth&&el.scrollWidth>el.clientWidth+3?(el.clientWidth-2)/el.scrollWidth:1
        })
        if(ratio===1||entry.fitZoom<=.30)break
        entry.fitZoom=Math.max(.30,entry.fitZoom*ratio)
      }
      entry.next=0
      if(!/^https?:/.test(tab.url())||await tab.evaluate(()=>!!document.querySelector('input[type=password],input[autocomplete*=cc-],input[autocomplete=one-time-code]'))){
        entry.hash=null;panel.failure=/^https?:/.test(tab.url())?'Private page. Expand to view.':'Loading…';return
      }
      const url=tab.url()
      if(panel.chart&&(url!==chartUrl||!await tab.evaluate(()=>window.renderCurrent?.())))throw Error('Chart loading')
      const capture=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:89,fromSurface:true,optimizeForSpeed:true})
      if(tab.url()!==url)throw Error('Navigating')
      const hash=require('node:crypto').createHash('sha256').update(capture.data).digest('hex')
      if(changed||hash!==entry.hash)panel.frame=capture.data
      entry.hash=hash
      entry.next=Date.now()+1800
    }catch{if(sessions.has(panel.id))sessions.get(panel.id).hash=null;panel.failure='Waiting for the page…'}
  }
  return async(page,active)=>{
    if(busy)return
    busy=true
    try{
      if(!active||!fs.existsSync(file)||page.url()!=='http://127.0.0.1:8090/'){
        if(owner&&!owner.isClosed())await owner.evaluate(drawWindows,null).catch(()=>{})
        if(cleaned!==page&&owner!==page&&page.url()==='http://127.0.0.1:8090/')
          await page.evaluate(drawWindows,null).catch(()=>{})
        owner=null;cleaned=page;previous=''
        await Promise.all([...sessions.keys()].map(release))
        return
      }
      const state=JSON.parse(fs.readFileSync(file,'utf8'))
      if(Date.now()<next&&previous===state.version)return
      const [width,height,dpr]=await page.evaluate(()=>[innerWidth,innerHeight,devicePixelRatio])
      panelLayout(state,width,height)
      for(const id of sessions.keys())if(!state.panels.some(p=>p.id===id))await release(id)
      if(owner!==page){
        if(owner&&!owner.isClosed())await owner.evaluate(drawWindows,null).catch(()=>{})
        previous=''
        owner=page
      }
      cleaned=null
      if(previous!==state.version)await page.evaluate(drawWindows,state)
      await Promise.all(state.panels.map(p=>capture(p,width,height,dpr,previous!==state.version,p.id===state.current)))
      if(!fs.existsSync(file)||JSON.parse(fs.readFileSync(file,'utf8')).version!==state.version)return
      if(previous!==state.version||state.panels.some(p=>p.frame||p.failure)){
        if(!await page.evaluate(drawWindows,state))return
      }
      previous=state.version
      next=Date.now()+(state.panels.some(p=>p.failure)?180:750)
      if(state.panels.some(p=>['Loading…','Waiting for the page…'].includes(p.failure)))return
      fs.writeFileSync(folder+'/jarvis-panels-ready',JSON.stringify({version:state.version,zooms:Object.fromEntries(state.panels.map(p=>[p.id,p.effectiveZoom||p.zoom])),boxes:Object.fromEntries(state.panels.map(p=>[p.id,p.box])),failed:state.panels.filter(p=>p.failure).map(p=>p.title)}),{mode:0o600})
    }finally{busy=false}
  }
}

// Isolated from site scripts. Only trusted key/button events reach the volume bridge.
function soundControls(){
  if(window!==top||window.__thomosSound?.isConnected)return
  // Isolated worlds share the DOM, even when the browser bridge reconnects.
  for(const stale of document.querySelectorAll('html>div[data-thomos-volume-host]'))stale.remove()
  const local=location.origin==='http://127.0.0.1:8090'
  let panel,level,timer,last=0
  const show=message=>{
    panel.hidden=false
    level.textContent=message
    clearTimeout(timer)
    timer=setTimeout(()=>panel.hidden=true,3200)
  }
  const adjust=action=>host.isConnected&&window.thomosAdjust(action)
  const host=document.createElement('div')
  host.style='all:initial;position:fixed;left:18px;bottom:16px;z-index:2147483647;pointer-events:auto'
  host.dataset.thomosVolumeHost='1'
  window.__thomosSound=host
  const root=host.attachShadow({mode:'closed'})
  root.innerHTML=`<style>
  :host{color-scheme:dark}aside{display:flex;flex-direction:row-reverse;gap:8px;align-items:center;font:600 18px system-ui;color:#e1fffc}
  button{width:48px;height:48px;border-radius:50%;font:600 26px system-ui;cursor:pointer;color:#acf9ed;background:#0c2438;border:1px solid #47717d}
  button:hover{background:#155063}div{padding:6px;background:#07192afa;border-radius:40px;display:flex;gap:6px;align-items:center}div[hidden]{display:none}
  span{min-width:58px;text-align:center}svg{vertical-align:middle}
  </style><aside><div hidden><button aria-label="Volume down">−</button><span role="status"></span><button aria-label="Volume up">+</button><button aria-label="Toggle mute" style="font-size:13px">Mute</button></div><button aria-label="Speaker volume"><svg width="24" height="24" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="M3 9h4l5-4v14l-5-4H3zM16 9q3 3 0 6m3-9q6 6 0 12"/></svg></button></aside>`
  panel=root.querySelector('div');level=root.querySelector('span')
  const buttons=root.querySelectorAll('button')
  buttons[3].hidden=!local
  buttons.forEach((b,i)=>b.onclick=e=>{if(e.isTrusted)adjust(['down','up','mute','read'][i])})
  document.documentElement.append(host)
  window.thomosShow=show
  window.addEventListener('keydown',e=>{
    if(!host.isConnected||!e.isTrusted||e.ctrlKey||e.altKey||e.metaKey||e.shiftKey)return
    const action=({F10:'mute',F11:'down',F12:'up'})[e.key]
    if(!action)return
    e.preventDefault();e.stopImmediatePropagation()
    if(e.repeat&&(action==='mute'||performance.now()-last<200))return
    last=performance.now();adjust(action)
  },true)
}

async function installSound(context,page){
  const client=await context.newCDPSession(page)
  const world='thomos-sound'
  const init='('+soundControls.toString()+')()'
  await client.send('Page.enable');await client.send('Runtime.enable')
  await client.send('Runtime.addBinding',{name:'thomosAdjust',executionContextName:world})
  let pending=Promise.resolve()
  client.on('Runtime.bindingCalled',({name,payload,executionContextId})=>{
    if(name!=='thomosAdjust'||!['read','up','down','mute'].includes(payload))return
    pending=pending.then(async()=>{
      const r=await fetch('http://127.0.0.1:8090/configure',{method:'POST',headers:{'Content-Type':'application/json','Origin':'http://127.0.0.1:8090'},body:JSON.stringify({action:'volume',change:payload})})
      const d=await r.json()
      const label=d.error||((d.muted?'Muted':d.level+'%')+(payload==='read'?' · '+appVersion:''))
      await client.send('Runtime.evaluate',{contextId:executionContextId,expression:'window.thomosShow('+JSON.stringify(label)+')'})
    }).catch(()=>{})
  })
  await client.send('Page.addScriptToEvaluateOnNewDocument',{worldName:world,source:'if(window===top)document.addEventListener("DOMContentLoaded",()=>{'+init+'},{once:true})'})
  const {frameTree}=await client.send('Page.getFrameTree')
  const {executionContextId}=await client.send('Page.createIsolatedWorld',{frameId:frameTree.frame.id,worldName:world})
  await client.send('Runtime.evaluate',{contextId:executionContextId,expression:init})
}

async function attach(){
  const browser=await chromium.connectOverCDP('http://127.0.0.1:9222',{noDefaults:true})
  const context=browser.contexts()[0]
  const framePath=process.env.XDG_RUNTIME_DIR+'/jarvis-frame'
  fs.rmSync(framePath,{force:true})
  let frameText=''
  let ackPicture=null,ackForm=null,ackMorph=null
  const renderWindows=windowRenderer(context)
  let page, next=0,ack=null,placement=null
  const errors=new WeakMap()
  const track=p=>{errors.set(p,monitor(p));installSound(context,p).catch(()=>{})}
  context.pages().forEach(track)
  context.on('page',track)
  fs.rmSync(feedback,{force:true})
  while(browser.isConnected()){
    if(!page || page.isClosed() || !await page.evaluate(()=>!document.hidden).catch(()=>false)){
      const pages=context.pages()
      const visible=await Promise.all(pages.map(p=>p.evaluate(()=>!document.hidden).catch(()=>false)))
      page=pages[visible.indexOf(true)]
      next=0;ack=null
      if(!page){await pause(250);continue}
    }
    const data=await fetch('http://127.0.0.1:8090/visual').then(r=>r.json()).catch(()=>({state:'off'}))
    if(data.setup){
      if(data.setup==='key'&&page.url().startsWith('https://platform.openai.com/')){
        await page.evaluate(()=>{
          if(document.getElementById('thomos-back'))return
          const b=document.createElement('button')
          b.id='thomos-back';b.textContent='Return to ThomOS'
          b.style='position:fixed;bottom:12px;left:12px;z-index:2147483647;background:#5bf4d4;color:#051630;border:none;padding:14px;border-radius:12px;font:bold 16px sans-serif'
          b.onclick=()=>window.close();document.body.appendChild(b)
        }).catch(()=>{})
      }
      await pause(350);continue
    }
    if(!['listen','talk','wait'].includes(data.state)){
      fs.rmSync(feedback,{force:true})
      next=0
      errors.get(page)?.clear()
    }else if(Date.now()>=next){
      next=Date.now()+310
      const view=await page.evaluate(describe).catch(()=>null)
      if(view?.screen==='local preview'&&!view.private)Object.assign(view.render,{issues:[...(errors.get(page)||[])]})
      fs.writeFileSync(feedback+'.tmp',JSON.stringify(view),{mode:0o600})
      fs.renameSync(feedback+'.tmp',feedback)
    }
    const tickled=await page.evaluate(activity,{state:data.state,hue:data.hue,liveUsb:data.liveUsb}).catch(()=>false)
    if(tickled&&data.state!=='sleep')fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/voice-active','1',{mode:0o600})
    if(tickled&&['listen','talk','wait'].includes(data.state))
      fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/jarvis-touch',tickled==='tickle'?'tickle':'activity',{mode:0o600})
    renderWindows(page,['listen','talk','wait'].includes(data.state)).catch(()=>{})
    const picture=data.background?.startsWith('stock-')?data.background+(data.picture?'-full':'-wall'):''
    if(!picture)ackPicture=null
    if(picture&&picture!==ackPicture&&page.url()==='http://127.0.0.1:8090/'){
      const ready=await page.evaluate(()=>document.documentElement.dataset.pictureReady).catch(()=>null)
      if(ready===picture){
        fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/jarvis-picture-ready',ready,{mode:0o600})
        ackPicture=ready
      }
    }
    if(data.form&&page.url()==='http://127.0.0.1:8090/'&&ackForm!==data.form.id){
      const [ready,fit]=await page.evaluate(()=>{
        const {fitId,formFit}=document.documentElement.dataset
        return [fitId,formFit]
      }).catch(()=>[])
      if(ready===data.form.id){
        fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/jarvis-fit',ready+' '+fit,{mode:0o600})
        fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/jarvis-form-ready',ready,{mode:0o600})
        ackForm=ready
      }
    }
    if(data.morph&&ackMorph!==data.morph.id&&page.url()==='http://127.0.0.1:8090/'){
      const ready=await page.evaluate(()=>document.documentElement.dataset.morphReady).catch(()=>null)
      if(ready===data.morph.id){
        fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/jarvis-morph-ready',ready,{mode:0o600})
        ackMorph=ready
      }
    }
    if(page.url()!=='http://127.0.0.1:8090/')data.art=await dockArt(data.cards?.[0]?.icon).catch(()=>null)
    delete data.form
    data.version=appVersion
    data.frameReport=true
    const result=await page.evaluate(paint,data).catch(()=>null)
    const rendered=result?.ready&&result.id===data.scene?.id?result.id:null
    const frame=data.scene?.id?JSON.stringify({id:data.scene.id,visible:result?.visible||0,
      total:data.scene.actors?.length||0,issue:result?.issue??'stage unavailable'}):''
    if(frame!==frameText){
      if(frame){
        fs.writeFileSync(framePath+'.tmp',frame,{mode:0o600})
        fs.renameSync(framePath+'.tmp',framePath)
      }else fs.rmSync(framePath,{force:true})
      frameText=frame
    }
    if(page.url()!=='http://127.0.0.1:8090/'&&['listen','talk','wait'].includes(data.state)){
      const missing=await page.evaluate(()=>!!document.getElementById('jarvis-illustration')?.shadowRoot?.querySelector('canvas.orb:not([data-running])')).catch(()=>false)
      if(missing)await page.evaluate("("+dockSource+")()").catch(()=>null)
    }
    if(data.scene?.placement&&placement!==data.scene.placement&&page.url().startsWith('http://127.0.0.1:8090/')&&(rendered===data.scene.id||!data.scene.actors.length)){
      placement=data.scene.placement
      fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/jarvis-icon-ready',placement,{mode:0o600})
    }
    if(rendered&&ack!==rendered){
      fs.writeFileSync(process.env.XDG_RUNTIME_DIR+'/jarvis-rendered',rendered,{mode:0o600})
    }else if(!rendered&&ack)fs.rmSync(process.env.XDG_RUNTIME_DIR+'/jarvis-rendered',{force:true})
    ack=rendered
    await pause(data.state==='talk'?85:['off','sleep'].includes(data.state)?320:165)
  }
  await browser.close()
}
async function main(){
  for(;;){
    try{await attach()}catch{}
    await pause(1200)
  }
}
module.exports={panelSize,windowRenderer,drawWindows,panelLayout,monitor,describe,activity,paint}
if(require.main===module)main()

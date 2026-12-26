// 終章在各種螢幕的畫面:node tools/slogan-check.cjs 輸出資料夾(網頁先開在 127.0.0.1:8791;NODE_PATH 指到 playwright-core 所在的 node_modules)
const {chromium}=require('playwright-core');const OUT=process.argv[2];
const L=[['android橫',914,411],['iphone橫',956,440,'0,62,21,62'],['iphone橫_工具列',852,320,'0,59,0,59'],['超寬',1400,360],['手機直',411,834],['手機直_矮',375,560],['平板橫',1024,768],['平板直',768,1024],['電腦',1440,900,0,1],['側欄',1100,654,0,1],['寬螢幕',2560,1080,0,1],['方窗',900,760,0,1]];
(async()=>{const B=await chromium.launch({channel:'chrome',args:['--mute-audio','--autoplay-policy=no-user-gesture-required']});
await Promise.all(L.map(async([n,w,h,sa,pc])=>{const c=await B.newContext({viewport:{width:w,height:h},isMobile:!pc,hasTouch:!pc}),p=await c.newPage(),E=[];p.on('pageerror',e=>E.push(e.message));
if(sa){const [top,right,bottom,left]=sa.split(',').map(Number);const d=await c.newCDPSession(p);await d.send('Emulation.setSafeAreaInsetsOverride',{insets:{top,right,bottom,left}})}
await p.goto('http://127.0.0.1:8791/',{waitUntil:'load'});const k=q=>p.evaluate(q=>document.querySelector(q)?.click(),q);
await k('#start');await p.waitForTimeout(300);await k('#intro-skip');await p.waitForTimeout(200);await k('#intro-skip');await p.waitForTimeout(400);await k('#nav [data-s="9"]');await p.waitForTimeout(700);
await p.evaluate(()=>new Promise(k=>{const v=document.querySelector('#clip');v.pause();v.onseeked=()=>setTimeout(k,400);v.currentTime=13.2;setTimeout(k,4000)}));
const r=await p.evaluate(()=>{const v=document.querySelector('#clip'),a=document.querySelector('#art').getBoundingClientRect(),b=v.getBoundingClientRect(),z=Math.max(b.width/v.videoWidth,b.height/v.videoHeight),vis=Math.min(a.width,b.width)/z;return{art:[a.width|0,a.height|0],比例:+(a.width/a.height).toFixed(2),中間看得到:vis>=1279,左右沒補色:b.x<=a.x+1&&b.right>=a.right-1,full:document.querySelector('main').matches('.full'),scale:+z.toFixed(2),內容上:Math.round(b.y+(b.height-v.videoHeight*z)/2-a.y),內容高:Math.round(v.videoHeight*z)}});
console.log(n,`${w}x${h}`,JSON.stringify(r),E.join('|'));await p.screenshot({path:`${OUT}/${n}.png`});await c.close()}));await B.close()})()

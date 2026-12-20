// 空腹關:護理師說話動畫。用影片專案 2-1 的拆件,依配音嘴型逐格輸出 jpg。
// 用法(在 hyperframes-video 資料夾執行):node nurse-talk.cjs <lipsync.json> <輸出資料夾> [只做第幾格,逗號分隔]
const fs=require('fs'),path=require('path'),pp=require('puppeteer-core');
const [,,lipFile,out,only]=process.argv;
const lip=[...JSON.parse(fs.readFileSync(lipFile,'utf8')).nurse].map(Number);
const L=10.7,LF=L*30|0,TALK=lip.length/30+.2; // 第二版台詞:伯伯您好…(網頁的循環起點 LOOP 要一樣)
while(lip.length<LF+216)lip.push(0); // 0-L 秒說話,之後 7.2 秒是可無縫循環的呼吸段(週期都能整除 7.2 秒)
for(let i=1,h=1;i<lip.length;i++){if(lip[i]!==lip[i-1]&&h<3){lip[i]=lip[i-1];h++}else h=lip[i]===lip[i-1]?h+1:1}
const shape={1:[1,3,1,6],2:[2,6]};let n=0,run=0;
const frames=lip.map((v,i)=>{if(!v){run=0;return 0}if(i&&v!==lip[i-1]||run>=5){n++;run=0}run++;return shape[v][n%shape[v].length]});
for(const b of [112,246,LF+66,LF+156])for(let i=b;i<b+4;i++)if(!frames[i])frames[i]=7; // 停頓時眨眼
const src=fs.readFileSync('compositions/scene2.html','utf8');
const a=src.indexOf('function gradeLayers('),b=src.indexOf('{ const C = {"frames"');
const fn=src.slice(a,src.indexOf('\n  }',src.indexOf('function cutRender('))+4);
const C=JSON.parse(src.slice(b+12,src.indexOf('};',b)+1));C.frames=frames.join('');
const html=fs.readFileSync('.voice21.html','utf8').replace(/<div id="scene2-2-1-tag"[\s\S]*?<\/div><\/div>/,'');
(async()=>{
 const tmp=path.resolve('.nurse-talk.html');fs.writeFileSync(tmp,html);
 const br=await pp.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--allow-file-access-from-files','--disable-background-networking']});
 try{
  const p=await br.newPage();p.on('pageerror',e=>console.error(e.message));await p.setViewport({width:1280,height:720});
  await p.goto(require('url').pathToFileURL(tmp).href,{waitUntil:'load'});
  await p.evaluate((fn,C)=>{document.getElementById('root').style.cssText='width:1920px;height:1080px;transform:scale(.66667);transform-origin:0 0';(0,eval)(fn.replace('function gradeLayers(','window.gradeLayers=function(').replace('function cutRender(',';window.cutRender=function('));window.C=C},fn,C);
  for(const i of only?only.split(',').map(Number):lip.keys()){
   await p.evaluate((i,talk,L,LF)=>{const el=document.getElementById('scene2-2-1-cut'),t=i/30;cutRender(el,t,C);
    const env=Math.min(1,t/.5)*Math.max(0,Math.min(1,(talk-t)/.8)),u=t-L;
    const w=(p,a=0)=>Math.sin(2*Math.PI*u/p+a),set=(q,v)=>{el.querySelector(q).style.transform=v};
    const br=(1-Math.cos(2*Math.PI*u/3.6))/2; // 阿伯呼吸:吸氣時胸口、肩膀往上往前鼓
    set('.listener',`scale(${(1+.010*br).toFixed(5)},${(1+.020*br).toFixed(5)})`);
    const nod=env*Math.pow(Math.max(0,w(3.6,-1)),4);
    set('.listenHead',`rotate(${(4*nod-.9*br+.4*w(7.2,1)).toFixed(3)}deg)`);
    const shut=[40,150,235,LF+36,LF+141].some(b=>i>=b&&i<b+4);
    el.querySelectorAll('.listenHead img,.listenHead canvas').forEach((m,k)=>{m.style.visibility=(k===1)===shut?'visible':'hidden'});
    const nb=(1-Math.cos(2*Math.PI*u/3.6+1.2))/2;
    set('.cbody',`rotate(${(.17*w(7.2,.3)+.15*env*w(2.4,1)).toFixed(3)}deg) scaleY(${(1+.006*nb).toFixed(5)})`);
    set('.chead',`translateY(${(env*1.2*w(.45)).toFixed(2)}px) rotate(${(.8*w(7.2,1)+env*1.5*w(.9)).toFixed(3)}deg)`);
    el.querySelector('.limb').style.transform=`rotate(${(6.5*env*Math.sin(2*Math.PI*t/1.7)).toFixed(3)}deg)`},i,TALK,L,LF);
   await p.screenshot({path:`${out}/${i}.jpg`,quality:95});
  }
 }finally{await br.close();fs.unlinkSync(tmp)}
})();

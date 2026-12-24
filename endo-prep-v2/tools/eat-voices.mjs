// 空腹禁食「禁食後吃了」醫師＋麻醉專科護理師:video/eat-duo.mp4,見 eat-duo.sh
// 用法:node tools/eat-voices.mjs <輸出資料夾>  (金鑰 ~/.yating_key)
import fs from "node:fs";import os from "node:os";import path from "node:path";
export const CAST={醫師:{model:"zh_en_male_2",pitch:1,speed:.97},護理師:{model:"zh_en_female_2",pitch:1,speed:.92},
 // 藥人:同事換過的 pill-1、pill-2 不是雅婷的聲線,這是最接近的
 藥人:{model:"zh_en_female_2",pitch:1.35,speed:.95}};
export const LINES={
 n1:{who:"護理師",text:"如果在禁食時間後不小心吃東西、喝水，該怎麼辦？"},
 d1:{who:"醫師",text:"請立即聯絡檢查單位，報到時，也要主動說明這三件事。"},
 d2:{who:"醫師",text:"最後一次吃了什麼或喝了什麼？"},
 d3:{who:"醫師",text:"幾點吃的或幾點喝的？"},
 d4:{who:"醫師",text:"吃了多少或喝了多少？"},
 // 檳榔關選錯(betel-flash-nurse)的第一句,見 betel-voice.sh
 b0:{who:"護理師",text:"伯伯，就算把檳榔渣吐掉，"},
 // 開場操作說明 audio/how.mp3(三句接起來,見 how.sh)
 h1:{who:"護理師",text:"請先打開聲音。"},
 h2:{who:"護理師",text:"看完動畫，用手指點選答案。"},
 h3:{who:"護理師",text:"選錯沒關係，可以再試一次。"},
 h4:{who:"護理師",text:"操作說明就到這裡。"},
 h5:{who:"護理師",text:"準備好了，請按下面的按鈕，我們一起開始吧！"},
 // 開場白 video/intro.mp4(麻醉專科護理師帶路,見 intro.sh)
 w1:{who:"護理師",text:"您好，我是花蓮慈濟醫院的麻醉專科護理師。"},
 w2:{who:"護理師",text:"接下來，由我陪您一起認識麻醉胃鏡和大腸鏡檢查。"},
 w3:{who:"護理師",text:"首先，麻醉科醫師會評估您的身體狀況。"},
 w4:{who:"護理師",text:"接著，我會說明檢查前要做好哪些準備。"},
 w5:{who:"護理師",text:"檢查當天，帶您看看麻醉是怎麼進行的。"},
 w6:{who:"護理師",text:"檢查結束後，也會提醒您回家要注意的事。"},
 w7:{who:"護理師",text:"現在，先來看看怎麼操作吧！"},
 // 糖尿病藥第三個選項、麻醉過程三樣東西,見 extra-voice.sh
 p3:{who:"藥人",text:"沒錯，要聽麻醉醫師的話哦！"},
 k1:{who:"護理師",text:"麻醉藥物會從點滴管路給，您會慢慢睡著。"},
 k2:{who:"護理師",text:"這條軟管會放在您的鼻子前面，檢查過程中會持續提供氧氣。"},
 k3:{who:"護理師",text:"檢查過程中，我們會在旁邊隨時照看您的心跳、血壓和血氧。麻醉團隊會全程在旁邊照顧您。"}};
// d2~d4 錄好後放慢成 0.83 倍(護理師比 1、2、3 才跟得上);只重錄幾句時,把代號接在資料夾後面
const OUT=process.argv[2];
if(OUT){
 const key=fs.readFileSync(path.join(os.homedir(),".yating_key"),"utf8").trim();fs.mkdirSync(OUT,{recursive:true});
 const only=process.argv.slice(3);
 for(const[id,L]of Object.entries(LINES)){if(only.length&&!only.includes(id))continue;
  const r=await fetch("https://tts.api.yating.tw/v2/speeches/short",{method:"POST",headers:{key,"Content-Type":"application/json"},
   body:JSON.stringify({input:{text:L.say??L.text,type:"text"},voice:{...CAST[L.who],energy:1},audioConfig:{encoding:"LINEAR16",sampleRate:"22K"}})});
  const b=await r.json();if(!b.audioContent){console.log("✗",id,r.status,b.message);continue}
  let a=Buffer.from(b.audioContent,"base64");
  if(a.subarray(0,4).toString()!=="RIFF"){const h=Buffer.alloc(44);h.write("RIFF",0);h.writeUInt32LE(36+a.length,4);h.write("WAVE",8);h.write("fmt ",12);h.writeUInt32LE(16,16);h.writeUInt16LE(1,20);h.writeUInt16LE(1,22);h.writeUInt32LE(22050,24);h.writeUInt32LE(44100,28);h.writeUInt16LE(2,32);h.writeUInt16LE(16,34);h.write("data",36);h.writeUInt32LE(a.length,40);a=Buffer.concat([h,a])}
  fs.writeFileSync(path.join(OUT,id+".wav"),a);console.log("✓",id,(a.readUInt32LE(40)/44100).toFixed(2)+"s",L.text)}
}

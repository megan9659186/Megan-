// 空腹禁食「禁食後吃了」醫師＋麻醉專科護理師:video/eat-duo.mp4,見 eat-duo.sh
// 用法:node tools/eat-voices.mjs <輸出資料夾>  (金鑰 ~/.yating_key)
import fs from "node:fs";import os from "node:os";import path from "node:path";
export const CAST={醫師:{model:"zh_en_male_2",pitch:1,speed:.97},護理師:{model:"zh_en_female_2",pitch:1,speed:.92}};
export const LINES={
 n1:{who:"護理師",text:"如果在禁食時間後不小心吃東西、喝水，該怎麼辦？"},
 d1:{who:"醫師",text:"請立即聯絡檢查單位，報到時，也要主動說明這三件事。"},
 d2:{who:"醫師",text:"最後一次吃了什麼或喝了什麼？"},
 d3:{who:"醫師",text:"幾點吃的或幾點喝的？"},
 d4:{who:"醫師",text:"吃了多少或喝了多少？"},
 // 檳榔關選錯(betel-flash-nurse)的第一句,見 betel-voice.sh
 b0:{who:"護理師",text:"伯伯，就算把檳榔渣吐掉，"}};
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

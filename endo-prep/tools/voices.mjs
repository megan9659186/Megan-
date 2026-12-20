// 各關角色配音。CAST 沿用 Megan 影片專案定案的聲音;台語角色的文字用台語漢字(字幕維持網頁上的寫法)
// 重做:放進「動畫影片範本」格式的資料夾,執行 node tools/tts.mjs
export const CAST={
 阿伯:{model:"tai_male_1",pitch:1,speed:.97},朋友:{model:"tai_male_1",pitch:1.05,speed:.84},香菸人:{model:"tai_male_1",pitch:1.1,speed:.86},
 兒子:{model:"zh_en_male_1",pitch:1.08,speed:.92},醫師:{model:"zh_en_male_2",pitch:1,speed:.97},藥人:{model:"zh_en_male_2",pitch:1.1,speed:.9},
 護理師:{model:"zh_en_female_2",pitch:1,speed:.92},麻吉狗:{model:"zh_en_female_1",pitch:1.15,speed:.87}};
// 檔名 = 關卡圖名(-第幾個選項)。betel、pill 用影片專案現成的 fr1.wav、son1.wav
export const LINES={
 // 空腹關選錯,合成進 video/dog-hungry.mp4(見 dog-hungry.cjs)
 "dog-hungry":{who:"麻吉狗",text:"肚子好餓喔……可是吃一點點也不行噢"},
 "nurse-talk-2":{who:"阿伯",text:"原來是為著保護我的肺，我知影矣！"},
 "betel-2":{who:"阿伯",text:"袂使啦！我今日欲做檢查！"},
 "smoke":{who:"朋友",text:"按呢喔？啊無，來食薰！"},
 "smoke-1":{who:"香菸人",text:"毋通喔！食薰會刺激呼吸道！"},
 "smoke-2":{who:"阿伯",text:"這嘛袂使啦！"},
 "pill-1":{who:"藥人",text:"等一下！今天要做麻醉，又正在禁食！"},
 "pill-2":{who:"藥人",text:"不能自己亂吃，也不能自己亂停喔！"},
 "pill-3":{who:"阿伯",text:"著齁！麻醉醫師有講過！"},
 "ride":{who:"兒子",text:"爸，那我們可以準備出門了！"},
 "ride-1":{who:"阿伯",text:"我麻醉做完，若頭眩眩，坐摩托車摔落去，按怎辦？"},
 "ride-2":{who:"阿伯",text:"頭殼猶咧眩，哪會當駛車？"},
 "ride-3":{who:"兒子",text:"喔喔喔！對齁！我去拿汽車鑰匙。"},
 "bed":{who:"醫師",text:"阿伯，我們準備讓你睡覺囉。"},
 "recovery":{who:"護理師",text:"阿伯，檢查結束囉，有哪裡不舒服的嗎？"},
 "recovery-1":{who:"護理師",text:"阿伯先別急著下床，我來幫您！"},
 "recovery-2":{who:"護理師",text:"那需要幫你借輪椅嗎？"},
 "car":{who:"阿伯",text:"做完矣！我來去揣朋友開講。"},
 "car-1":{who:"兒子",text:"拔～今天不要騎機車去找朋友聊天哦！"},
 "car-2":{who:"兒子",text:"回家好好休息，我陪你。"},
 // 香菸動畫旁白,合成進 video/smoke-nurse.mp4(見 smoke-film.sh)
 "smoke-film-1":{who:"護理師",text:"麻醉前，為什麼不能抽菸？"},
 "smoke-film-2":{who:"護理師",text:"吸入的菸霧會刺激呼吸道，讓痰變多。"},
 "smoke-film-3":{who:"護理師",text:"痰液附著在氣管內壁，越積越多。"},
 "smoke-film-4":{who:"護理師",text:"痰液在細支氣管內堆積，空氣能通過的空間就變小。"},
 "smoke-film-5":{who:"護理師",text:"菸霧中的一氧化碳，會降低血液攜帶氧氣的能力。"},
 "smoke-film-6":{who:"護理師",text:"請從現在開始停止抽菸，越早越好。"},
 "smoke-film-7":{who:"護理師",text:"如果已經抽了，請告訴麻醉團隊最後一次抽菸的時間。"},
 // 檳榔關選錯的動畫口白,合成進 video/betel-flash-nurse.mp4(見 betel-film.sh)
 "betel-flash-1":{who:"護理師",text:"還記得前面說的嗎？"},
 "betel-flash-2":{who:"護理師",text:"麻醉前吃東西，容易讓食物跑到氣管裡，很危險哦！"},
 "betel-flash-3":{who:"護理師",text:"所以要按照我們交代的時間，不能吃東西，也不能喝水。"},
 "betel-flash-4":{who:"護理師",text:"連檳榔、香煙都不行哦！"},
};

import sys,wave,numpy as np
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
def db(x):return round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1)
b=rd(sys.argv[1]+'/bgm.wav');r=rd(sys.argv[1]+'/room.wav');r=np.resize(r,len(b))
v=rd('v/abo-hungry.wav');print('bgm',db(b),'room',db(r),'voice',db(v),abs(v).max())
m=b*10**((-31-db(b))/20)+r*10**((-48-db(r))/20);print('mix',db(m),abs(m).max())
w=wave.open('bgm.wav','wb');w.setparams((1,2,44100,0,'NONE','NONE'));w.writeframes((m.clip(-1,1)*32767).astype('<i2').tobytes())

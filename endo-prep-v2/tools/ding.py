# 選對答案的音效(自己合成,沒有版權問題):兩個往上的鈴聲「叮咚」。用法: python tools/ding.py → tools/intro/ding.wav,再轉成 audio/ding.mp3
import numpy as np,wave
SR=48000;t=np.arange(int(SR*1.0))/SR;x=np.zeros_like(t)
for at,f,v in((0,783.99,.8),(.13,1174.66,1)):
    u=np.clip(t-at,0,None);on=(t>=at)*np.minimum(1,u/.004)
    for k,a,d in((1,1,.30),(2,.32,.18),(3.01,.13,.10),(4.2,.05,.06)):x+=v*on*a*np.exp(-u/d)*np.sin(2*np.pi*f*k*u)
x*=np.minimum(1,(t[-1]-t)/.05);x=x/np.abs(x).max()*.5
w=wave.open('tools/intro/ding.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()

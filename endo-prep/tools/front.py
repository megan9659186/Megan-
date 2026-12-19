import sys,numpy as np
from PIL import Image
I,O=sys.argv[1:3]
ims={}
for f,n in(('5','doctor-front'),('6','nurse-front')):
    im=Image.open(f'{I}/{f}.webp').convert('RGBA');a=np.asarray(im)[...,3];print(n,im.size,'corner a',a[0,0],'transparent',(a==0).mean().round(3))
    b=im.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox();print(b);im=im.crop(b);im.save(f'{O}/{n}.webp',quality=90);ims[n]=im
# 恢復室護理師:同一張護理師圖,只把橄欖綠衣帽改成深藍
x=np.asarray(ims['nurse-front']).astype(float);r,g,b=x[...,0],x[...,1],x[...,2]
m=np.clip(((g-r)+26)/14,0,1)*np.clip((g-b-6)/14,0,1)
m[95:170,135:255]=0
lum=.3*r+.59*g+.11*b
navy=np.stack([lum*.32,lum*.43,lum*.70],-1)
x[...,:3]=x[...,:3]*(1-m[...,None])+navy*m[...,None]
p=Image.fromarray(x.clip(0,255).astype('uint8'));p.save(f'{O}/pacu-front.webp',quality=90);ims['p']=p
s=Image.new('RGB',(1500,1520),'#e8a544')
for i,k in enumerate(ims):s.paste(ims[k],(20+i*490,0),ims[k])
s.save('c.png')

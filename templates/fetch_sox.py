import math,os,sys,concurrent.futures as cf,urllib.request
z=12;lo0,lo1,la0,la1=70.3,72.3,39.6,40.8
def tx(lon):return (lon+180)/360*2**z
def ty(lat):r=math.radians(lat);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**z
x0,x1=int(tx(lo0)),int(tx(lo1));y0,y1=int(ty(la1)),int(ty(la0))
os.makedirs('tiles',exist_ok=True)
def g(t):
  x,y=t;p=f'tiles/{x}_{y}.jpg'
  if not os.path.exists(p):
    urllib.request.urlretrieve(f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2021_3857/default/g/{z}/{y}/{x}.jpg',p)
with cf.ThreadPoolExecutor(16) as e:list(e.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]))
import cv2,numpy as np
M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
for x in range(x0,x1+1):
  for y in range(y0,y1+1):M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=cv2.imread(f'tiles/{x}_{y}.jpg')
cv2.imwrite('mosaic.png',M);open('geo.txt','w').write(f'{z} {x0} {y0}')
print(M.shape)

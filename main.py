import os
from json import*
from math import*
for p in os.listdir('/input'):
 s={};d=[0]
 for g in load(open('/input'+'/'+p))['games']:
  i,*_,v,f,_,a,h=g.values()
  h=[log(x+1) for x in h[-a:]]
  n=len(h)//2;l=sum(h[-n:]);e=sum(h[:n])
  if a>60:d.append(l-e)
  if v<25000 and a>4 and all(y-x<1 for x,y in zip(h,h[1:])):
   s[i]=log((1e5-v)**2*(v+1)/(f+1))-(7*l-5*e)/n
 m=sorted(d)[len(d)//2]
 k=2*(m>-.686)+4*(m>-.077)+4*(m>.721)
 dump(sorted(s,key=s.get)[:k],open('/output'+'/'+p[:-3]+'.out','w'))

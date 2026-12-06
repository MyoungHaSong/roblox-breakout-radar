from json import*
from math import*
import os
for N in os.listdir('/input'):
 R={};D=[0]
 for i,*_,v,f,s,t,a in map(dict.values,load(open('/input/'+N))['games']):
  l=[log(x+1)for x in a[-t:]];h=len(l)//2;A=sum(l[-h:]);B=sum(l[:h])
  if t>60:D+=A-B,
  if v<25e3 and t>4 and max(b-a for a,b in zip(l,l[1:]))<1:R[i]=log((1e5-v)**2*(v+1)/(f+1))-(A*7-B*5)/h
 d=sorted(D)[len(D)//2]
 dump(sorted(R,key=R.get)[:(d>-.686)*(2+4*(d>-.077)+4*(d>.721))],open('/output/'+N[:-2]+'out','w'))

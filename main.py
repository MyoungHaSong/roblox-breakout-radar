import json,os
from math import*
for N in os.listdir('/input'):
 D=[];R=[]
 for i,*_,v,f,s,t,a in map(dict.values,json.load(open('/input/'+N))['games']):
  l=[log(x+1)for x in a[-t:]];h=len(l)//2 or 1;P=sum(l[-h:])/h;H=P-sum(l[:h])/h
  if t>60:D+=H,
  if v<25e3 and t>4 and all(y-x<1 for x,y in zip(l,l[1:])):R+=(log(1e5-v)+log((v+1)/(f+1))/2-P-2.5*H,i),
 D.sort();d=(D+[0])[len(D)//2]
 json.dump([i for _,i in sorted(R)][:(d>-.098)*(2+4*(d>-.011)+4*(d>.103))],open('/output/'+N[:-2]+'out','w'))

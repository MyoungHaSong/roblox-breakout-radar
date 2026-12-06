import json,os
from math import*
for N in os.listdir('/input'):
 D=[];R=[]
 for i,*_,v,f,s,t,a in map(dict.values,json.load(open('/input/'+N))['games']):
  l=[log(x+1)for x in a[-t:]];h=len(l)//2;A=sum(l[-h:]);B=sum(l[:h])
  if t>60:D+=A-B,
  if v<25e3 and t>4 and max(map(float.__sub__,l[1:],l))<1:R+=(log((1e5-v)**2*(v+1)/(f+1))-(7*A-5*B)/h,i),
 d=sorted(D+[0])[len(D)//2]
 json.dump([i for _,i in sorted(R)][:(d>-.686)*(2+4*(d>-.077)+4*(d>.721))],open('/output/'+N[:-2]+'out','w'))

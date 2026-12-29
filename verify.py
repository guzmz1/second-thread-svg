"""Read-only, independent numerical oracle. No packages required."""
from pathlib import Path
from fractions import Fraction as F
import json,re
root=Path(__file__).resolve().parent
raw=json.loads((root/'input.json').read_text('utf8'))
def predict(sample,repair,fibre):
 out=[]
 source=raw['lots'][sample]['mass']
 for recycled,fix,tear in source:
  clean=F(recycled)
  patched=F(fix)*repair/100
  waste=fix-patched
  for grade in [(clean,0,0,0),(0,patched,waste*fibre/100,waste*(100-fibre)/100),(0,0,F(tear)*fibre/100,F(tear)*(100-fibre)/100)]:
   out.extend([F(z)*10000 for z in grade])
 assert all(x.denominator==1 and x>=0 for x in out)
 assert sum(out)==10000000
 assert all(sum(out[i*12:i*12+12])==10000*sum(ss) for i,ss in enumerate(source))
 return list(map(int,out))
def series():
 for q in range(4):
  for r in range(0,101,5):
   for f in range(0,101,5):
    yield q,r,f,predict(q,r,f)
if __name__=='__main__':
 h=(root/'index.html').read_text(encoding='utf8')
 assert json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',h,re.S)[1])==raw
 assert raw['baseline']==[70,80] and raw['steps']==5 and len(raw['lots'])==4
 assert [sum(predict(0,70,80)[i::4]) for i in range(4)]==[3300000,2310000,3512000,878000]
 count=0
 for q,r,f,out in series():
  count+=1
  if r==0:assert not sum(out[1::4])
  if f==0:assert not sum(out[2::4])
  if f==100:assert not sum(out[3::4])
  if r==100:assert sum(out[1::4])==10000*sum(i[1] for i in raw['lots'][q]['mass'])
 assert count==1764
 print('PASS inline equals input.json, default totals, 1764 rational mass balances and endpoints')

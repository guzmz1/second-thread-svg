"""Exercise the offline chart on desktop and emulated touch viewports."""
from pathlib import Path
import csv,os,sys,tempfile
from xml.etree import ElementTree as ET
from verify import series,predict,raw
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
channel=sys.argv[1] if len(sys.argv)>1 else 'chrome'
folder=Path(sys.argv[2]) if len(sys.argv)>2 else None
if folder:folder.mkdir(parents=True,exist_ok=True)
def exercise(b,w,h):
 ctx=b.new_context(viewport={'width':w,'height':h},has_touch=w<600,offline=True,reduced_motion='reduce' if w==320 else 'no-preference',accept_downloads=True)
 p=ctx.new_page()
 errors=[]
 p.on('pageerror',lambda err:errors.append(str(err)))
 p.on('request',lambda req:errors.append(req.url) if req.url.startswith(('http:','https:')) else None)
 p.set_default_timeout(4500)
 p.goto((root/'index.html').as_uri())
 ev=p.evaluate
 assert not errors,errors
 def shot(label):
  if folder:
   p.evaluate('scrollTo(0,0)')
   p.screenshot(path=str(folder/f'{label}-{w}.png'),full_page=True,animations='disabled')
 def click(selector):
  ctrl=p.locator(selector)
  if w<600:ctrl.tap()
  else:ctrl.click()
 def step(q,r,f):
  ev("""([q,a,b])=>{season=q;repair.value=a;fiber.value=b;repair.dispatchEvent(new Event('input'));fiber.dispatchEvent(new Event('input'))}""",[q,r,f])
 def layout():
  assert ev('document.documentElement.scrollWidth<=innerWidth')
  assert ev('document.querySelectorAll("#loom .node").length')==10
  assert ev("""()=>Array.from(svg.querySelectorAll('.node')).every(el=>{
   const b=el.querySelector('.hit').getBBox()
   return Array.from(el.querySelectorAll('text')).every(t=>{const a=t.getBBox();return a.x>=b.x && a.x+a.width<=b.x+b.width})
  })""")
  assert ev("!Array.from(svg.querySelectorAll('path')).some(e=>/NaN|Infinity/.test(e.getAttribute('d')))")
  assert ev('view.paths.filter(x=>x.m>0).length===svg.querySelectorAll(".route").length')
  assert ev("""()=>{let a=Array.from(svg.querySelectorAll('.node .hit')).map(n=>n.getBoundingClientRect());return a.every((v,i)=>a.every((u,j)=>i===j||u.bottom<=v.top+.1||v.bottom<=u.top+.1||u.right<=v.left+.1||v.right<=u.left+.1))}""")
 layout()
 assert ev('src')==raw
 assert ev('view.sums[2]')==[3300000,2310000,3512000,878000]
 assert ev("document.getElementById('wear').textContent")=='56.1%'
 assert ev('halt')==(w==320)
 shot('start')
 assert ev('[repair.labels.length,fiber.labels.length,linepick.labels.length]')==[1,1,1]
 assert ev("[repair,fiber].map(s=>[s.getAttribute('aria-label'),s.getAttribute('aria-valuetext')])")==[['修补成功率','70%'],['纤维回收率','80%']]
 p.locator('#loom .route[data-key="000"]').focus()
 p.keyboard.press('Space')
 p.keyboard.press('Tab')
 assert ev("document.activeElement.dataset.key")=='011'
 p.keyboard.press('Escape')
 p.locator('#linepick').focus()
 step(0,95,5)
 p.select_option('#linepick','012')
 assert '0.425' in ev('focusname.textContent') and ev("svg.querySelectorAll('.track').length")==2
 shot('small')
 step(0,5,5)
 p.select_option('#linepick','112')
 assert '0.48%' in ev('explain.textContent') and '-318.53' in ev("document.getElementById('diff').textContent")
 click('#restore')
 if w==1440:
  batch=list(series())
  for n in range(0,len(batch),98):
   group=[[q,r,f,values,(sum(values[0::4])+sum(values[1::4])+500)//1000] for q,r,f,values in batch[n:n+98]]
   assert ev("""items=>items.every(([q,r,f,values,wear])=>{
     const state=calculate(q,r,f)
     return state.paths.length===36 && state.paths.every((o,i)=>o.m===values[i] && Math.round(parseFloat(percent(o.m))*100)===Math.floor((values[i]+500)/1000)) &&
       Math.round(parseFloat(percent(state.sums[2][0]+state.sums[2][1]))*100)===wear &&
       state.sums.every(col=>col.reduce((a,b)=>a+b,0)===10000000)
   })""",group)
  print('PASS 1764 comparisons × 36 path cells')
 click('#motion')
 assert ev('halt')==(w!=320)
 assert ev("Array.from(svg.querySelectorAll('.stitch')).every(x=>getComputedStyle(x).animationPlayState===(halt?'paused':'running'))")
 click('#motion')
 click('.item:nth-child(3)')
 assert ev('sel')=='22' and '351.2' in ev('focusname.textContent')
 shot('trace')
 p.select_option('#linepick','012')
 assert ev('sel')=='012' and '40.8' in ev('focusname.textContent')
 assert ev("svg.querySelectorAll('.route[opacity=\"1\"]').length")==1
 p.keyboard.press('Escape')
 assert ev('sel') is None
 p.locator('#loom .node[data-key="00"]').focus()
 p.keyboard.press('Enter')
 assert ev('sel')=='00'
 assert ev("document.activeElement.dataset.key")=='00'
 p.keyboard.press('Space')
 assert ev('sel') is None
 click('#loom .node[data-key="11"]')
 assert ev('sel')=='11'
 click('#clear')
 assert ev('sel') is None
 for q in [1,2,3,0]:
  click(f'#seasons button:nth-child({q+1})')
  assert ev('season')==q
  for r,f in [(0,0),(0,100),(100,0),(100,100),(65,75)]:
   step(q,r,f)
   assert ev('view.paths.map(o=>o.m)')==predict(q,r,f)
   layout()
 click('#restore')
 assert ev('[r,f,season,sel]')==[70,80,0,None]
 p.locator('#repair').focus()
 p.keyboard.press('ArrowRight')
 assert ev('r')==75
 click('#seasons button:nth-child(4)')
 assert ev('[r,f,season]')==[75,80,3]
 click('#restore')
 assert ev('[r,f,season]')==[70,80,3]
 p.select_option('#linepick','012')
 step(3,100,100)
 assert ev('sel') is None
 step(2,65,75)
 p.select_option('#linepick','112')
 click('summary')
 assert '0 kg' in ev("document.getElementById('check').textContent")
 with tempfile.TemporaryDirectory() as td:
  for ext in ('svg','csv'):
   with p.expect_download() as down:click('#'+ext+'out')
   file=Path(td)/('test.'+ext)
   d=down.value
   assert d.suggested_filename.endswith('R65-F75.'+ext)
   d.save_as(file)
   if ext=='svg':
    doc=ET.parse(file)
    alltext=''.join(doc.getroot().itertext())
    assert '秋季' in alltext and '门店回收' in alltext and '65%' in alltext
    assert not any(el.tag.endswith(('script','animate','foreignObject')) for el in doc.iter())
    assert not any(a.startswith(('http:','https:'))for el in doc.iter()for a in el.attrib.values())
   else:
    from decimal import Decimal
    with file.open('r',encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
    assert len(rows)==36
    assert [int(Decimal(row['mass_kg'])*10000) for row in rows]==predict(2,65,75)
    selected=[i for i,row in enumerate(rows) if row['in_selection']=='1']
    assert selected==[18],selected
 assert not errors,errors
 print('PASS',w,h,'layout, quarter controls, keyboard, path selection, filters, SVG and CSV')
 ctx.close()
if __name__=='__main__':
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel=channel,headless=True)
  print(channel,browser.version)
  for w,h in [(1440,980),(980,940),(768,970),(390,844),(320,720)]:exercise(browser,w,h)
  browser.close()

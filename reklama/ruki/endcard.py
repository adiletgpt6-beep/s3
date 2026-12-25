"""endcard.py lang : end_wa.png, end_cta.png, end_logo.png for the light version (texts from ../k/texts.py)"""
import sys,os,re,json,base64,subprocess,numpy as np,cv2
AD=os.environ['AD'];sys.path.insert(0,AD+'/k');from texts import T,PHONE
l=sys.argv[1];b=lambda f:base64.b64encode(open(AD+'/tex/f/'+f,'rb').read()).decode()
F=''.join("@font-face{font-family:%s;font-weight:%d;src:url(data:font/ttf;base64,%s)}"%(n,w,b(f)) for n,w,f in(('Cg',700,'CormorantGaramond_700Bold.ttf'),('Mo',600,'Montserrat_600SemiBold.ttf'),('In',600,'Inter_600SemiBold.ttf')))
WA=re.search(r"^WA='(.*)'$",open(AD+'/k/ui.py').read(),re.M)[1]
c=re.sub(r'\*(.*?)\*',r'<b>\1</b>',T[l]['cta']).replace('|','<br>')
wa=f'''<style>{F}*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:360px;display:grid;place-items:center}}.b{{zoom:1.25;display:flex;align-items:center;gap:22px;padding:22px 44px 22px 24px;border-radius:90px;background:linear-gradient(180deg,#2fd06c,#149a47);box-shadow:0 0 0 2px #ffffff55 inset,0 12px 34px #0a3a2466;color:#fff}}.c{{display:grid;place-items:center;width:96px;height:96px;border-radius:50%;background:#ffffff2b}}.a{{font:600 34px/1.15 Mo;white-space:nowrap}}.n{{font:600 55px/1.16 In;letter-spacing:.5px;white-space:nowrap}}</style><div class=b><div class=c>{WA}</div><div><div class=a>{T[l]['wa']}</div><div class=n>{PHONE}</div></div></div>'''
ct=f'''<style>{F}*{{margin:0}}body{{width:1080px;height:360px;display:grid;place-items:center;text-align:center;font:700 112px/1.04 Cg;color:#0c3a29}}div{{filter:drop-shadow(0 0 16px #fffaee)}}b{{background:linear-gradient(180deg,#b98a34,#8c611b 55%,#b07d2a);-webkit-background-clip:text;color:transparent}}</style><div>{c}</div>'''
json.dump([[wa,'end_wa.png'],[ct,'end_cta.png']],open('end.json','w'))
open('end.cjs','w').write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:360}});for(const [h,o] of require(process.cwd()+'/end.json')){await p.setContent(h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);await p.screenshot({path:o,omitBackground:true})}await b.close()})()")
subprocess.run(['node','end.cjs'],check=True)
q=cv2.imread(AD+'/ui/logo.png',-1).astype('f4');s=np.clip((q[...,2]-q[...,0]-45)/40,0,1)[...,None]      # the golden seal stays gold, the rest turns emerald
q[...,:3]=np.array([41,58,12])*(1-s)+np.array([60,140,190])*s;cv2.imwrite('end_logo.png',cv2.resize(q,(300,int(300*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA).astype('u1'))

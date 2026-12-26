"""pill.py lang : pill_<lang>.png (1080x110), the small "order + WhatsApp number" line that stands through the whole video"""
import sys,os,re,json,base64,subprocess
AD=os.environ['AD'];sys.path.insert(0,AD+'/k');from texts import PHONE
W={'ky':'Буйрутма берүү','ru':'Заказать','kk':'Тапсырыс беру','uz':'Buyurtma berish','tr':'Sipariş verin','en':'Order now'}
l=sys.argv[1];b=lambda f:base64.b64encode(open(AD+'/tex/f/'+f,'rb').read()).decode()
F=''.join("@font-face{font-family:%s;font-weight:600;src:url(data:font/ttf;base64,%s)}"%(n,b(f)) for n,f in(('Mo','Montserrat_600SemiBold.ttf'),('In','Inter_600SemiBold.ttf')))
WA=re.search(r"^WA='(.*)'$",open(AD+'/k/ui.py').read(),re.M)[1]
h=f'''<style>{F}*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:110px;display:grid;place-items:center}}.b{{height:62px;display:flex;align-items:center;gap:13px;padding:0 26px 0 88px;position:relative;border-radius:40px;background:linear-gradient(180deg,#27bf61,#128a3f);box-shadow:0 0 0 1.5px #ffffff66 inset,0 5px 14px #0a3a2450;color:#fff;white-space:nowrap}}.c{{position:absolute;left:-10px;top:-12px;display:grid;place-items:center;width:86px;height:86px;border-radius:50%;background:linear-gradient(180deg,#5bf07c,#1fc24c);border:5px solid #fff;box-shadow:0 4px 12px #0a3a2466}}.c svg{{width:58px;height:58px}}.a{{font:600 27px/1 Mo}}.i{{width:2px;height:28px;background:#ffffff70}}.n{{font:600 31px/1 In;letter-spacing:.3px}}</style><div class=b><div class=c>{WA}</div><div class=a>{W[l]}</div><div class=i></div><div class=n>{PHONE}</div></div>'''
json.dump(h,open('pill.json','w'))
open('pill.cjs','w').write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:110}});await p.setContent(require(process.cwd()+'/pill.json'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);await p.screenshot({path:'pill_%s.png',omitBackground:true});await b.close()})()"%l)
subprocess.run(['node','pill.cjs'],check=True)

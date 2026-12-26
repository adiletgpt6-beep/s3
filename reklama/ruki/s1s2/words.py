"""words.py s1|s2 : the caption, the end card and the logo in six languages in the colours of the site -> w_<site>/"""
import sys,os,re,json,base64,subprocess,numpy as np,cv2
AD=os.environ['AD'];sys.path[:0]=[AD+'/k',os.path.dirname(os.path.abspath(__file__))]
from texts import T,PHONE
from theme import THEME
T['dng']=dict(cta='Динха зыҗиди|*чинтезы*')      # Dungan: one film, S2
site=sys.argv[1];Q=THEME[site];o='w_'+site;os.makedirs(o,exist_ok=True)
b=lambda f:base64.b64encode(open(AD+'/tex/f/'+f,'rb').read()).decode()
F=''.join("@font-face{font-family:%s;font-weight:%d;src:url(data:font/ttf;base64,%s)}"%(n,w,b(f)) for n,w,f in(('Cg',700,'CormorantGaramond_700Bold.ttf'),('Cg',600,'CormorantGaramond_600SemiBold.ttf'),('Mo',600,'Montserrat_600SemiBold.ttf'),('In',600,'Inter_600SemiBold.ttf')))
CAP={                                # a phrase of its own for each site
 's1':dict(e='🔥💍❤️',ky='2027-жылдын эң мыкты<br>тойго чакыруусу',ru='Самое лучшее приглашение<br>на свадьбу 2027',kk='2027 жылдың ең үздік<br>тойға шақыруы',uz='2027-yilning eng zo‘r<br>to‘y taklifnomasi',tr='2027’nin en güzel<br>düğün davetiyesi',en='The best wedding<br>invitation of 2027'),
 's2':dict(e='😍👑✨',ky='Конокторуңуз мындайды<br>али көрө элек',ru='Такого приглашения<br>ваши гости ещё не видели',kk='Қонақтарыңыз мұндайды<br>әлі көрген жоқ',uz='Mehmonlaringiz bunaqasini<br>hali ko‘rmagan',tr='Misafirleriniz böylesini<br>daha önce görmedi',en='Your guests have never<br>seen one like this',dng='2027 нянди дин хо<br>щисы чинтезы'),
 's3':dict(e='😱💚🕊️',ky='Муну ачкан коноктор<br>таң калат',ru='Гости ахнут, когда<br>откроют это приглашение',kk='Мұны ашқан қонақтар<br>таңғалады',uz='Buni ochgan mehmonlar<br>hayratda qoladi',tr='Bunu açan misafirler<br>hayran kalacak',en='Your guests will gasp<br>when they open this')}[site]
EMO=CAP.pop('e')
J=[]
for l in CAP:
    J.append([420,f'''<style>{F}body{{margin:0;width:1080px}}div{{font:600 86px/1.12 Cg;color:{Q['ink']};-webkit-text-stroke:1.8px {Q['ink']};text-align:center;white-space:nowrap;padding:60px 0;text-shadow:0 0 14px rgba({Q['halo']},.95),0 0 40px rgba({Q['halo']},.9)}}span{{font-size:.77em;letter-spacing:2px}}</style><div><p style="margin:0;display:inline-block">{CAP[l]} <span>{EMO}</span></p></div>''',f'{o}/cap_{l}.png'])
    c=re.sub(r'\*(.*?)\*',r'<b>\1</b>',T[l]['cta']).replace('|','<br>')
    J.append([360,f'''<style>{F}*{{margin:0}}body{{width:1080px;height:360px;display:grid;place-items:center;text-align:center;font:700 112px/1.04 Cg;color:{Q['ink']}}}div{{filter:drop-shadow(0 0 16px #fffaee)}}b{{background:{Q['gold']};-webkit-background-clip:text;color:transparent}}</style><div>{c}</div>''',f'{o}/cta_{l}.png'])
json.dump(J,open(o+'/j.json','w'))
open(o+'/j.cjs','w').write("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();for(const [h,t,o] of require(process.cwd()+'/%s/j.json')){await p.setViewportSize({width:1080,height:h});await p.setContent(t);await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>{const q=document.querySelector('p'),d=document.querySelector('div');if(q){let s=86;while(q.offsetWidth>950&&s>50)d.style.fontSize=--s+'px'}});await p.waitForTimeout(120);await p.screenshot({path:o,omitBackground:true})}await b.close()})()"%o)
subprocess.run(['node',o+'/j.cjs'],check=True)
q=cv2.imread(AD+'/ui/logo.png',-1).astype('f4');s=np.clip((q[...,2]-q[...,0]-45)/40,0,1)[...,None]
q[...,:3]=np.array(Q['dark'])*(1-s)+np.array(Q['seal'])*s;cv2.imwrite(o+'/logo.png',cv2.resize(q,(300,int(300*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA).astype('u1'))

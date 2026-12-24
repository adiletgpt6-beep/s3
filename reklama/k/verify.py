"""verify.py file.mp4 ... : what a platform and a viewer would notice: size, frames, sound, dark bars, frozen or broken frames"""
import sys, json, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
def one(p):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-count_packets','-show_streams','-show_format','-of','json',p],capture_output=True,text=True).stdout); v=next(s for s in j['streams'] if s['codec_type']=='video'); a=next((s for s in j['streams'] if s['codec_type']=='audio'),None)
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','scale=108:192:flags=area','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True); F=np.frombuffer(r.stdout,np.uint8).reshape(-1,192,108).astype(float)
    top,bot,mid=F[:,:12].mean((1,2)),F[:,-12:].mean((1,2)),F.mean((1,2)); row=F.mean(2); bars=(row[:,:6].max(1)<14)|(row[:,-6:].max(1)<14); d=np.abs(np.diff(F,axis=0)).mean((1,2)); e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True).stderr; q=[l.split(':')[1].strip() for l in e.splitlines() if l.strip().startswith(('I:','Peak:'))]
    print(p.split('/')[-1],f"{v['width']}x{v['height']} {v['codec_name']} {v['profile']} {v['pix_fmt']} {v['r_frame_rate']} packets {v['nb_read_packets']} decoded {len(F)} | {float(j['format']['duration']):.2f}s {int(j['format']['size'])/1e6:.1f}MB | sound {a['codec_name'] if a else '-'} {a['sample_rate'] if a else ''} {q[:2]} | errors {len(r.stderr)}"); print('   luma top min %.0f mean %.0f | bottom min %.0f mean %.0f | whole min %.0f | frames with a dark bar %d | same as the previous %d | biggest jumps at'%(top.min(),top.mean(),bot.min(),bot.mean(),mid.min(),bars.sum(),(d<.02).sum()),[(int(i)+1,round(float(d[i]),1)) for i in np.argsort(-d)[:10]]); return d
if __name__=='__main__':
    with ThreadPoolExecutor(3) as x: list(x.map(one,sys.argv[1:]))

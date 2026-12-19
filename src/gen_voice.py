"""Supertonic 3 (무료, 로컬) 2번 목소리(F2)로 clips.json 문장을 mp3로 만든다.
    pip install supertonic soundfile numpy   (ffmpeg 필요)
    python3 gen_voice.py 509 510 ...   # 만들 문장 번호(n), 없으면 audio/에 없는 것만
"""
from supertonic import TTS
import numpy as np, soundfile as sf, json, subprocess, os, sys, tempfile
tts=TTS(model="supertonic-3"); st=tts.get_voice_style('F2'); sr=tts.sample_rate
clips=json.load(open('clips.json')); os.makedirs('audio',exist_ok=True)
want=set(map(int,sys.argv[1:]))
for c in clips:
    if c['key'].startswith('cry_'): continue
    name='audio/%02d_%s.mp3'%(c['n'],c['key'])
    if want and c['n'] not in want: continue
    if not want and os.path.exists(name): continue
    wav,_=tts.synthesize(c['text'],voice_style=st,lang='ko' if c['lang']=='ko-KR' else 'en',speed=0.9)
    w=np.asarray(wav).squeeze().astype(np.float32)
    idx=np.where(np.abs(w)>0.01)[0]
    if len(idx): w=w[max(0,idx[0]-int(sr*.06)):min(len(w),idx[-1]+int(sr*.12))]
    tmp=tempfile.mktemp(suffix='.wav'); sf.write(tmp,w,sr)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',tmp,'-ac','1','-b:a','40k',name],check=True); os.remove(tmp)
    print(name)

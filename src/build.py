"""template.html + 데이터 + 목소리 파일을 합쳐서 ../index.html(게임 파일 하나)을 만든다.

    cd src && python3 build.py
"""
import json, base64, os

t = open('template.html', encoding='utf-8').read()
clips = json.load(open('clips.json', encoding='utf-8'))
voice = {}  # 2번 목소리 mp3를 게임 안에 넣는다 (기본 동물 울음 cry_ 제외 — 동물 소리는 아이가 직접 녹음)
for c in clips:
    p = 'audio/%02d_%s.mp3' % (c['n'], c['key'])
    if not c['key'].startswith('cry_') and os.path.exists(p):
        voice[c['key']] = base64.b64encode(open(p, 'rb').read()).decode()
t = t.replace('__ASSETS__', open('figma_svgs2.json', encoding='utf-8').read().strip())
t = t.replace('__CLIPS__', json.dumps(clips, ensure_ascii=False))
t = t.replace('__AUDIO__', json.dumps(voice))
t = t.replace('__ANIMALS__', json.dumps(json.load(open('animals_user.json', encoding='utf-8')), ensure_ascii=False))
open('../index.html', 'w', encoding='utf-8').write(t)
print('index.html', len(t), 'chars ·', len(voice), 'voice clips')

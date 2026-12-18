"""template.html + 데이터 파일을 합쳐서 ../index.html(게임 파일 하나)을 만든다.

    cd src && python3 build.py
"""
import json

t = open('template.html', encoding='utf-8').read()
t = t.replace('__ASSETS__', open('figma_svgs2.json', encoding='utf-8').read().strip())   # 소품 그림(SVG)
t = t.replace('__CLIPS__', json.dumps(json.load(open('clips.json', encoding='utf-8')), ensure_ascii=False))  # 문장 목록
t = t.replace('__AUDIO__', '{}')  # 말소리는 꺼 둠: 목소리 파일을 넣지 않는다
t = t.replace('__ANIMALS__', json.dumps(json.load(open('animals_user.json', encoding='utf-8')), ensure_ascii=False))  # 동물 그림
open('../index.html', 'w', encoding='utf-8').write(t)
print('index.html', len(t), 'chars')

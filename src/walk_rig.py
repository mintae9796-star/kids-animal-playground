import json,re
raw=json.load(open('walk_raw.json'))
au=json.load(open('animals_user.json'))
def cls(name):
    if name=='왼쪽 다리': return 'w-legL'
    if name=='오른쪽 다리': return 'w-legR'
    if re.match(r'왼쪽 (팔|날개|지느러미)$',name): return 'w-armL'
    if re.match(r'오른쪽 (팔|날개|지느러미)$',name): return 'w-armR'
    if name.endswith('신체 파츠'): return 'w-body'
    if name=='바닥 그림자': return 'w-shadow'
    if name in ('왼쪽 눈','오른쪽 눈'): return 'w-eye'
    return None
for k,s in raw.items():
    def rep(m):
        c=cls(m.group(1)); return ' class="%s"'%c if c else ''
    s=re.sub(r'\s+id="([^"]*)"',rep,s)
    s=re.sub(r'\s+width="156" height="154"','',s,count=1)
    s=re.sub(r'>\s+<','><',s).strip()
    need=['w-legL','w-legR','w-body']
    miss=[n for n in need if n not in s]
    if miss: print(k,'missing',miss)
    au[k]['walk']=s
json.dump(au,open('animals_user.json','w'),ensure_ascii=False)
print('ok',sum(len(v['walk']) for v in au.values()))

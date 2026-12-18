import json,re
from svgelements import SVG, Path, Shape
import io
raw=json.load(open('user_animals_raw.json'))
META={ # id, ko, en, hab, cry
1:('bear','곰','bear','forest','으르렁!'),2:('rabbit','토끼','rabbit','grass','깡총깡총!'),3:('dog','강아지','dog','grass','멍멍!'),4:('fox','여우','fox','forest','캥캥!'),
5:('panda','판다','panda','forest','냠냠!'),6:('penguin','펭귄','penguin','snow','뒤뚱뒤뚱!'),7:('chick','병아리','chick','grass','삐약삐약!'),8:('cat','고양이','cat','grass','야옹~'),
9:('koala','코알라','koala','forest','쿨쿨~'),10:('redpanda','레서판다','red panda','forest','끼잉끼잉!'),11:('raccoondog','너구리','raccoon dog','forest','낑낑!'),12:('squirrel','다람쥐','squirrel','forest','쪼르르!'),
13:('deer','사슴','deer','forest','삐익~'),14:('hedgehog','고슴도치','hedgehog','forest','킁킁!'),15:('otter','수달','otter','water','첨벙첨벙!'),16:('monkey','원숭이','monkey','forest','우끼끼!'),
17:('lion','사자','lion','savanna','어흥!'),18:('tiger','호랑이','tiger','forest','크아앙!'),19:('elephant','코끼리','elephant','savanna','뿌우우!'),20:('giraffe','기린','giraffe','savanna','쩝쩝!'),
21:('zebra','얼룩말','zebra','savanna','히힝!'),22:('hippo','하마','hippo','water','하암~'),23:('rhino','코뿔소','rhino','savanna','쿵쿵!'),24:('crocodile','악어','crocodile','water','덥석!'),
25:('polarbear','북극곰','polar bear','snow','으르렁~'),26:('seal','물범','seal','snow','오옹오옹!'),27:('walrus','바다코끼리','walrus','snow','우오오!'),28:('owl','올빼미','owl','forest','부엉부엉!'),
29:('frog','개구리','frog','water','개굴개굴!'),30:('sheep','양','sheep','grass','메에~'),31:('cow','소','cow','grass','음메~'),32:('pig','돼지','pig','grass','꿀꿀!')}
EL_RE=re.compile(r'<(path|ellipse|circle|rect|line|polygon|polyline)\b[^>]*?/>',re.S)
def bbox(el_xml):
    s=SVG.parse(io.StringIO(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 142 142">{el_xml}</svg>'))
    for e in s.elements():
        if isinstance(e,Shape):
            b=e.bbox(with_stroke=False)
            if b: return b
    return None
def classify(b,fill):
    x0,y0,x1,y1=b; w,h=x1-x0,y1-y0; cx,cy=(x0+x1)/2,(y0+y1)/2
    if w<=8.5 and h<=10.5 and 58<=cy<=80 and (cx<63 or cx>79): return 'eyes'
    if abs(x0-26.5)<4 and abs(y0-89)<5 and 15<w<32: return 'armL'
    if abs(x0-89.9)<4 and abs(y0-89)<5 and 15<w<32: return 'armR'
    if cy>=113 and h<=27 and w<=34 and 20<cx<116: return 'legL' if cx<71 else 'legR'
    if w>=38 and 95<=cy<=128: return 'body'
    if h<7 and w>38 and y0>115: return 'body'
    if cy<100: return 'head'
    if cx>100 or cx<40: return 'tail'
    return 'body'
STYLE={'owl':'beak','penguin':'beak','chick':'beak','elephant':'trumpet','rhino':'snort','hippo':'snort','crocodile':'chomp','walrus':'whisker'}
SPG={'beak':'beak','snort':'nose','chomp':'jaw','whisker':'muzzle'}
OUT={}
ORDER=['tail','armL','armR','body','legL','legR','head']
for a in raw:
    n=int(a['name'][:2]); mid,ko,en,hab,cry=META[n]
    svg=a['svg']
    els=EL_RE.findall(svg); full=[m.group(0) for m in EL_RE.finditer(svg)]
    parts={k:[] for k in ORDER}; eyes=[]; mouthc=None; eyeb=[]; mline=[]; dark=[]; teeth=[]; special=[]
    bbs=[bbox(el) for el in full]
    cls=[classify(b,None) if b else 'head' for b in bbs]
    first_arm=next((i for i,c in enumerate(cls) if c=='armL'),0)
    cls=['tail' if (i<first_arm and c=='armR') else c for i,c in enumerate(cls)]
    for i,el in enumerate(full):
        fill=None; b=bbs[i]
        if not b: parts['head'].append(el); continue
        c=cls[i]
        if i<first_arm and (b[0]+b[2])/2>=60: c='tail'
        if mid in ('seal','walrus') and c in ('legL','legR'): c='tail'
        if c=='eyes': eyes.append(el); eyeb.append(b); continue
        st=STYLE.get(mid,'mouth')
        if c=='head' and st in SPG:
            x0,y0,x1,y1=b; cx,cy=(x0+x1)/2,(y0+y1)/2; w=x1-x0
            fm=re.search(r'fill="(#\w+)"',el); f=(fm.group(1).upper() if fm else 'S')
            hit=False
            if st=='beak' and 55<cx<87 and 72<cy<88 and w<25 and (f in ('#F4B952','S')): hit=True
            if st=='snort' and f=='#4A322B' and w<6 and 78<cy<87 and 52<cx<90: hit=True
            if st=='chomp' and 84<cy<96 and w>30 and (f in ('S','#FFFCF4')): hit=True
            if st=='whisker' and cy>=74 and 44<cx<98 and w<52: hit=True
            if hit:
                if not special: parts['head'].append('@@SP@@')
                special.append(el); continue
            parts['head'].append(el); continue
        if c=='head':
            x0,y0,x1,y1=b; cx,cy=(x0+x1)/2,(y0+y1)/2; w=x1-x0
            stroke_only='fill=' not in el
            if stroke_only and 52<cx<90 and 72<cy<96 and w<24 and mid!='elephant':
                mline.append((el,b)); continue
            fm=re.search(r'fill="(#\w+)"',el); f=(fm.group(1).upper() if fm else '')
            if f in ('#4A322B','#543B32') and 52<cx<90 and 72<cy<90 and w<14: dark.append(b)
            if f in ('#FFFCF4',) and 52<cx<90 and cy>85: teeth.append(b)
        parts[c].append(el)
    # eyes: main eyes (largest per side)
    L=[b for b in eyeb if (b[0]+b[2])/2<71]; R=[b for b in eyeb if (b[0]+b[2])/2>=71]
    big=lambda bs: max(bs,key=lambda b:(b[2]-b[0])*(b[3]-b[1])) if bs else None
    closed=''
    for b in (big(L),big(R)):
        if b: cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2; closed+=f'<path d="M{cx-4.5:.1f} {cy:.1f} q4.5 4 9 0" fill="none" stroke="#3A2A22" stroke-width="2.4" stroke-linecap="round"/>'
    if mline:
        el,b=max(mline,key=lambda m:(m[1][1]+m[1][3])/2)
        mline=[m for m in mline if m[0] is el]+[m for m in mline if m[0] is not el and abs(((m[1][1]+m[1][3])/2)-((b[1]+b[3])/2))<3]
        mx=(b[0]+b[2])/2; my=(b[1]+b[3])/2+1.2; rx=max(3.8,min(6.5,(b[2]-b[0])*0.36))
    elif teeth:
        tb=min(teeth,key=lambda b:b[1]); mx=(tb[0]+tb[2])/2; my=tb[1]+1.5; rx=5.5
    elif dark:
        mx=sum((b[0]+b[2])/2 for b in dark)/len(dark); my=max(b[3] for b in dark)+5; rx=4.6
    else: mx,my,rx=71,86,4.6
    if mid=='elephant': mx,my,rx=60.5,90,4.2
    ry=rx*1.18
    mouth=f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#8A3442" stroke="#543B32" stroke-width="1.8"/><ellipse cx="{mx:.1f}" cy="{my+ry*0.45:.1f}" rx="{rx*0.62:.1f}" ry="{ry*0.42:.1f}" fill="#F27F96"/>'
    mc=''.join(m[0] for m in mline)
    st=STYLE.get(mid,'mouth')
    if st!='mouth': mouth=''
    hp=''.join(parts['head']).replace('@@SP@@',f'<g id="{SPG.get(st,"sp")}">{"".join(special)}</g>')
    head=hp+f'<g id="eyes">{"".join(eyes)}</g><g id="eyesC" opacity="0">{closed}</g><g id="mouthC">{mc}</g><g id="mouth" opacity="0">{mouth}</g>'
    body=''
    for k in ORDER:
        inner=head if k=='head' else ''.join(parts[k])
        body+=f'<g id="{k}">{inner}</g>'
    out=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 142 142">{body}</svg>'
    out=re.sub(r'\s+',' ',out).replace('> <','><')
    OUT[mid]=dict(ko=ko,en=en,hab=hab,cry=cry,kind=('sea' if mid in ('seal','walrus') else 'land')+' s-'+STYLE.get(mid,'mouth'),svg=out,counts={k:len(v) for k,v in parts.items()},eyes=len(eyes),mouth=bool(mline) or bool(teeth) or bool(dark))
json.dump(OUT,open('animals_user.json','w'),ensure_ascii=False)
for k,v in OUT.items(): print(k,v['counts'],v['eyes'],v['mouth'])

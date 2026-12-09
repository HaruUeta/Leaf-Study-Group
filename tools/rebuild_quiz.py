"""Render the six recap questions, projection PDF, Kahoot images and answer key.
Run from any working directory with Python 3, librsvg and a Japanese font.
"""
import base64
import json
import subprocess
import tempfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUIZ = ROOT / 'sessions/01-photosynthesis/quiz'
NAVY, MINT, PAPER = '#192f50', '#afdda1', '#faf9f3'
INK, GREEN = '#163a32', '#246450'
COLORS = ['#ac2943', '#225e9d', '#926009', '#287442']
SYMBOLS = ['▲','◆','●','■']

def text(x,y,s,size=34,fill=INK,anchor='middle',weight=600):
    return f'<text x="{x}" y="{y}" font-family="Hiragino Sans, Noto Sans CJK JP, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{escape(s)}</text>'

def box(x,y,w,h,c,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'

def arrow(x1,y1,x2,y2):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#ffcd60" stroke-width="5" marker-end="url(#tip)"/>'

def tag(x,y,s,wide=130):
    return box(x-wide/2,y-31,wide,54,'#eff8e9',20)+text(x,y+8,s,30,NAVY)

def figure(i):
    # The coordinate system represents a 960 x 300 field in every media image.
    s=box(0,0,960,300,NAVY,18)
    if i==0:
        data=base64.b64encode((ROOT/'assets/chloroplast.png').read_bytes()).decode()
        s+=f'<image x="185" y="0" width="600" height="297" xlink:href="data:image/png;base64,{data}"/>'
        return s+text(215,258,'？',48,'white')+arrow(243,237,482,188)
    if i==1:
        s+=box(72,134,816,42,'#96bc70',14)
        for j,(x,w,c) in enumerate([(150,132,'#38ab8d'),(347,102,'#577483'),(535,132,'#38ab8d'),(748,76,'#577483')]):
            s+=box(x,101,w,107,c,32)
        s+=box(773,66,24,45,'#577483',6)+box(733,37,104,48,'#577483',24)
        return s+text(215,73,'光化学系 II',28,'white')+text(602,73,'光化学系 I',28,'white')
    if i in (2,3):
        s+=box(230,104,490,126,'#2c8878',56)
        s+=text(165,62,'光',32,'#ffcf65')+arrow(188,65,274,120)
        if i==2:
            return s+tag(342,157,'Chl')+arrow(422,153,531,153)+tag(612,157,'？')+text(465,256,'励起エネルギー',26,'white')
        return s+tag(322,157,'P680')+text(467,145,'e⁻',27,'white')+arrow(406,164,536,164)+tag(614,157,'？')+text(482,261,'途中の電子伝達体を省略',24,'white')
    if i==4:
        s+=text(480,53,'光化学系 II',30,'white')+box(181,100,598,22,'#96bc70',9)
        s+=box(422,79,115,92,'#38ab8d',28)+box(443,155,76,30,'#96bc70',15)
        return s+tag(289,223,'？')+arrow(370,216,414,184)+arrow(533,185,597,216)+tag(673,224,'O₂')
    s+=box(98,140,764,27,'#96bc70',10)+tag(268,151,'光化学系 II',200)+tag(693,151,'b₆f 複合体',204)
    s+=text(480,134,'PQH₂',30,'white')+arrow(409,153,550,153)
    return s+text(480,67,'ストロマ側',27,'white')+text(480,247,'ルーメン側',27,'white')

def svg(w,h,body):
    defs='<defs><marker id="tip" markerWidth="4" markerHeight="4" refX="3.5" refY="2" orient="auto"><path d="M0 0 L4 2 L0 4 Z" fill="#ffcd60"/></marker></defs>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{defs}{body}</svg>'

def render(src,dest):
    subprocess.run(['rsvg-convert','-o',str(dest),str(src)],check=True)

def build():
    qs=json.loads((QUIZ/'questions.json').read_text())
    assert len(qs)==6 and all(len(q['options'])==4 and 1<=q['correct']<=4 for q in qs)
    for sub in ['cards','media','choices']:
        (QUIZ/sub).mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        pages=[]
        for i,q in enumerate(qs):
            name=q['id']
            art=figure(i)
            diagram=d/(name+'-media.svg')
            diagram.write_text(svg(960,300,art))
            render(diagram,QUIZ/'media'/f'{name}.png')
            body=box(0,0,1440,810,PAPER)
            body+=text(54,63,'葉っぱ勉強会　/　チラコイド反応',26,GREEN,'start')
            body+=text(1380,63,f'{i+1:02d} / 06',27,GREEN,'end')
            title=q['question']
            body+=text(55,157,title,min(56,1310//len(title)),INK,'start')
            body+=f'<g transform="translate(192,188) scale(1.1)">{art}</g>'
            for j,opt in enumerate(q['options']):
                x=52+(j%2)*677
                y=550+(j//2)*111
                body+=box(x,y,656,96,COLORS[j],14)+text(x+48,y+61,SYMBOLS[j],31,'white')
                body+=text(x+92,y+62,opt,min(39,544//len(opt)),'white','start')
                choice=d/(name+f'-{j+1}.svg')
                choice.write_text(svg(880,220,box(0,0,880,220,PAPER)+text(440,131,opt,min(56,810//len(opt)))))
                render(choice,QUIZ/'choices'/f'{name}_{j+1}.png')
            card=d/(name+'.svg')
            card.write_text(svg(1440,810,body))
            render(card,QUIZ/'cards'/f'{name}.png')
            pages.append(card)
        subprocess.run(['rsvg-convert','-f','pdf','-o',str(QUIZ/'quiz.pdf'),*map(str,pages)],check=True)
    guide=['# 司会者用｜6問の正答と解説','','[問題PDF](quiz.pdf) · [問題用画像](media/) · [回答欄用画像](choices/)','','回答欄は順に ▲・◆・●・■。中央には各問の図を入れ、問題文は以下からコピーできます。']
    for q in qs:
        guide+=['',f"## {q['id']}　{q['question']}",'',f"講義PDF p.{q['page']}",'']
        guide += [f"{SYMBOLS[j]} {opt}  " for j,opt in enumerate(q['options'])]
        idx=q['correct']-1
        guide+=['',f"**正答　{SYMBOLS[idx]} {q['options'][idx]}**",'',q['why']]
    (QUIZ/'answers.md').write_text('\n'.join(guide)+'\n')

if __name__=='__main__':
    build()

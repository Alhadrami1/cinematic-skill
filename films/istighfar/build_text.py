#!/usr/bin/env python3
"""Verified on-screen texts -> transparent 3840x2160 PNG layers (HTML shaped by Chromium)."""
import json,sys,subprocess,pathlib,re
H=pathlib.Path(__file__).parent; OUT=pathlib.Path(sys.argv[2]); OUT.mkdir(exist_ok=True,parents=True)
Q=json.load(open(sys.argv[1]))                       # npm quran-json dist/quran.json (Uthmani, Hafs)
def ayah(s,a,start=None,end=None):
    t=Q[s-1]['verses'][a-1]['text']
    if start is not None: t=' '.join(t.split()[start:end])
    return t
N='٠١٢٣٤٥٦٧٨٩'; num=lambda n:'\u06dd'+''.join(N[int(c)] for c in str(n))
q=lambda t:f'<span class=br>﴿</span>{t}<span class=br>﴾</span>'
T={
 'title':('th','هل تُبتلى<br>رغم كثرة الاستغفار؟','' ,172),
 'h2':('th','ليس كلُّ بلاءٍ غضبًا','',150),
 'hadith2':('ns','«إِنَّ عِظَمَ الْجَزَاءِ مَعَ عِظَمِ الْبَلَاءِ،<br>وَإِنَّ اللَّهَ إِذَا أَحَبَّ قَوْمًا ابْتَلَاهُمْ»','رواه الترمذي (٢٣٩٦) وقال: حديث حسن غريب',84),
 'hadith3':('ns','«الْأَنْبِيَاءُ، ثُمَّ الْأَمْثَلُ فَالْأَمْثَلُ»','رواه الترمذي (٢٣٩٨) وقال: حديث حسن صحيح',98),
 'h3':('th','رِفعةٌ في الدرجات','',150),
 'hadith4':('ns','«مَا يُصِيبُ الْمُسْلِمَ مِنْ نَصَبٍ وَلَا وَصَبٍ، وَلَا هَمٍّ وَلَا حُزْنٍ،<br>وَلَا أَذًى وَلَا غَمٍّ، حَتَّى الشَّوْكَةِ يُشَاكُهَا،<br>إِلَّا كَفَّرَ اللَّهُ بِهَا مِنْ خَطَايَاهُ»','رواه البخاري (٥٦٤١)',72),
 'h5':('th','اختبارُ الإيمانِ والصبر','',146),
 'ayah5':('qr',q(ayah(29,2)),'سورة العنكبوت: ٢',76),
 'ayah6':('qr',q(ayah(2,216,-5)),'سورة البقرة: من الآية ٢١٦',96),
 'h7':('th','الاستغفارُ بابُ رحمة','',150),
 'ayah7':('qr',q(ayah(71,10)),'سورة نوح: ١٠',92),
 'hadith7':('ns','«أَنَا عِنْدَ ظَنِّ عَبْدِي بِي»','حديث قدسي — رواه البخاري (٧٤٠٥)',104),
 'ayah8':('qr',q('<br>'.join([' '.join(ayah(21,87,10).split()[:3]),' '.join(ayah(21,87,10).split()[3:])])),'سورة الأنبياء: من الآية ٨٧',80),
 'ayah94':('qr',q(ayah(94,5)+' '+num(5)+' '+ayah(94,6)),'سورة الشرح: ٥ – ٦',84),
 'final':('th','استغفر، اصبر،<br>وأحسن الظن بالله.','',170)}
fonts=(H/'fonts').resolve().as_uri()
css=f'''@font-face{{font-family:Th;src:url({fonts}/ae_Tholoth.ttf)}}@font-face{{font-family:Qr;src:url({fonts}/AmiriQuran-Regular.ttf)}}@font-face{{font-family:Ns;src:url({fonts}/Amiri-Regular.ttf)}}
*{{margin:0;padding:0}}body{{width:1920px;height:1080px;direction:rtl;display:flex;align-items:center;justify-content:center;background:transparent}}
.w{{text-align:center;max-width:1640px}}
.g{{background:linear-gradient(180deg,#fff3cf 0%,#f3dba0 40%,#e0b665 75%,#f4dda4 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
.th{{font-family:Th;line-height:1.42;padding:.25em .3em}}
.ns{{font-family:Ns;line-height:2.0;padding:.1em .3em}} .qr{{font-family:Qr;line-height:2.25;padding:.1em .3em}} .br{{font-family:Ns;padding:0 .12em}}
.src{{font-family:Ns;font-size:37px;color:#f0e5c8;margin-top:6px;line-height:1.7}}
svg{{display:block;margin:0 auto}}'''
def orn(w=620):
    c=w/2; star=lambda r:' '.join(f'{c+r*__import__("math").cos(k*3.14159265/8)*(1 if k%2==0 else .72):.2f},{30+r*__import__("math").sin(k*3.14159265/8)*(1 if k%2==0 else .72):.2f}' for k in range(16))
    return f'''<svg width="{w}" height="60"><defs><linearGradient id="a"><stop offset="0" stop-color="#d9b160" stop-opacity="0"/><stop offset=".5" stop-color="#f3dca0"/><stop offset="1" stop-color="#d9b160" stop-opacity="0"/></linearGradient></defs>
<rect x="0" y="29.2" width="{c-46}" height="1.6" fill="url(#a)"/><rect x="{c+46}" y="29.2" width="{c-46}" height="1.6" fill="url(#a)"/>
<polygon points="{star(20)}" fill="none" stroke="#eccb84" stroke-width="1.6"/><polygon points="{star(10)}" fill="#e2bb6b"/>
<rect x="{c-41}" y="26" width="8" height="8" transform="rotate(45 {c-37} 30)" fill="#e2bb6b"/><rect x="{c+33}" y="26" width="8" height="8" transform="rotate(45 {c+37} 30)" fill="#e2bb6b"/></svg>'''
def kern(h):
    # the Thuluth face leaves wide gaps after non-joining letters: tuck the next letter over their tails
    k=lambda e:f'<i style="margin-left:-{e}em"></i>'; D='[\u064b-\u0652]*'
    h=re.sub(f'([رو]{D})(?=[\u0621-\u064a])',lambda m:m[1]+k(.27),h); h=re.sub(f'(ر{D})(?= )',lambda m:m[1]+k(.13),h)
    h=re.sub('ر(?=،)',lambda m:m[0]+k(.24),h)
    return re.sub('(لا)(?=س)',lambda m:m[1]+k(.07),h)
pages={}
for k,(c,t,s,z) in T.items():
    body=(orn() if k in('title','final') or c in('qr','ns') else '')+f'<div class="{c} g" style="font-size:{z}px">{kern(t) if c=="th" else t}</div>'+(orn() if k in('title','final') else orn(420) if c=='th' else '')+(f'<div class=src>{s}</div>' if s else '')
    pages[k]=f'<!doctype html><meta charset=utf8><style>{css}</style><div class=w>{body}</div>'
json.dump({k:[re.sub("<[^>]+>"," ",v[1]),v[2]] for k,v in T.items()},open(H/'data'/'onscreen_texts.json','w'),ensure_ascii=False,indent=1)
json.dump(pages,open(OUT/'pages.json','w'))
js='''const {chromium}=require('playwright'),fs=require('fs');(async()=>{const o=process.argv[1],P=JSON.parse(fs.readFileSync(o+'/pages.json'));const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});
for(const k in P){fs.writeFileSync(o+'/p.html',P[k]);await p.goto('file://'+o+'/p.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(120);const r=await p.evaluate(()=>{const e=document.querySelector('.w').getBoundingClientRect();return [e.x,e.y,e.width,e.height].map(Math.round).join()+' '+[...document.fonts].filter(f=>f.status=='loaded').map(f=>f.family)});console.log(k,r);await p.screenshot({path:o+'/'+k+'.png',omitBackground:true})}await b.close()})()'''
subprocess.run(['node','-e',js,str(OUT.resolve())],check=True)

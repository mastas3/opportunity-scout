"""One continuous, silent 15 s animated fictional example. Two original localized editions.

This is the generator for the story film on the home pages. It is kept here so the
source of the burned-in label and captions ships with the site. test/site.test.mjs
reads this file and checks the page copy against it. build.py does not import it.

Do not run it from the repository root. It writes relative to the current folder,
so run it inside a separate film workspace that already holds the prerequisites:

    film/assets/pair.svg     the BizCupid mark, the same file as docs/pair.svg
    film/assets/gsap.js      a local copy of GSAP, nothing is fetched at render time
    film/assets/fonts/       the bundled fonts named in the @font-face rules below

It writes film/index.html for English, copies film/assets to film-he/assets and
writes film-he/index.html for Hebrew. Each page is a HyperFrames composition, so
HyperFrames is needed to render the two folders into video.

The rendered story videos and their posters are shipped in docs/story as
en.mp4, en.webp, he.mp4 and he.webp. Re-render and replace those files whenever
the label or a caption changes here.
"""
from pathlib import Path
from shutil import copytree
p = Path("film")
for lng in ["en","he"]:
    en=lng=="en"
    if not en:
        p=Path("film-he")
        copytree("film/assets",p/"assets",dirs_exist_ok=True)
    label="Fictional example · 15 sec" if en else "סיפור מומצא · 15 שניות"
    captions=[
      "You built a shift planner.<br>Who will try it?",
      "Your agent finds a café adviser<br>on BizCupid.",
      "You both say yes.<br>One café tries it Friday, by text.",
      "Friday filled by text? Try next week.<br>If not, stop and ask why."
    ] if en else [
      "בנית כלי לסידור משמרות.<br>מי ינסה אותו?",
      "הסוכן שלך מוצא ב־BizCupid<br>יועצת שמלווה בתי קפה.",
      "שניכם מסכימים להכיר.<br>בית קפה אחד מנסה לסגור שישי בהודעות.",
      "שישי נסגר בהודעות? מנסים עוד שבוע.<br>אם לא, עוצרים ושואלים למה."
    ]
    titles=''.join(f'<div class="line" id="line{i}">{caption}</div>' for i,caption in enumerate(captions))
    cells=''.join(f'<rect class="slot{" fri" if col==4 else ""}" x="{209+col*96}" y="{538+row*77}" width="81" height="58" rx="14" fill="{["#e7d9bd","#dd6628","#5fa79e","#fab34c"][0 if v=="0" else int(v)]}"/>' for row,line in enumerate(["11200","02023","00311","22301"]) for col,v in enumerate(line))
    awning=''.join(f'<path d="M{1190+j*60} 535v40a30 30 0 0 0 60 0v-40l{-10*(j+1)+45} -104h-50Z" fill="{["#fff0c9","#e2602c"][j%2]}"/>' for j in range(9))
    html="""<!doctype html><html lang="LANG"><head><meta charset="utf-8"><script src="assets/gsap.js"></script>
<style>
@font-face{font-family:Story;src:url(assets/fonts/FONT.woff2);font-weight:100 900}
@font-face{font-family:StoryLatin;src:url(assets/fonts/fraunces-latin-wght-normal.woff2);font-weight:100 900}
@font-face{font-family:TagLatin;src:url(assets/fonts/dm-sans-latin-wght-normal.woff2);font-weight:100 900}
@font-face{font-family:TagHebrew;src:url(assets/fonts/assistant-hebrew-wght-normal.woff2);font-weight:100 900}
*{margin:0;box-sizing:border-box}#journey{position:relative;width:1920px;height:1080px;background:#fbefd2;color:#133f43;overflow:hidden}
#tag{position:absolute;top:26px;left:0;width:1920px;text-align:center;direction:DIR}
#tag span{display:inline-block;padding:16px 38px;border-radius:60px;background:#133f43;color:#fff9e8;font:650 56px/1 TagLatin,TagHebrew,sans-serif;white-space:nowrap}
.line{position:absolute;top:132px;left:80px;width:1760px;text-align:center;font:650 84px/1.07 Story,StoryLatin,serif;letter-spacing:-.03em;direction:DIR}
#scene{position:absolute;inset:0}#seal{position:absolute;left:858px;top:539px;width:204px}
</style></head><body>
<div id="journey" data-composition-id="journey" data-width="1920" data-height="1080" data-start="0" data-duration="15">
<div class="clip" id="stage" data-start="0" data-duration="15" data-track-index="0" data-track-kind="graphics" data-layout-allow-overlap>
<svg id="scene" viewBox="0 0 1920 1080" aria-hidden="true">
<path fill="#edd6ad" d="M0 798 Q337 990 839 856T1920 738V1080H0Z"/>
<path fill="#d7b889" d="M0 948 Q500 808 1150 927T1920 857V1080H0Z"/>
<g fill="#123d42" opacity=".16"><ellipse cx="449" cy="895" rx="327" ry="25"/><ellipse cx="1460" cy="895" rx="325" ry="25"/></g>
<g id="planner">
<rect x="174" y="405" width="555" height="487" rx="48" fill="#18393b"/>
<rect x="163" y="391" width="555" height="487" rx="48" fill="#fff9e8" stroke="#19393a" stroke-width="10"/>
<path d="M168 501v-54q0-51 51-51h444q50 0 50 51v54Z" fill="#217173"/>
<path d="M280 364v69M600 364v69" fill="none" stroke="#13363a" stroke-width="32" stroke-linecap="round"/>
CELLS
</g>
<g id="question"><circle cx="1460" cy="643" r="242" fill="#f8e3bd" stroke="#c28b55" stroke-width="9" stroke-dasharray="15 18"/><path d="M1370 563C1372 434 1579 463 1540 584Q1531 613 1464 647V682M1464 768v5" stroke-linecap="round" stroke-linejoin="round" stroke="#ba491c" fill="none" stroke-width="52"/></g>
<g id="cafe">
<circle cx="1460" cy="608" r="265" fill="#f2ab44"/>
<rect x="1222" y="462" width="482" height="424" fill="#206867" stroke="#143737" stroke-width="11" rx="12"/>
<path d="M1256 619h219v211h-219Z" fill="#f8d997"/><path d="M1508 619h158v266h-158Z" fill="#103d46"/>
<rect x="1530" y="644" width="115" height="122" fill="#97c4b0"/><circle cx="1540" cy="797" r="11" fill="#ffc067"/>
<path d="M1235 431h450l45 105H1190Z" fill="#e76523"/>AWNING
<path d="M1403 710q60-18 41 24-10 23-36 20" fill="none" stroke="#a54418" stroke-width="14"/>
<path d="M1299 700h117v29a58 58 0 0 1-117 0Z" fill="#be4819"/>
<path d="M1290 792h137" stroke="#823113" stroke-width="12" stroke-linecap="round"/>
<g id="steam" stroke="#fff9ea" stroke-width="11" stroke-linecap="round" fill="none"><path d="M1340 672q13-9 0-22t0-21M1373 672q12-9 0-22t0-21"/></g>
</g>
<g id="wire"><path d="M736 610Q957 378 1182 610" fill="none" stroke="#0c6066" stroke-width="12" stroke-linecap="round" stroke-dasharray="13 26"/><circle id="hub" cx="960" cy="622" r="131" fill="#fff9e8" stroke="#133f43" stroke-width="10"/></g>
<g id="msg">
<path d="M844 530h232a44 44 0 0 1 44 44v112a44 44 0 0 1-44 44H930l-62 58v-58h-24a44 44 0 0 1-44-44V574a44 44 0 0 1 44-44Z" fill="#217173" stroke="#133f43" stroke-width="10" stroke-linejoin="round"/>
<g id="dots" fill="#fff9e8"><circle cx="890" cy="630" r="20"/><circle cx="960" cy="630" r="20"/><circle cx="1030" cy="630" r="20"/></g>
<path id="ask" d="M922 600a38 38 0 1 1 58 32q-20 12-20 30M960 700v2" fill="none" stroke="#fff9e8" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/>
</g>
</svg><img id="seal" alt="" src="assets/pair.svg"><div id="tag"><span>LABEL</span></div>TITLES</div></div>
<script>
const t=gsap.timeline({paused:true,defaults:{ease:"power3.out"}})
t.from(".slot",{duration:.38,scale:.04,transformOrigin:"center",stagger:.065},.2)
.to("#question",{scale:.93,transformOrigin:"center",duration:.85,repeat:2,yoyo:true},.3)
.to("#question",{opacity:0,duration:.23},3.06)
.from("#cafe",{duration:.7,scale:.5,y:310,opacity:0,transformOrigin:"center bottom",ease:"back.out(1.2)"},3.2)
.to("#steam",{y:-22,opacity:.14,repeat:8,yoyo:true,duration:1.21,ease:"sine.inOut"},3.9)
.from("#wire",{scaleX:0,transformOrigin:"center",duration:.65},3.93)
.from("#seal",{scale:0,rotation:-40,duration:.55,ease:"back.out(1.6)"},4.35)
.to("#seal",{rotation:7,duration:.85,yoyo:true,repeat:1},5.02)
.to("#planner",{scale:.92,rotation:3,duration:.36,transformOrigin:"center",repeat:1,yoyo:true},7.1)
.to("#cafe",{scale:.92,rotation:-3,duration:.36,transformOrigin:"center",repeat:1,yoyo:true},7.4)
.to("#seal,#hub",{opacity:0,duration:.25},8.2)
.from("#msg",{scale:0,opacity:0,duration:.5,transformOrigin:"center",ease:"back.out(1.5)"},8.3)
.from("#ask",{opacity:0,scale:.4,transformOrigin:"center",duration:.4,ease:"back.out(1.6)"},10.25)
.to(".fri",{fill:"#dd6628",stagger:.09,duration:.3},8.7)
.to("#dots circle",{y:-14,duration:.28,stagger:.12,repeat:3,yoyo:true,ease:"sine.inOut"},8.85)
.to("#dots",{opacity:0,duration:.18},10.08)
.to(".fri",{opacity:.4,duration:.7,repeat:5,yoyo:true,ease:"sine.inOut"},10.6)
.to("#msg",{scale:1.07,duration:.45,transformOrigin:"center",repeat:1,yoyo:true,ease:"sine.inOut"},12.4)
.to("#ask",{rotation:9,duration:.4,transformOrigin:"center",repeat:1,yoyo:true,ease:"sine.inOut"},13.5)
;[3.2,6.7,10.1].forEach((at,i)=>{
 t.to("#line"+i,{opacity:0,y:-25,duration:.15},at-.15)
 t.from("#line"+(i+1),{opacity:0,y:28,duration:.21},at)
})
window.__timelines={journey:t}
</script></body></html>"""
    for old,new in [('LANG',lng),('FONT','fraunces-latin-wght-normal' if en else 'suez-one-hebrew-400-normal'),('DIR','ltr' if en else 'rtl'),('CELLS',cells),('AWNING',awning),('LABEL',label),('TITLES',titles)]:
        html=html.replace(old,new)
    (p/'index.html').write_text(html)

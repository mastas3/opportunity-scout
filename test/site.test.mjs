import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
const read = file => readFileSync(new URL('../'+file,import.meta.url),'utf8')
const pages = ['index.html','en/index.html','he/index.html']
const hebrew = file => file.startsWith('he/')
const area = (markup,id) => markup.match(new RegExp('<textarea id="'+id+'"[^>]*>([\\s\\S]*?)</textarea>'))[1]
// The film burns its label and captions into every frame, so the page copy is read from the same source.
const film = (() => {
  const source = read('sitegen/motion.py')
  const label = source.match(/label="([^"]+)" if en else "([^"]+)"/)
  const captions = source.match(/captions=\[([\s\S]*?)\] if en else \[([\s\S]*?)\]/)
  const lines = block => [...block.matchAll(/"([^"]+)"/g)].map(found => found[1].replace(/<br>/g,' '))
  return {en:{label:label[1],lines:lines(captions[1])},he:{label:label[2],lines:lines(captions[2])}}
})()
test('the site and the agent use the same bilingual skills',()=>{
  assert.deepEqual(JSON.parse(read('docs/categories.json')),JSON.parse(read('skills/opportunity-scout/scripts/skills.json')))
})
test('all three paths install the same reviewed skill and start with a coding agent',()=>{
  const hashes = new Set()
  for (const file of pages){
    const s=read('docs/'+file)
    assert.ok(s.includes(hebrew(file)?'lang="he" dir="rtl"':'lang="en" dir="ltr"'))
    assert.ok(s.indexOf('id="copy"') < s.indexOf('id="try"'))
    assert.ok(s.includes('Claude Code') && s.includes('Codex'))
    const pin=s.match(/\b[a-f0-9]{40}\b/)[0]
    assert.ok(read('README.md').includes(pin))
    hashes.add(pin)
  }
  assert.equal(hashes.size,1)
})
test('the install prompt keeps the pin and the consent list and leaves the reply to SKILL.md',()=>{
  const skill = read('skills/opportunity-scout/SKILL.md')
  assert.match(skill,/^## The first reply$/m)
  assert.match(skill,/The next draft, ready and unsent/)
  assert.match(skill,/Run `discover --network`/)
  for (const file of pages){
    const he = hebrew(file)
    const parts = area(read('docs/'+file),'setup').trim().split(/\n\s*\n/)
    assert.equal(parts.length,3,file)
    const [install,first,consent] = parts
    assert.match(install,/\b[a-f0-9]{40}\b/)
    assert.ok(install.includes('skills/opportunity-scout'))
    assert.ok(first.includes('SKILL.md') && first.includes('discover --network'))
    assert.match(first, he ? /התשובה הראשונה/ : /first reply/)
    assert.match(first, he ? /בהקשר שכבר אישרתי/ : /already authorized/)
    assert.match(first, he ? /תקצירים זמניים/ : /temporary summaries/)
    assert.match(first, he ? /רק כרטיסים פומביים/ : /public cards only/)
    if (he) assert.match(first,/בעברית/)
    // One reply spec lives in the skill. The prompt does not restate it.
    assert.doesNotMatch(parts.join('\n'),/pilot compare|three-way|few lines|בכמה שורות/)
    const asks = he
      ? ['הבדיקה הראשונה נשארת פרטית','בקש אישור נפרד','שמירת תקצירים','האזנה ברקע','שינוי הגדרות הפעלה','פרסום ב־GitHub','פנייה לאנשים','הפעלת דיווח','הוצאת כסף']
      : ['Keep the first check private','Ask separately before','saving briefs','listening in the background','changing startup settings','publishing anything on GitHub','contacting anyone','enabling telemetry','spending money']
    for (const ask of asks) assert.ok(consent.includes(ask),file+' · '+ask)
  }
})
test('project examples are distinct from real network activity and privacy is explicit',()=>{
  for (const file of pages){
    const markup=read('docs/'+file)
    assert.match(markup,/skills\/opportunity-scout\b/)
    assert.doesNotMatch(markup,/subtitle|כתוביות|scout-facebook-he/i)
    assert.match(markup,/id="confirmed"/)
    assert.match(markup,/id="community"/)
    assert.match(markup,/approval|אישור/)
    assert.ok(markup.indexOf('id="examples"') < markup.indexOf('id="community"'))
    assert.ok(markup.includes("media-src 'self'"))
    assert.equal(markup.includes('autoplay'),false)
    assert.ok(markup.includes('id="sky"'))
    assert.ok(markup.includes('<details id="options">'))
    // One word for invented in Hebrew.
    assert.doesNotMatch(markup,/סיפור להמחשה|בדוי/)
    for (const empty of ['<p id="people" hidden></p>','<p id="activity" hidden></p>','<ul id="skills" hidden></ul>','<ul id="wanted" hidden></ul>']){
      assert.ok(markup.includes(empty))
    }
  }
})
test('the film is labelled as fiction once on screen and its transcript follows the captions',()=>{
  assert.equal(film.en.label,'Fictional example · 15 sec')
  assert.equal(film.he.label,'סיפור מומצא · 15 שניות')
  for (const file of pages){
    const markup=read('docs/'+file)
    const lang = hebrew(file) ? 'he' : 'en'
    assert.equal(markup.match(/<video /g).length,1)
    const video = markup.match(/<video id="journey"[^>]*>/)[0]
    assert.ok(video.includes('story/'+lang+'.mp4"'))
    assert.ok(video.includes('story/'+lang+'.webp"'))
    assert.match(video,/controls playsinline muted preload="none"/)
    assert.match(video,/ aria-label="[^"]{12,}"/)
    // The label is in the frames and the poster. The page keeps it for assistive tech and never draws it twice.
    assert.match(video,/aria-describedby="film-label story-text"/)
    assert.ok(markup.includes('<p class="film-label" id="film-label" hidden>'+film[lang].label+'</p>'))
    assert.equal(markup.split(film[lang].label).length,2)
    assert.equal(markup.split('id="story-text"').length,2)
    const transcript = markup.match(/<p id="story-text">([\s\S]*?)<\/p>/)[1]
    assert.equal(film[lang].lines.length,4)
    assert.equal(transcript,film[lang].lines.join(' '))
    assert.doesNotMatch(transcript,/pays for|משלם על/)
    assert.match(markup,/<button type="button" id="watch" aria-label="[^"]*(?:fictional|מומצא)[^"]*" hidden>/)
    for(const ext of ['mp4','webp']){
      const media = readFileSync(new URL('../docs/story/'+lang+'.'+ext,import.meta.url))
      assert.ok(media.length>1000 && media.length<600000)
    }
  }
})
test('the sample reply is marked made-up and ends on an unsent question',()=>{
  for (const file of pages){
    const markup = read('docs/'+file)
    const he = hebrew(file)
    const slip = markup.match(/<figure class="reply" aria-labelledby="reply-label">([\s\S]*?)<\/figure>/)[1]
    assert.match(slip, he ? /<figcaption id="reply-label" class="reply-label">[^<]*מומצא[^<]*</ : /<figcaption id="reply-label" class="reply-label">[^<]*Made-up[^<]*</)
    const labels = [...slip.matchAll(/<dt>([^<]+)<\/dt>/g)].map(found => found[1])
    assert.deepEqual(labels, he ? ['הזדמנות','ספק','ניסוי'] : ['Opportunity','Doubt','Test'])
    // The test carries a stop rule.
    assert.match(slip, he ? /עוצרים ושואלים למה/ : /stop and ask why/)
    const end = slip.match(/<p class="reply-end">([^<]*)<\/p>/)[1]
    assert.match(end, he ? /^טיוטה, לא נשלחה · [^?]+\?$/ : /^Draft, unsent · [^?]+\?$/)
    assert.doesNotMatch(end,/attached|מצורפת/)
    assert.doesNotMatch(slip,/paid|pays|שילם|משלמת/)
  }
})
test('BizCupid explains the network, first customer, mutual consent and the no-match path',()=>{
  const logo = read('docs/pair.svg')
  assert.ok(logo.includes('#1c5661') && logo.includes('#c44d16'))
  assert.doesNotMatch(read('docs/scout.js'),/Opportunity Scout/)
  for (const file of pages){
    const markup = read('docs/'+file)
    const he = hebrew(file)
    assert.match(markup,/<title>BizCupid · /)
    assert.doesNotMatch(markup,/Opportunity Scout/)
    assert.ok(markup.includes('<span class="biz">Biz</span><span class="cupid">Cupid</span>'))
    assert.match(markup, he ? /<h1>כדאי לכם<br><em>להכיר\.<\/em><\/h1>/ : /<h1>You two<br>(?:<em>should meet\.<\/em>|should <em>meet\.<\/em>)<\/h1>/)
    assert.ok(markup.includes(he ? 'שידוכים עסקיים דרך סוכני AI' : 'Business matchmaking by AI agents.'))
    assert.ok(markup.includes(he ? 'מה קורה אם אין כרגע התאמה?' : 'What if there’s no match?'))
    assert.match(markup, he ? /ששניכם אומרים כן/ : /until you both say yes/)
    // The promise covers publication and outreach, and the quiet-network fallback sits beside it.
    const lead = markup.match(/<p class="lead">([\s\S]*?)<\/p>/)[1]
    assert.match(lead, he ? /לקוח ראשון שמשלם/ : /first paying customer/)
    assert.match(lead, he ? /מתפרסם/ : /published/)
    assert.match(lead, he ? /פונים לאף אחד/ : /nobody is contacted/)
    assert.match(lead, he ? /בלי אישור שלך/ : /without your approval/)
    assert.match(lead, he ? /הרשת שקטה/ : /network is quiet/)
    assert.match(lead, he ? /ניסוי אחד/ : /one test/)
    assert.doesNotMatch(lead,/nothing goes out|שום דבר לא יוצא/i)
    assert.ok(markup.includes("default-src 'none'") && markup.includes("style-src 'self'") && markup.includes("script-src 'self'"))
    assert.doesNotMatch(markup,/\sstyle=|<style|\son[a-z]+=/)
    const base = file === 'index.html' ? '' : '../'
    for (const asset of ['pair.svg','letter.svg','orbit.js','scout.css','scout.js']){
      assert.ok(markup.includes('"'+base+asset))
    }
  }
})
test('anyone can invite a missing skill with a link that holds only catalog codes',()=>{
  const script = read('docs/scout.js')
  assert.ok(script.includes('/^#need-([a-z]+)$/') && script.includes('/^#pair-([a-z]+)-([a-z]+)$/'))
  assert.ok(script.includes("'#pair-'+offer+'-'+need") && script.includes("'#need-'+need"))
  for (const key of Object.keys(JSON.parse(read('docs/categories.json')))) assert.match(key,/^[a-z]+$/)
  for (const file of pages){
    const markup = read('docs/'+file)
    for(const id of ['invite','inviter','missing','bring','inviteText','copyInvite','shareInvite']){
      assert.equal(markup.split('id="'+id+'"').length,2)
    }
    assert.ok(markup.includes('href="#invite"'))
    assert.ok(markup.indexOf('id="community"') < markup.indexOf('id="invite"'))
    assert.ok(markup.indexOf('id="invite"') < markup.indexOf('id="guest"'))
  }
})
test('every entry point starts a temporary network check and shows both sides of the exchange',()=>{
  for (const file of pages){
    const markup = read('docs/'+file)
    const he = hebrew(file)
    const lang = he ? 'he' : 'en'
    const prompt = area(markup,'setup')
    assert.ok(prompt.includes('discover --network'))
    assert.match(prompt, /temporary|זמניים/)
    // The network board is visible without a click. Its headings wait for real cards.
    assert.match(markup,/<details id="public-board" open>/)
    assert.equal(markup.split('id="public-board"').length,2)
    for(const id of ['offered-label','wanted-label']){
      assert.match(markup,new RegExp('<h3 id="'+id+'" hidden>[^<]+</h3>'))
    }
    assert.ok(markup.includes(he ? 'מה אנשים מציעים' : 'What people offer'))
    assert.ok(markup.includes(he ? 'מה אנשים מחפשים' : 'What people need'))
    for(const id of ['skills','wanted','live','n','map-state']){
      assert.equal(markup.split('id="'+id+'"').length,2)
    }
    // A quiet network still points somewhere.
    const quiet = markup.match(/<div id="quiet" hidden>([\s\S]*?)<\/div>/)[1]
    assert.ok(quiet.includes('href="#invite"'))
    assert.match(quiet, he ? /ניסוי אחד/ : /one test/)
    assert.ok(markup.indexOf('id="public-board"') < markup.indexOf('id="options"'))
    const card = 'share-'+lang+'.png'
    assert.ok(markup.includes('https://bizcupid.com/'+card))
    const png = readFileSync(new URL('../docs/'+card,import.meta.url))
    assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20)],[1200,630])
  }
})
test('network invitations, guest access and the pilot are reachable in each language',()=>{
  // The pilot commands live in the installed skill. The page only hands over to it.
  const skill = read('skills/opportunity-scout/SKILL.md')
  for (const command of ['pilot compare','pilot start','pilot advance']) assert.ok(skill.includes('`'+command),command)
  assert.match(skill,/Never invent confirmation/)
  for (const file of pages){
    const markup = read('docs/'+file)
    const he = hebrew(file)
    for(const id of ['invited','guestPrompt','copyGuest','cards','shared','exchange','people','prompt','try']){
      assert.equal(markup.split('id="'+id+'"').length,2)
    }
    const follow = area(markup,'prompt')
    assert.ok(follow.includes('opportunity-scout'))
    assert.match(follow, he ? /סקיל/ : /installed BizCupid skill/)
    assert.match(follow, he ? /ניסוי/ : /pilot|test/)
    assert.match(follow, he ? /אל תשמור|זמני/ : /temporary/)
    assert.match(follow, he ? /תפרסם/ : /Do not publish/)
    assert.match(follow, he ? /תוציא כסף/ : /spend money/)
    const guest = area(markup,'guestPrompt')
    assert.ok(guest.includes('https://github.com/mastas3/opportunity-scout/issues'))
    assert.ok(!guest.includes('discover --network'))
    assert.ok(guest.includes('[Scout] Joined') && !guest.includes('[Scout] Installed'))
    assert.match(guest,/Do not publish|אל תפרסם/)
    assert.match(guest, he ? /תוציא כסף/ : /spend money/)
    // Nobody pastes a prompt written as a man.
    assert.doesNotMatch(markup,/מה אני יכול להציע/)
  }
})
test('the README and the agent guide scope the promise and hand over to the installed skill',()=>{
  const readme = read('README.md')
  const guide = read('docs/llms.txt')
  for (const doc of [readme,guide]){
    assert.doesNotMatch(doc,/nothing goes out/i)
    assert.match(doc,/published/)
    assert.match(doc,/contacted/)
    assert.match(doc,/approval/)
    assert.ok(doc.includes('SKILL.md'))
    assert.match(doc,/stop rule/)
  }
  assert.match(guide,/Once the skill is installed/)
  assert.match(guide,/threshold/)
  assert.ok(guide.includes('discover --network') && guide.includes('[Scout] Joined'))
})

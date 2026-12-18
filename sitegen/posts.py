"""English and Hebrew field notes. A # line is a section heading, > is a quotation.
The [lab] line marks the interactive example. Dates are publication dates.
cover_alt=(en, he) describes the print that render_prints.py draws for the post's metric.
"""
posts = [
 dict(slug="empty-network", metric="solo", date="2026-12-18", kind="experiment",
      search=("Can a business matching network help its first user?", "מה רשת לשידוכים עסקיים יכולה לתת למשתמש הראשון?"),
      cover_alt=("One person among rows of empty outlines under an unplugged cable. Three run slips show 0, 1 and 0 suggestions.",
                 "אדם אחד בין שורות של צלליות ריקות, מתחת לכבל מנותק. שלושה פתקי הרצה מראים 0 הצעות, הצעה אחת ו־0 הצעות."),
      title=("What if I’m the only person here?", "ואם אני היחיד פה?"),
      intro=("I switched off the network and gave BizCupid two made-up projects. Then I changed one word.", "כיביתי את החיבור לרשת ונתתי ל־BizCupid שני פרויקטים מומצאים. אחר כך שיניתי מילה אחת."),
      body=("""I had an awkward question while building BizCupid. If you’re the first person to install a tool that introduces you to other people, what do you get for your trouble?
So I tried it with the network switched off.
I gave the local matcher a cooking game you play with a TV remote. To get a few strangers to try it, I needed a short trailer and somewhere to show it.
The other project was a little tool that cuts previews out of long recordings. Both projects were fictional. I ran the actual matching code.
[lab]
# What the code didn’t know
I’d still have to record a round of the game and try the clip tool on it. All the code knew was that one project needed video and the other could offer it. It hadn’t watched a single frame.
Then I changed the clip tool’s status from “building” to “planned”. The suggestion disappeared. Good. I’ve got plenty of ideas for tools I haven’t built yet. I’d hate to have one of them turn up on my to-do list as the solution to another.
I still needed a place to show the trailer. That’s the question I’d take to the network.
> Who already has a room full of people, a TV and ten minutes to fill?""",
      """כשבניתי את BizCupid נתקעתי בשאלה קצת מביכה. נניח שהתקנת כלי שאמור להכיר לך אנשים, ואף אחד חוץ ממך עוד לא התקין אותו. מה יצא לך מזה?
אז בדקתי מה קורה כשהחיבור לרשת כבוי.
נתתי למנגנון ההתאמה משחק בישול שמשחקים עם השלט של הטלוויזיה. כדי לגרום לכמה אנשים לנסות אותו הייתי צריך סרטון קצר ומקום להקרין אותו.
הפרויקט השני היה כלי שחותך קטעים קצרים מהקלטות ארוכות. המצאתי את שני הפרויקטים לצורך הבדיקה והרצתי עליהם את הקוד של BizCupid.
[lab]
# מה כמעט פספסתי
עדיין הייתי צריך להקליט סיבוב במשחק ולנסות לחתוך אותו. כל מה שהקוד ידע זה שבפרויקט אחד חסר וידאו ובשני יש כלי לווידאו. הוא לא ראה אפילו פריים אחד.
אחר כך שיניתי את הסטטוס של הכלי מ״בפיתוח״ ל״בתכנון״. ההצעה נעלמה. טוב שכך. יש לי מספיק רעיונות לכלים שעוד לא בניתי. רק חסר שאחד מהם יחזור אליי לרשימת המשימות בתור הפתרון לפרויקט אחר.
עדיין חסר לי מקום להקרין את הסרטון. עם השאלה הזאת כבר הייתי יוצא לרשת.
> למי יש חדר מלא באנשים, טלוויזיה ועשר דקות פנויות?""")),
 dict(slug="three-agents", metric="counting", date="2026-12-18", kind="graphic",
      cover_alt=("Noa holds three coding agent windows, Dan one guest chat. Counts: 1 confirmed installation, 2 accounts with active cards.",
                 "נועה מחזיקה שלושה חלונות של סוכני קוד, ודן בועת צ׳אט אחת של אורח. הספירה: חשבון אחד אישר התקנה, לשניים יש כרטיסים פעילים."),
      title=("Three agents. How many people?", "שלושה סוכנים. כמה אנשים?"),
      intro=("A picture of what the BizCupid counter sees when one person uses three agents and a guest joins.", "כך נראית הספירה ב־BizCupid כשאדם אחד משתמש בשלושה סוכנים ואורח מצטרף."),
      body=("[lab]", "[lab]")),
 dict(slug="find-a-marketing-partner", metric="partner", date="2026-12-18", kind="method",
      cover_alt=("A developer, an adviser and a bakery manager by a bakery with a bread loaf, linked by one task and one introduction. Below, a paid pilot coupon.",
                 "מפתח, יועצת ומנהל מאפייה ליד מאפייה עם כיכר לחם, מחוברים במשימה אחת ובהיכרות אחת. מתחתיהם שובר לפיילוט בתשלום."),
      title=("How to find a marketing partner for your app", "איך למצוא שותף לשיווק האפליקציה שלך"),
      intro=("You’ve built the app. Here’s how to test a partnership with one introduction and a small paid pilot.",
             "האפליקציה עובדת. איך בודקים אם מצאתם שותף מתאים בעזרת היכרות אחת ופיילוט קטן בתשלום?"),
      body=("""> I built a shift planner. If you send me a sample roster with made-up names, I’ll turn it into a working demo for your next course. If it helps, would you introduce me to a bakery manager who still handles shift swaps in a group chat?
That’s the message I’d send if I had an app for swapping shifts at bakeries and no customers yet. It goes to someone who already helps bakery owners with staffing. I take a job off her hands and ask for an introduction in return.
# Where would I find her?
I’d start with the customer I want to reach and ask who already helps them with the same problem. I’d ask two bakery owners who set up their current roster and who they call when three people want Friday off. I’d also look at who teaches courses for people opening a bakery.
An adviser like that might spend the evening before each course building sample rosters by hand. I can save her that evening. She might know an owner willing to try the app. I still have to ask.
# How do I get a first paying customer?
Before the trial, I’d ask the manager how long last week’s swaps took. I’d offer a week of setup and support for an agreed fee and ask who can approve it. At the end we compare the time spent, and I ask whether they’d pay to keep using it.
If the adviser likes the demo but nobody agrees to a trial, I’ve learned something about the partnership. I still have zero customers. The bakery, the adviser and the app are fictional.
[lab]
# Can a coding agent find that person?
BizCupid compares the project context you allow with public offers and requests on GitHub. A card saying “I advise bakeries” is a lead. An introduction takes permission from both sides.
If there’s no match, ask your agent for a place to look and the exact question to ask there. You can test a partnership this way before deciding whether you want a cofounder.""",
      """> בניתי כלי להחלפת משמרות. אם תשלחי לי סידור עבודה עם שמות מומצאים, אכין לך הדגמה שאפשר להשתמש בה בקורס הבא. אם זה יעזור לך, תוכלי להכיר לי מנהל מאפייה שעדיין סוגר החלפות בוואטסאפ?
את ההודעה הזאת הייתי שולח אם הייתה לי אפליקציה להחלפת משמרות במאפיות ועדיין לא היה לי אף לקוח. היא מיועדת למישהי שכבר עוזרת לבעלי מאפיות עם סידור העבודה. אני חוסך לה עבודה ומבקש בתמורה היכרות.
# איפה הייתי מחפש אותה?
הייתי מתחיל מהלקוח שאני רוצה להגיע אליו ושואל מי כבר עוזר לו עם הבעיה הזאת. הייתי שואל שני בעלי מאפיות מי בנה להם את סידור העבודה, ולמי הם מתקשרים כששלושה עובדים מבקשים חופש דווקא בשישי. הייתי בודק גם מי מעביר קורסים למי שפותח מאפייה.
אולי יש יועצת שיושבת ערב שלם לפני כל קורס ומכינה סידורי עבודה לדוגמה. אני יכול לחסוך לה את הערב הזה. אולי היא מכירה מנהל שישמח לנסות את האפליקציה. את זה צריך לברר.
# איך מגיעים ללקוח משלם ראשון?
לפני הניסוי הייתי שואל את המנהל כמה זמן לקחו ההחלפות בשבוע שעבר. הייתי מציע שבוע של הקמה וליווי במחיר מוסכם ומברר מי יכול לאשר את התשלום. בסוף השבוע בודקים כמה זמן זה לקח הפעם ושואלים אם שווה לו לשלם כדי להמשיך.
אם היועצת אהבה את ההדגמה ואף אחד לא הסכים לנסות, למדתי משהו על השותפות. עדיין יש לי אפס לקוחות. המאפייה, היועצת והאפליקציה מומצאות.
[lab]
# סוכן קוד יכול למצוא את האדם הזה?
BizCupid משווה את מה שהרשיתם לו לקרוא על הפרויקט להצעות ולבקשות פומביות ב־GitHub. אם מישהי כתבה שהיא מלווה מאפיות, זו סיבה לשאול. היכרות דורשת הסכמה של שני הצדדים.
אם אין התאמה ברשת, בקשו מהסוכן מקום שכדאי לחפש בו ושאלה ששווה לשאול שם. אפשר לנסות לעבוד יחד לפני שמחליטים אם להקים חברה משותפת.""")),

 dict(slug="one-label", metric="ranking", search=("How BizCupid’s matcher ranks three made-up cards","איך הקוד של BizCupid מדרג שלושה כרטיסים מומצאים"), date="2026-12-18", kind="experiment",
      cover_alt=("A podium with the shop group first and the café adviser second. Her Distribution label is torn off and a switch is set to Design.",
                 "פודיום שבו מנהל הקהילה במקום הראשון ויועצת בתי הקפה במקום השני. תגית ההפצה שלה נתלשה, והמתג עומד על עיצוב."),
      title=("I changed one label. A different person came first.","שיניתי תגית אחת. פתאום מישהו אחר עלה למקום הראשון."),
      intro=("Three fictional profiles, one real run of BizCupid. Try guessing who a developer should meet before you see the results.",
             "שלושה כרטיסים מומצאים והרצה אמיתית של BizCupid. למי הייתם מחברים מפתח של כלי לסידור משמרות?"),
      body=("""Say I’ve just built a shift planner. I can automate a weekly roster. What I need is a shop willing to try it.
I gave the matching code three made-up people. The first also builds scheduling software and needs a designer. The second advises five cafés and needs help automating a roster. The third runs a group of shop owners and wants a video.
I’d call the café adviser. The first run put her at the top. Nobody was contacted.
[lab]
# What changed?
I left the adviser’s sentence alone. I changed the category she offered from distribution to design. She still sounded like someone who could get me into a café. Now the shop group came first.
The helper checks two directions on the same project. Can I do what she needs? Can she do what I need? Her new label broke the second link. The other software maker had the most familiar vocabulary, yet neither of us offered the thing the other wanted.
# The question I’d ask before an introduction
> The adviser mentions five cafés. Has she offered an introduction to one of them, or am I assuming that?
I care more about that answer than about who ranked first. I’d want my agent to point out the mismatch between her words and her label and ask me to check it. I don’t want to start a conversation having already counted five customers nobody promised me.
This was a local test of the matching helper with three fresh cards. A human or coding agent can still read the descriptions and disagree with the ordering.""",
      """נניח שבניתי כלי לסידור משמרות. אני יודע להפוך את הכנת הסידור השבועי לאוטומטית. מה שחסר לי זה עסק שמוכן לנסות.
הכנסתי למנגנון ההתאמה שלושה כרטיסים מומצאים. הראשון שייך למפתח שבנה כלי דומה ומחפש עיצוב. השנייה מלווה חמישה בתי קפה ורוצה לחסוך זמן בהכנת הסידור. השלישי מנהל קהילה של בעלי חנויות ומחפש מישהו שיכין לו סרטון.
אני הייתי מתחיל מהיועצת. גם בהרצה הראשונה היא עלתה למקום הראשון. אף אחד לא קיבל הודעה.
[lab]
# מה השתנה?
את המשפט של היועצת השארתי בדיוק כמו שהוא. שיניתי רק את התגית של מה שהיא מציעה, מהפצה לעיצוב. כשקוראים את הטקסט עדיין נשמע שהיא יכולה לחבר אותי לבית קפה. אבל עכשיו מנהל הקהילה מופיע ראשון.
הקוד בודק שני כיוונים באותו פרויקט. האם אני יכול לתת לה את מה שחסר לה? והאם היא מציעה משהו שחסר לי? ברגע ששיניתי את התגית נעלם החיבור בכיוון השני. דווקא המפתח שהשתמש במילים הכי דומות לשלי נשאר בחוץ. שנינו בנינו כמעט אותו דבר ואף אחד מאיתנו לא נותן לשני את מה שחסר לו.
# מה הייתי שואל לפני שמבקשים היכרות
> היא כתבה שהיא מלווה חמישה בתי קפה. היא הציעה לחבר אותי לאחד מהם, או שאני פשוט מניח את זה?
מבחינתי זו שאלה הרבה יותר מעניינת מהמיקום ברשימה. הייתי רוצה שהסוכן שלי ישים לב לפער בין התיאור לתגית ויציע לי לבדוק אותו. די מביך להתחיל שיחה כשכבר ספרתי חמישה לקוחות שאף אחד לא הבטיח לי.
זו בדיקה מקומית של הקוד עם שלושה כרטיסים חדשים. אפשר לקרוא את התיאורים ולהגיע למסקנה אחרת.""")),
 dict(slug="falafel-remote",metric="remote", search=("Playing Falafel Rush with a TV remote","איך משחקים בפלאפל בלחץ עם שלט של טלוויזיה"),date="2026-12-18",kind="app",
      cover_alt=("A TV with bowls of salad, pickles, chilli and tahini, cursor on the tahini, and a remote. 8 presses if the cursor jumps back, 5 if it stays.",
                 "טלוויזיה עם קערות סלט, חמוצים, חריף וטחינה, הסמן על הטחינה, ושלט. 8 לחיצות כשהסמן חוזר להתחלה, 5 כשהוא נשאר במקום."),
      title=("Can you serve 38 orders with a TV remote?","אפשר להגיש 38 מנות עם שלט של טלוויזיה?"),
      intro=("A 90-second shift in Falafel Rush exposed a tiny design decision. Where does the cursor go after you pick an ingredient?",
             "במשמרת של 90 שניות בפלאפל בלחץ, השאלה הכי חשובה היא לאן עובר הסמן אחרי שבוחרים תוספת."),
      body=("""On a phone I can tap the same ingredient twice without looking away from the order. Put that same counter on a TV and every trip back to the beginning of the menu costs me button presses.
Here’s a stripped-down example. The order needs two portions of tahini. Imagine a row of four ingredients. The cursor starts on the first one, and tahini is fourth.
[lab]
# What I changed in the game
The TV version of Falafel Rush has a visible focus ring. When the counter redraws, it remembers the selection. Holding an arrow moves through the choices, but holding OK doesn’t keep adding ingredients. Back pauses the game and leaves Resume selected.
In one automated browser run using remote-style inputs, the game served 38 orders in 90 seconds, all correct, with no burned batches. That tells me a complete shift is possible using those controls. It doesn’t tell me how a person on the couch will do with a physical remote.
# Try it on your busiest screen
Take the busiest screen in your app and put the mouse away. Try doing the same task three times. Count the extra moves after the first one.
I’d try this on an invoice screen too. If a bookkeeper enters twenty receipts from the same supplier, why do they have to find that supplier twenty times?""",
      """בטלפון אני יכול ללחוץ פעמיים על הטחינה בלי להוריד את העיניים מההזמנה. בטלוויזיה, כל פעם שהסמן קופץ לתחילת השורה צריך לעשות שוב את כל הדרך עם החצים.
הנה גרסה קטנה של הבעיה. הזמינו פעמיים טחינה. יש ארבע תוספות בשורה, הסמן מתחיל בראשונה והטחינה נמצאת במקום הרביעי.
[lab]
# מה שיניתי במשחק
בגרסת הטלוויזיה של פלאפל בלחץ יש מסגרת ברורה סביב התוספת שנבחרה. כשהדלפק מתעדכן, הבחירה נשמרת. לחיצה ארוכה על חץ ממשיכה להזיז את הסמן. לחיצה ארוכה על אישור לא מוסיפה עוד ועוד טחינה. לחיצה על חזרה עוצרת את המשחק ומשאירה את הסמן על המשך.
בהרצה אוטומטית בדפדפן עם פקודות שמדמות שלט הוגשו 38 מנות ב־90 שניות. כולן היו נכונות ואף נגלה לא נשרפה. זה אומר שאפשר לסיים משמרת עם הכפתורים האלה. עדיין מעניין אותי איך זה ירגיש למי שיושב על הספה עם שלט אמיתי.
# בדיקה שאפשר לקחת לכל אפליקציה
פתחו את המסך הכי עמוס במוצר שלכם, שימו את העכבר בצד ובצעו את אותה פעולה שלוש פעמים. ספרו כמה תנועות מיותרות נוספו בפעם השנייה והשלישית.
הייתי מנסה את זה גם במסך של הנהלת חשבונות. אם מישהו מקליד עשרים קבלות מאותו ספק, למה הוא צריך למצוא אותו ברשימה עשרים פעם?""")),
 dict(slug="sound-of-a-cut",metric="sound", search=("How timing changes the impact of a sound effect","איך התזמון משנה אפקט קולי בסרט"),date="2026-12-18",kind="experiment",
      cover_alt=("Two sound clips, A and B, identical up to 0.8 seconds. Then a heavy weight thumps down in A and a ball bounces away in B.",
                 "שני קטעי סאונד, A ו־B, זהים עד 0.8 שניות. אחר כך משקולת כבדה נוחתת בחבטה ב־A, וכדור מקפץ הלאה ב־B."),
      title=("What just hit the floor?","מה נפל עכשיו על הרצפה?"),
      intro=("Two seconds of sound. One tiny edit. Listen before looking at the recipe.",
             "שתי שניות של סאונד ושינוי קטן אחד. קודם תקשיבו, אחר כך תפתחו את המתכון."),
      body=("""Close your eyes for this one. Imagine something flying past you from left to right and hitting the floor. What was it made of? Would you get out of its way?
I made two versions of that moment with Short Film SFX, a tool I built for adding sound to short films. Try both at a comfortable volume. Headphones help.
[lab]
# What stayed the same
The two uncompressed tracks are sample-for-sample identical for the first 0.8 seconds. The same rush of air starts at 0.24 seconds, a little to the left. Both landings are slightly to the right. I kept the volume settings and the timing the same.
On a film, I’d try this before changing the picture. If a suitcase lands and it feels empty, leave the shot alone. Give it a heavier landing and watch again. If the suitcase suddenly seems full, I just saved myself another render.
# Make your own version
Both little score files are below. Each describes two sounds and when to play them. With Short Film SFX, change the start of the second sound from 0.8 to 1.1 and render again. Now there’s a gap after the rush of air. Does the object feel higher up?""",
      """נסו רגע לעצום עיניים. משהו חולף לידכם משמאל לימין ונוחת על הרצפה. ממה הוא עשוי? הייתם זזים הצידה?
הכנתי שתי גרסאות של הרגע הזה עם Short Film SFX, כלי שבניתי כדי להוסיף קול לסרטים קצרים. כדאי להתחיל בעוצמה נמוכה. אם יש אוזניות, עוד יותר טוב.
[lab]
# מה השארתי כמו שהוא
ב־0.8 השניות הראשונות שתי ההקלטות המקוריות זהות בכל דגימה. אותה אוושה מתחילה אחרי 0.24 שניות, קצת משמאל. בשני המקרים הנחיתה קצת מימין. השארתי את התזמון ואת הגדרות העוצמה כמו שהיו.
בסרט הייתי בודק את זה לפני שאני משנה את התמונה. אם מזוודה נופלת והיא מרגישה ריקה, אפשר לתת לה צליל נחיתה כבד יותר ולצפות שוב. אם פתאום היא מרגישה מלאה, חסכתי עוד רינדור.
# נסו לשנות דבר אחד
למטה יש שני קובצי הוראות. כל אחד מתאר שני צלילים ומתי לנגן אותם. עם Short Film SFX אפשר להזיז את הצליל השני מ־0.8 ל־1.1 שניות ולהפיק שוב. עכשיו יש רגע של שקט אחרי האוושה. נשמע שהוא נפל מיותר גבוה?""")),
 dict(slug="two-agents",metric="handoff", search=("How two coding agents share a decision with GAP","איך שני סוכני קוד משתפים החלטה דרך GAP"),date="2026-12-18",kind="method",
      cover_alt=("A brick wall with one slot. The draft and review notes stay locked on one side; one approved answer of 2,061 characters crosses. No file edits.",
                 "קיר לבנים עם פתח אחד. הטיוטה והערות העריכה נשארות נעולות בצד אחד, ותשובה מאושרת אחת של 2,061 תווים עוברת. בלי עריכת קבצים."),
      title=("What should my agent tell yours?","מה הסוכן שלי אמור לספר לשלך?"),
      intro=("I opened a third copy of a conversation in a local test. I wanted to see which parts of the first two conversations survived.",
             "פתחתי עותק שלישי בניסוי מקומי כדי לבדוק מה נשאר משתי השיחות הראשונות."),
      body=("""Imagine you’re helping a shop import invoices. Your agent has a sample file, your private notes and an early reply that sounded a bit too confident. My agent needs the answer to a single question. What should a refund do to the total?
I want to open a new chat tomorrow and see the answer. I also want your first draft to stay on your side.
# What reached the third copy
I tested the Guided Agent Protocol with two simulated participants, a local Git repository and a third fresh copy. The test used a fictional question and a deliberately long answer. A marker went into the first draft and a different marker into the private revision instructions.
The third copy had one approved answer, all 2,061 characters, including its final restriction. Neither private marker appeared in shared history. A second attempt to publish the answer failed. A proposed file write also failed because the agreed scope allowed discussion only.
[lab]
# The next morning
This is what I’d ask my coding agent after both people have set up a private channel.
> Check only the channel we agreed to use. Show me the last decision, what’s waiting for me and who’s doing what next. Draft my reply privately. Show me the recipient and the exact text before sending anything.
The approvals in the test were simulated. A real invitation still needs both people to check who’s on the other end and agree on the same question. The protocol can’t stop someone from pasting private notes into another app.""",
      """נניח שאתם עוזרים לחנות לייבא חשבוניות. לסוכן שלכם יש קובץ לדוגמה, הערות פרטיות וטיוטה ראשונה שנשמעה קצת בטוחה מדי בעצמה. הסוכן שלי צריך תשובה לשאלה אחת. מה זיכוי אמור לעשות לסכום הכולל?
מחר בבוקר אני רוצה לפתוח שיחה חדשה ולראות את התשובה. את הטיוטה הראשונה שלכם אני מעדיף להשאיר אצלכם.
# מה הגיע לעותק השלישי
בדקתי את GAP עם שני משתתפים מדומים, מאגר Git מקומי ועותק שלישי נקי. בניסוי השתמשתי בשאלה מומצאת ובתשובה ארוכה בכוונה. הכנסתי סימן זיהוי לטיוטה הראשונה וסימן אחר להוראות העריכה הפרטיות.
בעותק השלישי הופיעה תשובה מאושרת אחת. כל 2,061 התווים הגיעו, כולל ההסתייגות בסוף. שני סימני הזיהוי נשארו מחוץ להיסטוריה המשותפת. ניסיון לפרסם את אותה תשובה שוב נחסם. גם בקשה לכתוב לקובץ נחסמה כי אישרנו שיחה בלבד.
[lab]
# למחרת בבוקר
אחרי ששני הצדדים סיכמו על ערוץ פרטי והגדירו אותו, זה מה שהייתי מבקש מהסוכן שלי.
> בדוק רק את הערוץ שעליו סיכמנו. תראה לי מה ההחלטה האחרונה, מה מחכה לי ומי עושה מה עכשיו. נסח לי תשובה בפרטי. לפני שליחה תראה לי למי היא מיועדת ומה בדיוק כתוב בה.
האישורים בניסוי היו מדומים. בחיבור אמיתי עדיין צריך לוודא מי בצד השני ולהסכים על אותה שאלה. הפרוטוקול לא יכול למנוע מאדם להעתיק הערות פרטיות לאפליקציה אחרת.""")),
 dict(slug="time-saved",metric="pricing", search=("How to price a paid pilot using time saved","איך לתמחר פיילוט בתשלום לפי הזמן שנחסך"),date="2026-12-18",kind="method",
      cover_alt=("A clock with a 40-minute slice lifted out and a note, still closes at midnight. A four-week pilot receipt with made-up numbers leaves 60.",
                 "שעון עם פלח של 40 דקות והכיתוב עדיין סוגר בחצות. לצידו קבלה של פיילוט בן ארבעה שבועות, עם מספרים מומצאים, שנשאר בה 60."),
      title=("Would you pay for 40 minutes back?","כמה הייתם משלמים כדי לקבל 40 דקות בחזרה?"),
      intro=("A café pays for software. The manager still works the same shift. Where did the money go?",
             "בית הקפה משלם על תוכנה. המנהל עדיין עובד את אותה משמרת. איפה החיסכון?"),
      body=("""In BizCupid’s fictional café story, a manager spends an hour a week changing the shift plan. A new tool gets it down to twenty minutes. It’s tempting to multiply those forty minutes by the manager’s hourly rate and put the answer on a sales page.
The manager still closes at midnight. Payroll hasn’t moved.
# Try the numbers
These are made-up figures for a four-week trial. Include the time the manager spends checking the new schedule, fixing mistakes and helping staff get started. Use a value for an hour in any currency you like.
[lab]
# What I’d measure first
I’d ask the manager to show me the last shift change. When did the first message come in? When did everyone finally know who was showing up? How much of that time was active work?
If the manager uses the extra time to call back two catering customers who would otherwise have gone elsewhere, that’s worth investigating. If the only change is fewer messages on a Sunday, the manager might still gladly pay. I’d ask which of those they care about.
# The question for week two
> Would you like to keep using this next week for the price we discussed? If you’d rather go back to the old way, what made that easier?
Until someone pays, the result in the calculator is a reason to have a conversation.""",
      """בסיפור המומצא על בית הקפה ב־BizCupid, המנהל משקיע שעה בשבוע בשינויים בסידור העבודה. כלי חדש מוריד את זה לעשרים דקות. מפתה להכפיל את ארבעים הדקות שהתפנו בשכר השעתי שלו ולשים את התוצאה בעמוד המכירה.
רק שהמנהל עדיין סוגר בחצות. הוצאות השכר נשארו בדיוק אותו דבר.
# שחקו עם המספרים
אלה נתונים מומצאים לניסוי של ארבעה שבועות. הכניסו לחישוב גם את הזמן שלוקח לבדוק את הסידור החדש, לתקן טעויות ולהסביר לעובדים איך מתחילים. אפשר לחשב בכל מטבע, כל עוד משתמשים באותו מטבע לכל הסכומים.
[lab]
# מה הייתי בודק קודם
הייתי מבקש מהמנהל להראות לי את החלפת המשמרת האחרונה. מתי הגיעה ההודעה הראשונה? מתי כולם כבר ידעו מי מגיע? כמה זמן מתוך זה הוא באמת עבד על הסידור?
אם בזמן שהתפנה הוא חזר לשני לקוחות שרצו להזמין מגשי אירוח וכמעט הלכו למקום אחר, יש פה משהו ששווה לבדוק. ויכול להיות שעצם זה שהטלפון שלו מצלצל פחות ביום ראשון שווה לו כסף. הייתי שואל מה משני הדברים יותר חשוב לו.
# השאלה לשבוע השני
> מתאים לך להמשיך עם הכלי בשבוע הבא במחיר שדיברנו עליו? אם נוח לך יותר לחזור לשיטה הישנה, מה היה קל יותר שם?
עד שמישהו משלם, התוצאה במחשבון היא סיבה טובה לפתוח שיחה."""))
]

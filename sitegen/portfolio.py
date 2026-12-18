# IDs are also the closed set of project link events in metrics.js and firestore.rules.
# {locale} allows different English and Hebrew URL bases.
# The footer keeps every project behind one summary row. About pages show it open.
# {n} is the number of projects, counted by the generator.
shelf = ('All {n} projects', 'כל {n} הפרויקטים')
groups = {
    'human_design': ('Human Design', 'עיצוב אנושי'),
    'more': ('Creative tools and games', 'כלים ליוצרים ומשחקים'),
}

featured = [
    ('pardes','https://pardes.studio/','Pardes.studio','Pardes.studio',
     'Explore Hebrew texts and gematria.','לחפש במקורות ולגלות גימטריות.'),
    ('portrait','https://pardes.studio/#/portrait','Name portraits','דיוקן לפי שם',
     'Preview a print for one or two names.','לראות איך שם אחד או שניים נראים כהדפס.'),
    ('service','https://stasmaksin.netlify.app/{lang}/','Custom automation','אוטומציה לעסקים',
     'Get a plan for a task your team repeats.','לקבל תוכנית למשימה שחוזרת על עצמה בעסק.'),
    ('learn','https://stasmaksin.netlify.app/{lang}/learn/','1:1 AI lessons','שיעורי AI אישיים',
     'Bring a real task to a one-on-one lesson.','שיעור אישי על משימה שחשובה לך.'),
]

human_design = [
    ('graph','https://bodygraph-taupe.vercel.app/','3D Bodygraph','מפה בתלת־ממד',
     'See how the sky becomes a Human Design chart.','לראות איך מפת השמיים הופכת למפת עיצוב אנושי.'),
    ('prophecy','https://2027prophecy.com/','2027 Prophecy','2027 Prophecy',
     'Explore the free reading in English.','קריאה אישית בחינם באנגלית.'),
    ('fieldnotes','https://hd20270215.netlify.app/{locale}','Field Notes','רשימות מהשטח',
     'Read the Human Design archive.','לקרוא בארכיון העיצוב האנושי.'),
    ('radar','https://2027prophecy.com/radar/','Radar · Hebrew','ספגטי קוסמי',
     'Read an illustrated Hebrew edition about Human Design.','גיליון מאויר על מה שקורה בעולם העיצוב האנושי.'),
]

more = [
    ('intent','https://github.com/mastas3/portable-intention','Portable Intention','Portable Intention',
     'Move a goal from one agent to another.','להעביר משימה מסוכן אחד לאחר.'),
    ('film','https://github.com/mastas3/short-film-director','Short Film Director','Short Film Director',
     'Turn an idea into a narrated short film.','להפוך רעיון לסרט קצר עם קריינות.'),
    ('sfx','https://github.com/mastas3/short-film-sfx','Short Film SFX','Short Film SFX',
     'Make stereo sound effects on your computer.','ליצור אפקטים קוליים בסטריאו במחשב שלך.'),
    ('character','https://github.com/mastas3/nano-banana-character-bible','Character Bible','מדריך דמויות',
     'Keep a character recognizable across shots.','לשמור על המראה של אותה דמות בין סצנות.'),
    ('falafel','https://falafel-rush.netlify.app/','Falafel Rush','פלאפל בלחץ',
     'Run a falafel stand for 90 hectic seconds.','לנהל דוכן פלאפל במשך 90 שניות של לחץ.'),
    ('village','https://hidden-village-tycoon.netlify.app/','Hidden Village Tycoon','Hidden Village Tycoon',
     'Build a village and put its residents to work.','להקים כפר ולמצוא תפקיד לכל תושב.'),
    ('playa','https://playa-the-space-between.netlify.app/','The Space Between','The Space Between',
     'Walk through a desert art installation in 3D.','לשוטט בין פסלים במדבר בתלת־ממד.'),
]

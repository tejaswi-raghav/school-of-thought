import json,glob,re,os
D='/tmp/claude-tool-results/fc30d58f-7c7b-575b-8085-a0b596d7baf7/'
def md(k=None,url=None):
    if k: return json.load(open(glob.glob(D+'*'+k+'*')[0]))['markdown']
    for f in glob.glob(D+'*Firecrawl*.json'):
        try: d=json.load(open(f))
        except Exception: continue
        if url in d.get('metadata',{}).get('sourceURL',''): return d['markdown']
    raise Exception(url)
def body(t):
    t=t.replace('\r',''); a=t.find('*** START'); a=t.find('\n',a); b=t.find('*** END'); return t[a:b if b>0 else None]
cl=lambda s:re.sub(r'\s+',' ',re.sub(r'\[[^\]]{0,4}\]|_','',s)).strip()
P=[]
BAD=re.compile(r"\b(wom[ae]n|females?|jews?|jewish|negro\w*|semit\w*|race|races|racial|breeding|slave|slaves|castes?|savages?|barbarian\w*|whip|cripples?|christian\w*|pyaemia|mohammed\w*|harlot\w*|concubin\w*|poison\w*|suicid\w*|voluntary death|smoky|kill (him|my|thy)self|get away out of life|depart from life|quit life)\b",re.I)
def add(w,txt,cite,url):
    txt=cl(txt); n=len(txt.split())
    if n<14 or n>125 or BAD.search(txt): return
    P.append(dict(w=w,t=txt,c=cite,u=url))
def pack(paras,lo=45,hi=105):   # join short paragraphs, split long ones on sentences
    out=[];cur=''
    for p in paras:
        for s in re.split(r'(?<=[.!?;”"])\s+(?=[A-Z“"—])',cl(p)):
            if len((cur+' '+s).split())>hi and len(cur.split())>=20: out.append(cur); cur=s
            else: cur=(cur+' '+s).strip()
        if len(cur.split())>=lo: out.append(cur); cur=''
    if cur: out.append(cur)
    return out
# Marcus
t=body(md('430fea86')); marks=[(m.start(),m.group(1)) for m in re.finditer(r'\n\s*(I{1,3}|IV|VI{0,3}|IX|XI{0,2}|X)\.\s*\n',t)]
seq='I II III IV V VI VII VIII IX X XI XII'.split(); 
pos=[];last=t.find('THE THOUGHTS',40000) if t.find('THE THOUGHTS',40000)>0 else 0
for r in seq:
    c=[p for p,g in marks if g==r and p>last]
    if c: pos.append((c[0],r)); last=c[0]
print('med books',[(r,p) for p,r in pos])
ends=[p for p,_ in pos[1:]]+[t.find('INDEX',pos[-1][0]) if t.find('INDEX',pos[-1][0])>0 else len(t)]
for (a,r),b in zip(pos,ends):
    seg=re.sub(r'\n\s*\[[A-Z]\].*?(?=\n\n)','',t[a:b],flags=re.S)
    seg=re.sub(r'^\s*[IVX]+\.\s*(?!1\.)','\n1. ',seg)
    for m in re.finditer(r'\n\s*(\d+)\.\s(.*?)(?=\n\s*\d+\.\s|\Z)',seg,flags=re.S):
        for ch in pack([m.group(2)]): add('mar',ch,f'Marcus Aurelius, Meditations {seq.index(r)+1}.{m.group(1)}, tr. George Long','https://www.gutenberg.org/ebooks/15877')
# Lao Tzu
t=body(md('2fe62522')); t=t[t.find('Ch. 1.'):]; t=t.replace('Ch. 1. 1.','1.\n\n1.',1); exp=1; cuts=[];at=0
while exp<82:
    c=None
    for m in re.finditer(r'(?:^|\n)[ ]*(?:Ch\. )?%d\.(?=[ ]*(?:\n|1\.|[A-Z(]))'%exp,t[at:]):
        rest=t[at+m.end():at+m.end()+40]
        if exp>5 or re.match(r'\s*1\. ?',rest) or re.match(r'\s*\n\s*\n\s*1\.',rest): c=m; break
    if not c: exp+=1; continue
    cuts.append((at+c.start(),exp)); at=at+c.end(); exp+=1
print('tao',len(cuts))
for (a,n),b in zip(cuts,[c[0] for c in cuts[1:]]+[len(t)]):
    s=re.sub(r'\n\s*\d+\.\s','\n\n',t[a:b]); s=re.sub(r'PART (2|II)\.?','',s)
    for ch in pack(re.split(r'\n\s*\n',s),35,100): add('lao',re.sub(r'^\d+\.\s*(\d+\.\s*)?','',ch),f'Tao Te Ching {n}, tr. James Legge','https://www.gutenberg.org/ebooks/216')
# Nietzsche
t=body(md('147f4ce4')); a=[m.start() for m in re.finditer("ZARATHUSTRA.S PROLOGUE",t)][-1]; b=t.find('APPENDIX',a); z=t[a:b]; head='Prologue'
for blk in re.split(r'\n\s*\n\s*\n+',z):
    h=re.match(r'\s*([IVXL]+)\.\s+([A-Z][A-Z ,’\'\-—.]+)\s*$',blk.split('\n\n')[0].strip())
    if h: head=h.group(2).strip(' .').title().replace("’S","’s"); blk='\n\n'.join(blk.split('\n\n')[1:])
    for ch in pack(re.split(r'\n\s*\n',blk)): 
        if not ch.isupper(): add('nie',re.sub(r'^\d+\.\s*','',ch),f'Nietzsche, Thus Spake Zarathustra, “{head}”, tr. Thomas Common','https://www.gutenberg.org/ebooks/1998')
t=body(md('d863c3c1')); a=t.rfind('CHAPTER I. '); b=t.find('FROM THE HEIGHTS',a); z=t[a:b]
for m in re.finditer(r'\n\s*(\d+)\.\s(.*?)(?=\n\s*\d+\.\s[A-Z"]|\Z)',z,flags=re.S):
    for ch in pack(re.split(r'\n\s*\n',re.sub(r'CHAPTER [IVX]+\..*','',m.group(2)))): add('nie',ch,f'Nietzsche, Beyond Good and Evil {m.group(1)}, tr. Helen Zimmern','https://www.gutenberg.org/ebooks/4363')
# Socrates
t=body(md('4e6652d2')); a=t.find('How you, O Athenians'); 
for ch in pack(re.split(r'\n\s*\n',t[a:])): add('soc',ch,'Plato, Apology, tr. Benjamin Jowett','https://www.gutenberg.org/ebooks/1656')
t=body(md('cd7d14b3')); a=t.rfind('PERSONS OF THE DIALOGUE'); cur=None
for sp in re.finditer(r'\n(SOCRATES|CALLICLES|POLUS|GORGIAS|CHAEREPHON):(.*?)(?=\n(?:SOCRATES|CALLICLES|POLUS|GORGIAS|CHAEREPHON):|\Z)',t[a:],flags=re.S):
    if sp.group(1)=='SOCRATES' and len(sp.group(2).split())>40:
        for ch in pack([sp.group(2)]): add('soc',ch,'Plato, Gorgias (Socrates speaking), tr. Benjamin Jowett','https://www.gutenberg.org/ebooks/1672')
# Vivekananda
U='https://en.wikisource.org/wiki/The_Complete_Works_of_Swami_Vivekananda/Volume_1/Karma-Yoga/'
for slug,ti in [('Karma_in_its_Effect_on_Character','Karma in its Effect on Character'),('The_Secret_of_Work','The Secret of Work'),('Freedom','Freedom'),('The_Ideal_of_Karma-Yoga','The Ideal of Karma-Yoga'),('We_help_ourselves,_not_the_world','We Help Ourselves, Not the World'),('What_is_Duty','What is Duty?')]:
    t=md(url='Karma-Yoga/'+slug); t=re.sub(r'!?\[([^\]]*)\]\([^)]*\)',r'\1',t); ps=[p for p in re.split(r'\n\s*\n',t) if len(p.split())>35 and 'Wikisource' not in p and 'Creative Commons' not in p and 'copyright' not in p.lower()]
    for ch in pack(ps): add('viv',ch,f'Vivekananda, Karma-Yoga, “{ti}”',U+slug.replace('Duty','Duty%3F'))
old=open('/home/claude/st/sources_old.js').read(); old=json.loads(old[old.index('{'):old.rindex('}')+1])
for k,v in old.items():
    if v['speaker']=='viv': P.append(dict(w='viv',t=v['text'],c=v['cite'],u=v['url'],k0=k))
K=[('ai','kfoundation.org/?p=57743','Bombay talk, 1981','Computers can already learn, correct themselves, write, compose and play better than masters. If a machine can do all that thought can do, he asks, what is a human being then?'),
('ai','kfoundation.org/?p=57743','Madras talk, 1980','If a machine learns by storing experience and we learn the same way, there is little difference between them. A human being has to find out whether there is an intelligence that is not a store of memory.'),
('ai','kfoundation.org/?p=57743','talks on computers','When machines take over the work of thought, people will either fill the empty time with entertainment and pleasure or turn and look inward. He puts it as a choice each person faces.'),
('ai','kfoundation.org/?p=57743','talks on computers','We are programmed like computers: a machine can be made to say it believes in God, and so have we been, by upbringing, nation and creed.'),
('ai','kfoundation.org/?p=57743','Bombay talk, 1966','Automation will give people great leisure and overturn work and family life. The outer revolution does not by itself change anything inside us.'),
('div','kfoundation.org/krishnamurti-why-is-there-division/','The Flight of the Eagle','Divisions of nation, religion and class, and divisions within ourselves, breed conflict and make us less secure, not more.'),
('div','kfoundation.org/krishnamurti-why-is-there-division/','The Flight of the Eagle','Trying to join the fragments into a whole does not work, because the one doing the joining is another fragment.'),
('div','kfoundation.org/krishnamurti-why-is-there-division/','The Flight of the Eagle','Ideas and formulas do not change how anyone lives. Only seeing what is actually so, with intensity, does.'),
('div','kfoundation.org/15-quotes-on-nationalism-by-krishnamurti','Meeting Life','Self-interest lies at the root of nationalism and of the division between peoples, and it narrows the mind.'),
('path','www.jkrishnamurti.org/about-dissolution-speech','speech dissolving the Order of the Star, 1929','No religion, sect or organisation can lead a person to truth. Each has to find it alone.'),
('path','www.jkrishnamurti.org/about-dissolution-speech','speech dissolving the Order of the Star, 1929','He wanted no followers, because following another person means giving up the search for truth.'),
('path','www.jkrishnamurti.org/about-dissolution-speech','speech dissolving the Order of the Star, 1929','A typewriter is useful, but nobody should worship it. Organisations deserve the same attitude.'),
('core','www.jkrishnamurti.org/about-core-teachings','Core of the Teachings, 1980','People protect themselves with religious, political and personal images, and those images divide one person from another.'),
('core','www.jkrishnamurti.org/about-core-teachings','Core of the Teachings, 1980','Having choices is not the same as being free. Freedom begins in watching ourselves without a motive, without fear of punishment or hope of reward.'),
('core','www.jkrishnamurti.org/about-core-teachings','Core of the Teachings, 1980','Thought comes from memory and knowledge, so it is always limited, and living by it alone keeps us in conflict.'),
('core','www.jkrishnamurti.org/about-core-teachings','Core of the Teachings, 1980','The uniqueness we are proud of is mostly name, form and borrowed culture. What fills one mind is largely common to all minds.'),
('core','www.jkrishnamurti.org/about-core-teachings','Core of the Teachings, 1980','We understand ourselves in the mirror of relationship, by observing, not by analysing ourselves in private.')]
for k,u,c,t in K: P.append(dict(w='kri',t=t,c='Krishnamurti, '+c,u='https://'+u,s=1))
cnt={}
for p in P:
    cnt[p['w']]=cnt.get(p['w'],0)+1; p['id']=f"{p['w']}{cnt[p['w']]}"; p.pop('k0',None)
print(cnt); json.dump(P,open('lib/corpus.json','w'),ensure_ascii=False,separators=(',',':')); print(os.path.getsize('lib/corpus.json'))

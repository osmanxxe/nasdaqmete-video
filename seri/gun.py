#!/usr/bin/env python3
"""Mehmet serisi. Komutlar: veri | video | kaydet  (bkz. RUN.md)"""
import json,sys,os,re,subprocess,shutil,datetime as dt,wave,urllib.parse
from zoneinfo import ZoneInfo
H=os.path.dirname(os.path.abspath(__file__));W=f'{H}/work';os.makedirs(W,exist_ok=True)
TR=ZoneInfo('Europe/Istanbul');NY=ZoneInfo('America/New_York')
DEBT=500000;CASH=25000;DAYS=30
GUN=['Pazartesi','Salı','Çarşamba','Perşembe','Cuma','Cumartesi','Pazar']
def jload(p):return json.load(open(p,encoding='utf-8'))
def jsave(p,d):json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def stop(msg):print(msg);sys.exit(3)
def get(url):
    r=subprocess.run(['curl','-s','-f','-m','30','-A','Mozilla/5.0',url],capture_output=True,text=True,check=True);return json.loads(r.stdout)
B=['','bir','iki','üç','dört','beş','altı','yedi','sekiz','dokuz'];O=['','on','yirmi','otuz','kırk','elli','altmış','yetmiş','seksen','doksan']
def oku(n):
    n=int(n)
    if n==0:return 'sıfır'
    out=[]
    for d,a in ((10**6,'milyon'),(1000,'bin')):
        q,n=divmod(n,d)
        if q:out+=([] if (q==1 and d==1000) else [oku(q)])+[a]
    q,n=divmod(n,100)
    if q:out+=([B[q]] if q>1 else [])+['yüz']
    if n//10:out.append(O[n//10])
    if n%10:out.append(B[n%10])
    return ' '.join(out)
def tl(x):return f'{int(round(x)):,}'.replace(',','.')
def usd(x):return f'{x:.2f}'.replace('.',',')
def pct(x):return f'{abs(x):.1f}'.replace('.',',')
def sira(n):
    w=oku(n).split();son={'bir':'birinci','iki':'ikinci','üç':'üçüncü','dört':'dördüncü','beş':'beşinci','altı':'altıncı','yedi':'yedinci','sekiz':'sekizinci','dokuz':'dokuzuncu','on':'onuncu','yirmi':'yirminci','otuz':'otuzuncu'}
    w[-1]=son[w[-1]];return ' '.join(w)

def kapanis(sym,day):
    d=get(f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?range=1mo&interval=1d')['chart']['result'][0]
    if any('splits' in k for k in d.get('events',{})):stop('HATA: bölünme var, elle kontrol')
    for t,c in zip(d['timestamp'],d['indicators']['quote'][0]['close']):
        if str(dt.datetime.fromtimestamp(t,NY).date())==day and c:return float(c)
    stop(f'HATA: {sym} {day} kapanışı bulunamadı')

def veri():
    st=jload(f'{H}/state.json');now=dt.datetime.now(TR);nyd=dt.datetime.now(NY)
    if st.get('bitti'):stop('ATLA: seri bitti')
    if str(nyd.date())<'2026-12-15':stop('ATLA: seri 15 Aralık 2026 Salı başlıyor (14 Aralık tanıtım videosu)')
    today=str(nyd.date())
    if st['history'] and st['history'][-1]['date']==today:stop('ATLA: bugün zaten paylaşıldı')
    if not (dt.time(9,40)<=nyd.time()<dt.time(15,30)) or nyd.weekday()>4:stop('ATLA: ABD seansı açık değil')
    q=get('https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?scrIds=day_gainers&count=100')['finance']['result'][0]['quotes']
    q=[x for x in q if str(dt.datetime.fromtimestamp(x.get('regularMarketTime',0),NY).date())==today]
    if not q:stop('ATLA: bugün işlem verisi yok (tatil)')
    start=st.get('start') or today
    n=(nyd.date()-dt.date.fromisoformat(start)).days+1
    bal=st['balance'];prev=None
    if st.get('position'):
        p=st['position'];cl=kapanis(p['ticker'],p['date']);ch=(cl/p['entry']-1)*100;bal=bal*cl/p['entry']
        ago=(nyd.date()-dt.date.fromisoformat(p['date'])).days
        prev=dict(p,close=cl,pct=ch,balance=bal,when='Dün' if ago==1 else GUN[dt.date.fromisoformat(p['date']).weekday()]+' günü')
    final=n>=DAYS or bal>=DEBT
    pick=None
    if not final:
        used=[h['ticker'] for h in st['history'][-5:]]
        ok=[x for x in q if x.get('symbol') not in used and x.get('regularMarketPrice',0)>=3 and x.get('marketCap',0)>=3e8 and x.get('regularMarketVolume',0)>=5e5 and x.get('regularMarketChangePercent',0)>=3]
        if not ok:stop('ATLA: filtreye uyan yükselen hisse yok')
        x=max(ok,key=lambda x:x['regularMarketChangePercent'])
        pick=dict(ticker=x['symbol'],entry=float(x['regularMarketPrice']),gain=x['regularMarketChangePercent'],time=now.strftime('%H:%M'),date=today,name=x.get('shortName',x['symbol']))
    # metin: (ekranda, okunan, işaret)
    T=[]
    def add(tag,ekran,okunan=None):T.append([ekran,okunan or ekran,tag])
    def say(tag,s):
        for i,w in enumerate(s.split()):add(tag if i==0 else None,w)
    def num(tag,disp,spoken):add(tag,disp,spoken)
    emo={}
    def mark(e):emo[len(T)]=e
    mark('[excited]' if not prev or prev['pct']>=0 else '[sad]')
    num('a1',f'{n}. gün.',sira(n)+' gün.')
    if prev:
        won=prev['pct']>=0
        say(None,prev['when']+' Mehmet');num(None,prev['ticker'],prev['ticker']);say(None,'aldı.');say(None,'Kapanışta')
        num(None,'%'+pct(prev['pct']),'yüzde '+oku(int(abs(prev['pct'])))+((' virgül '+oku(int(round(abs(prev['pct'])*10))%10)) if int(round(abs(prev['pct'])*10))%10 else ''))
        say(None,'kazandı!' if won else 'kaybetti.')
        say('kasa','Kasa şimdi');num(None,tl(bal),oku(round(bal)));say(None,'lira.')
    else:
        say(None,"Mehmet'in borcu");num(None,'500.000','beş yüz bin');say(None,'lira.');say('kasa','Kasasında ise');num(None,'25.000','yirmi beş bin');say(None,'lira var.')
    if pick:
        mark('[serious]')
        say('pick','Bugünün hamlesi:');num(None,pick['ticker']+'.',pick['ticker']+'.')
        a,b=f"{pick['entry']:.2f}".split('.')
        say('price','Alış fiyatı');num(None,usd(pick['entry']),oku(a));say(None,'dolar');
        if int(b):num(None,'',oku(b));say(None,'sent.')
        say(None,'Sonucu yarın göreceğiz.')
        mark('[excited]')
        say('ask','Sence tutar mı? Yorumlara yaz. Takip et, kanal linki biyoda.')
    else:
        done=bal>=DEBT
        mark('[excited]' if done else '[serious]')
        say('pick','Süre bitti.' if not done else 'Borç bitti!')
        say('price','Mehmet borcunu '+('kapattı!' if done else 'kapatamadı.'))
        say('ask','Sence ikinci sezon gelsin mi? Yorumlara yaz, takip et.')
    prompt=' '.join((emo[i]+' ' if i in emo else '')+t[1] for i,t in enumerate(T))
    day=dict(n=n,start=start,balance=bal,prev=prev,pick=pick,final=final,tokens=T,prompt=prompt,date=today)
    jsave(f'{W}/day.json',day)
    print('GUN',n,'| dün',prev and (prev['ticker'],round(prev['pct'],2)),'| kasa',tl(bal),'| hamle',pick and (pick['ticker'],pick['entry'],round(pick['gain'],1)))
    print('SES METNI:\n'+prompt)

def zamanla(T,words,dur):
    said=[w for t in T for w in t[1].split()]
    if words and len(words)==len(said):spans=[(w[1],w[2]) for w in words]
    else:
        tot=sum(len(w)+2 for w in said);c=.15;spans=[]
        for w in said:
            d=(dur-.3)*(len(w)+2)/tot;spans.append((c,c+d*.9));c+=d
    i=0;W_=[];K={}
    for disp,spk,tag in T:
        k=len(spk.split());a,b=spans[i][0],spans[i+k-1][1];i+=k
        if tag:K[tag]=round(a,2)
        if disp:W_.append([disp,round(a,2),round(b,2)])
        elif W_:W_[-1][2]=round(b,2)
    K['a1']=0
    return W_,K

def muzik(path,D,K):
    import numpy as np
    sr=44100;N=int(D*sr);out=np.zeros(N);rng=np.random.default_rng(3)
    def add(t,s,g):
        i=int(t*sr);j=min(N,i+len(s))
        if j>i:out[i:j]+=s[:j-i]*g
    nn=lambda d:np.arange(int(d*sr))/sr
    def drum(f):x=nn(.6);return np.sin(2*np.pi*(f+40*np.exp(-x*25))*x)*np.exp(-x*7)+rng.standard_normal(len(x))*np.exp(-x*55)*.25
    def boom():x=nn(2.2);return np.sin(2*np.pi*(34+22*np.exp(-x*8))*x)*np.exp(-x*2.2)
    t=0
    while t<D-.6:
        for o,g,f in ((0,1,62),(.375,.45,85),(.75,.8,62),(.9375,.4,85),(1.125,.55,70)):add(t+o,drum(f),.3*g)
        t+=1.5
    for k in ('a1','pick','ask'):add(K[k],boom(),.34)
    out=np.tanh(out);k=int(.6*sr);out[-k:]*=np.linspace(1,0,k)
    w=wave.open(path,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype(np.int16).tobytes());w.close()

def sayfa(d,W_,K):
    prev,pick,n=d['prev'],d['pick'],d['n']
    a=lambda i,top,body:f'<div class="a" id="{i}" style="top:{top}px">{body}</div>'
    o=lambda s,sz,c='':f'<div class="o {c}" style="font-size:{sz}px">{s}</div>'
    pill=lambda s,bg,sz=40:f'<div style="margin-top:26px"><span style="background:{bg};border:5px solid #fff;border-radius:40px;font-size:{sz}px;padding:10px 32px;white-space:nowrap">{s}</span></div>'
    h=''
    if prev:
        won=prev['pct']>=0
        h+=a('a1',90,o(f'GÜN {n} / {DAYS}',60)+pill(f"{prev['ticker']}  {'+' if won else '−'}%{pct(prev['pct'])}",'#14a54a' if won else '#d5202b',56))
        h+=a('a2',300,o('KASA',44)+o(tl(prev['balance'])+' TL',100,'y')+o(f"${usd(prev['entry'])} → ${usd(prev['close'])}",30))
    else:
        h+=a('a1',90,o(f'GÜN {n} / {DAYS}',60)+o('BORÇ 500.000 TL',68,'y'))+a('a2',300,o('KASA 25.000 TL',60))
    if pick:
        h+=a('p1',90,o('BUGÜNÜN HAMLESİ',48)+o(pick['ticker'],150,'y'))
        h+=a('p2',340,pill(f"{pick['time']} FİYATI: ${usd(pick['entry'])}",'#111',40)+pill(f"BUGÜN +%{pct(pick['gain'])}",'#14a54a',34))
        q='SENCE TUTAR MI?'
    else:
        h+=a('p1',110,o('BORÇ BİTTİ!' if d['balance']>=DEBT else 'SÜRE BİTTİ',80,'y'))+a('p2',260,o('KASA '+tl(d['balance'])+' TL',56))
        q='2. SEZON GELSİN Mİ?'
    h+=a('ask',130,o(q,54,'y')+'<div style="margin-top:28px"><span class="box" style="background:#14a54a">EVET</span> &nbsp; <span class="box" style="background:#d5202b">HAYIR</span></div>'+pill('TAKİP ET','#111',44)+pill('KANAL LİNKİ BİYODA','#111',30))
    css=open(f'{H}/stil.css',encoding='utf-8').read()
    html=f'''<!doctype html><meta charset="utf-8"><style>{css}</style><body><div id="gl"></div><div id="vig"></div>{h}<div class="a" id="cap"></div>
<div class="a" style="top:1194px;font-size:18px"><span style="display:inline-block;line-height:1.45;background:rgba(0,0,0,.72);border-radius:12px;padding:8px 16px">KURGU KARAKTER · SANAL PARA · KUR FARKI HARİÇ<br>YATIRIM TAVSİYESİ DEĞİLDİR</span></div>
<script type="importmap">{{"imports":{{"three":"../node_modules/three/build/three.module.js"}}}}</script>
<script>window.WORDS={json.dumps(W_,ensure_ascii=False)};window.K={json.dumps(K)};window.D={json.dumps({"has":bool(prev),"won":bool(prev and prev["pct"]>=0)})}</script>
<script type="module" src="../sahne.js"></script></body>'''
    open(f'{W}/index.html','w',encoding='utf-8').write(html)

def aciklama(d):
    prev,pick,n=d['prev'],d['pick'],d['n'];L=[f"{n}. GÜN | Mehmet'in Okan'a 500.000 TL borcu var 😬"]
    if prev:L.append(f"{prev['when']} {prev['ticker']}: {'+' if prev['pct']>=0 else '−'}%{pct(prev['pct'])} (${usd(prev['entry'])} → ${usd(prev['close'])} kapanış). Kasa: {tl(d['balance'])} TL")
    else:L.append('Kasa: 25.000 TL, süre 30 gün.')
    if pick:L.append(f"Bugünün hamlesi: {pick['ticker']} ({pick['name']}), saat {pick['time']} fiyatı ${usd(pick['entry'])}. Sonucu sıradaki bölümde.\nSence tutar mı? Yorumlara yaz 👇")
    L+=['Takip et, kanal linki biyoda 🔔','Kurgu karakter, sanal para; rakamlar yaklaşık, kur farkı ve komisyon hariç. Yatırım tavsiyesi değildir.','#borsa #nasdaq #amerikanborsası #'+(pick or prev)['ticker'] ]
    return '\n\n'.join(L)

def video():
    d=jload(f'{W}/day.json')
    if not os.path.isdir(f'{H}/node_modules/three'):subprocess.run(['npm','install','--no-save','--prefix',H,'three@0.170.0'],check=True,capture_output=True)
    vo=f'{W}/vo.mp3'
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vo]))
    words=jload(f'{W}/words.json') if os.path.exists(f'{W}/words.json') else None
    words=words and [w for w in words if w[0].strip() and not w[0].strip().startswith('[')]
    W_,K=zamanla(d['tokens'],words,dur);D=round(dur+1.4,2)
    if D>35:stop(f'HATA: video {D} sn > 35')
    sayfa(d,W_,K);muzik(f'{W}/music.wav',D,K)
    frames=int(D*30)
    subprocess.run(['node',f'{H}/render.js','video','0',str(frames),f'{W}/v.mp4'],check=True)
    out=f"{H}/videos/{d['date']}-gun{d['n']}.mp4"
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{W}/v.mp4','-i',vo,'-i',f'{W}/music.wav','-filter_complex',
      f'[1:a]aresample=44100,apad,atrim=0:{D},asplit=2[v1][v2];[2:a]volume=0.55[m];[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[md];[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]',
      '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',out],check=True)
    info=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type:format=duration','-of','json',out])
    i=json.loads(info);assert {s['codec_type'] for s in i['streams']}=={'video','audio'} and float(i['format']['duration'])<=35
    open(f'{W}/caption.txt','w',encoding='utf-8').write(aciklama(d))
    print('OK',os.path.relpath(out,os.path.dirname(H)),D,'sn')

def kaydet():
    d=jload(f'{W}/day.json');st=jload(f'{H}/state.json')
    st['start']=d['start'];st['balance']=d['balance'];st['position']=d['pick'];st['bitti']=d['final']
    st['history'].append(dict(date=d['date'],n=d['n'],ticker=(d['pick'] or {}).get('ticker'),entry=(d['pick'] or {}).get('entry'),balance=round(d['balance']),prev=d['prev'] and dict(ticker=d['prev']['ticker'],close=d['prev']['close'],pct=round(d['prev']['pct'],2))))
    jsave(f'{H}/state.json',st);print('kaydedildi')
{'veri':veri,'video':video,'kaydet':kaydet}[sys.argv[1]]()

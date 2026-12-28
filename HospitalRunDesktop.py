"""HospitalRun learning prototype. Run with Python 3.9+. Fictional data only."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sqlite3, json, secrets, threading, datetime, random

DB = Path(__file__).with_name('hospitalrun.sqlite3')
KEY = secrets.token_hex(20)

def initial():
    rng = random.Random(7)
    today = datetime.date.today()
    records = []
    def add(kind, *fields):
        records.append(dict(id=len(records)+1, kind=kind, v=list(map(str,fields))))
    doctors = ['Dr. Sana Malik','Dr. Omar Shah','Dr. Hina Ali','Dr. Zain Khan','Dr. Noor Asif']
    for i, dept in enumerate(['Cardiology','General Medicine','Orthopaedics','Neurology','Paediatrics']):
        add('Medical staff',doctors[i],dept,'On duty')
    for i in range(105):
        name=rng.choice('Amna Ali Sara Hassan Ayesha Raza Adeel Nadia Mariam Hamza Bilal Fatima Mahnoor'.split())+' '+rng.choice('Aziz Shah Ansari Amin Iqbal Khan Ahmed Qureshi Malik Akram Ali'.split())
        add('Patients',name,rng.randint(18,83),'0300-000%04d'%i)
    for day in range(30):
        d=today-datetime.timedelta(days=day)
        for kind,n in [('OPD',32),('Appointments',21),('Emergency',7)]:
            for j in range(rng.randint(n-5,n+5)):
                t='%02d:%02d'%((7 if kind=='OPD' else 17)+j//4,15*(j%4))
                p=50+j
                if kind=='Emergency':
                    add(kind,p,d,t,rng.choice(['Immediate','Urgent','Standard']),'Closed' if day else 'Active')
                else:
                    add(kind,p,d,t,((j if kind=='OPD' else j+1)%5)+1,('Completed' if day or j<6 else 'Waiting' if kind=='OPD' else 'Scheduled'))
    for i in range(44):
        add('Admissions',i+6,today-datetime.timedelta(days=rng.randint(0,10)),['General ward','ICU','HDU','Post-op','Paediatrics'][i%5],i//5+1,'Admitted')
    for i in range(15):
        add('Billing',6+i,today,'Consultation' if i%2 else 'Diagnostics',rng.randint(5,60)*500,'Pending' if i%3==0 else 'Paid')
        if i<6:
            add('Surgery',6+i,today,'%02d:05'%(9+i),i%5+1,['Arthroscopy','Appendectomy','Hernia repair'][i%3],['Completed','In progress','Scheduled'][min(i,2)])
            add('Laboratory',6+i,today,['Blood count','Lipid panel','Glucose'][i%3],'Pending')
            add('Radiology',6+i,today,'X-ray','Scheduled')
    for item,count in [('Gauze',72),('Gloves',150),('Masks',12)]:
        add('Inventory',item,count,20)
    for item,count in [('Saline',9),('Antiseptic',52),('Dressings',80)]:
        add('Pharmacy',item,count,10)
    return dict(rows=records,next=len(records)+1,hospital='HospitalRun')

def database():
    return sqlite3.connect(DB)

class App(BaseHTTPRequestHandler):
    def send(self,data,code=200):
        html=isinstance(data,str)
        buf=(data if html else json.dumps(data)).encode()
        self.send_response(code)
        self.send_header('Content-Type',('text/html' if html else 'application/json')+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(buf)))
        self.end_headers()
        self.wfile.write(buf)
    def do_GET(self):
        if self.headers.get('Host')!=HOST: return self.send_error(403)
        if self.path=='/': return self.send(PAGE.replace('__KEY__',KEY))
        if self.path!='/data': return self.send_error(404)
        with database() as db:
            rev,data=db.execute('select rev,data from state').fetchone()
        self.send(dict(rev=rev,data=json.loads(data)))
    def do_POST(self):
        if self.path!='/data' or self.headers.get('Host')!=HOST or self.headers.get('X-Key')!=KEY: return self.send_error(403)
        size=int(self.headers.get('Content-Length',0))
        if not 0<size<10000000: return self.send_error(400)
        obj=json.loads(self.rfile.read(size))
        with database() as db:
            ok=db.execute('update state set data=?,rev=rev+1 where rev=?',(json.dumps(obj['data']),obj['rev'])).rowcount
        self.send({'saved':bool(ok)},200 if ok else 409)

PAGE=r"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>HospitalRun | Command Center</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6fc;color:#172b4d;font:14px 'Segoe UI',Arial,sans-serif;--blue:#2459da;--line:#e2e9f3;--muted:#60718b}button,input,select{font:inherit;color:inherit;padding:9px 12px;border:1px solid var(--line);background:white;border-radius:8px;max-width:100%}button{cursor:pointer;font-weight:600;display:inline-flex;gap:7px;align-items:center;justify-content:center;font-size:13px}button:hover{filter:brightness(.95);box-shadow:0 2px 8px #18336d14}button:focus-visible{outline:3px solid #74adff}.primary,.active{background:var(--blue);color:white;border-color:transparent}aside{position:fixed;inset:0 auto 0 0;width:221px;overflow:auto;background:linear-gradient(155deg,#152b4d,#0b1931);padding:18px 13px;color:white;z-index:3;scrollbar-width:thin;scrollbar-color:#34507c transparent}aside button{width:100%;justify-content:flex-start;background:none;border:none;color:#d8e4fa;margin:1px 0;font-weight:500;gap:12px;padding:10px}aside button:hover{background:#203b65}aside small{display:block;color:#92aacb;margin:23px 10px 7px;font-size:10px;letter-spacing:1.5px;font-weight:bold}.brand,.row,header,.heading,.spread{display:flex;align-items:center;gap:10px}.brand{font-size:19px;font-weight:700;padding:4px 6px 19px;border-bottom:1px solid #ffffff21;overflow-wrap:anywhere}.logo,.avatar,.symbol{display:inline-grid;place-items:center;width:36px;height:36px;border-radius:10px;background:#2465ef;color:white;flex-shrink:0}.avatar{border-radius:50%;background:#dfebff;color:var(--blue);font-weight:bold}.brand span{display:block;font-size:11px;color:#b6c9e8;font-weight:400;margin-top:3px}main{margin-left:221px}header{background:white;padding:12px 2%;border-bottom:1px solid var(--line)}.grow{flex:1}.muted,small{color:var(--muted);font-size:12px}section{padding:20px 2%}.heading,.spread{justify-content:space-between;flex-wrap:wrap}.heading{margin-bottom:16px}h1,h2,p{margin:0}h1{font-size:23px;letter-spacing:-.6px}h2{font-size:15px}p{margin-top:5px;color:var(--muted);font-size:13px}.grid,.pair,.three{display:grid;gap:13px;margin-bottom:14px;grid-template-columns:repeat(4,minmax(0,1fr))}.pair{grid-template-columns:1.9fr 1fr}.three{grid-template-columns:repeat(3,minmax(0,1fr))}.card,article{background:white;border:1px solid var(--line);border-radius:13px;padding:16px;box-shadow:0 3px 9px #14325f05;min-width:0}.card{display:block;text-align:left;font-weight:500;position:relative;overflow:hidden;padding:14px 14px 32px}.card strong{display:block;font-size:25px;margin:8px 0 3px;color:#102342;letter-spacing:-.7px}.symbol{width:28px;height:28px;background:var(--bg);color:var(--c);border-radius:8px}.spark{position:absolute;bottom:0;left:0;width:100%;height:28px}.icon{width:17px;height:17px;flex-shrink:0}.tag{border-radius:6px;font-size:11px;padding:5px 8px;font-weight:600;background:#e9f1ff;color:#2454b4;display:inline-block;white-space:nowrap}.green{background:#def8ee;color:#06704d}.red{background:#ffeaef;color:#b32245}.amber{background:#fff2da;color:#965300}.strip{display:flex;gap:9px;margin-bottom:14px;flex-wrap:wrap}.strip button{border:0}.chart{width:100%;display:block;overflow:visible}.legend{justify-content:center;gap:16px;font-size:12px;flex-wrap:wrap;margin:12px 0}.bar{height:7px;background:#ecf1f8;border-radius:8px;overflow:hidden;flex:1}.bar div{height:100%;background:var(--blue);border-radius:9px}.ward{font-size:12px;margin:16px 0}.ward span{width:95px}.line{display:flex;align-items:center;justify-content:space-between;width:100%;background:none;border:0;border-bottom:1px solid var(--line);border-radius:0;padding:13px 0;text-align:left;font-weight:500;gap:6px}.line small{display:block;margin-top:4px}.link{color:var(--blue);border:0;background:none;padding:5px}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:13px;text-align:left}td,th{padding:11px;border-bottom:1px solid var(--line)}th{background:#f4f7fc;color:#516581;font-weight:600}tr:hover{background:#f8fbff}dialog{border:0;border-radius:16px;width:min(1050px,94vw);max-height:90vh;color:inherit;padding:24px}dialog::backdrop{background:#08183299;backdrop-filter:blur(3px)}dialog:has(form){width:495px}label{display:block;font-weight:600;margin:15px 0}label>*{width:100%;margin-top:6px;font-weight:400}.wrap{flex-wrap:wrap}.tiny{padding:5px 9px;font-size:12px}body.hide aside{display:none}body.hide main{margin:0}#ticket{display:none}.foot{font-size:12px;color:var(--muted);padding:13px 0}.pages{margin-top:15px}button:disabled{opacity:.45;cursor:default}
@media(max-width:1150px){.grid{grid-template-columns:repeat(2,1fr)}.pair,.three{grid-template-columns:1fr}.chart{max-height:250px}}
@media(max-width:850px){main{margin:0}aside{display:none}body.hide aside{display:block;box-shadow:0 0 0 100vw #13284566}body.hide header button:first-child{position:relative;left:220px;z-index:5}.profile,.clock{display:none}header input{width:135px}.heading{gap:12px}}
@media(max-width:510px){.grid{grid-template-columns:1fr 1fr;gap:6px}.card{padding:10px 7px 28px;font-size:12px}.card strong{font-size:20px}.symbol{display:none}.card small{font-size:10px}.row{gap:5px}.brand{font-size:17px}header b{display:none}}
@media print{aside,header,.actions,.pages,.strip,td:last-child,th:last-child,.link{display:none!important}main{margin:0}body{background:white}article{break-inside:avoid}body.printTicket main{display:none}body.printTicket #ticket{display:block;text-align:center;padding:30px;border:1px dashed #555}body.printTicket dialog{display:none}}
</style>
<aside id="nav"></aside><main><header><button onclick="document.body.classList.toggle('hide')" aria-label="Toggle navigation">☰</button><b id="crumb">Command Center</b><div class="grow"></div><input placeholder="Find a patient…" aria-label="Find a patient" onkeydown="if(event.key==='Enter'){go('Patients',this.value);this.value=''}"><span class="tag clock" id="clock"></span><button class="link" onclick="go('Settings')"><span class="avatar">ZF</span><span class="profile">Zara Faisal<br><small>Administrator</small></span></button></header><section id="view"></section></main><dialog id="modal"></dialog><div id="ticket"></div>
<script>
const $=id=>document.getElementById(id),view=$('view'),modal=$('modal'),esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
const schema={
Patients:['Full name','Age','Phone'],OPD:['Patient','Date','Time','Doctor','Waiting|In consultation|Completed|Cancelled'],Admissions:['Patient','Date','Ward','Bed','Admitted|Discharged'],Emergency:['Patient','Date','Time','Immediate|Urgent|Standard','Active|Closed'],Surgery:['Patient','Date','Time','Doctor','Procedure','Scheduled|In progress|Completed|Cancelled'],'Medical staff':['Name','Department','On duty|Off duty'],Appointments:['Patient','Date','Time','Doctor','Scheduled|Checked in|Completed|Cancelled'],Billing:['Patient','Date','Service','Amount','Pending|Paid'],Laboratory:['Patient','Date','Test','Pending|Processing|Completed'],Radiology:['Patient','Date','Scan','Scheduled|Completed'],Pharmacy:['Item','Quantity','Minimum'],Inventory:['Item','Quantity','Minimum']}
const wards={'General ward':20,ICU:10,HDU:10,'Post-op':12,Paediatrics:12}
const paths=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M3 3v18h18M6 15l5-6 4 3 6-8','M8 7a4 4 0 1 0 8 0 4 4 0 1 0-8 0M4 21v-2a8 6 0 0 1 16 0v2','M4 3v6a6 6 0 0 0 12 0V3M10 15v2a5 5 0 0 0 10 0v-4M18 11h4v3h-4z','M3 5v15m18 0v-8H3m0 5h18M6 8h4v4H6z','M2 12h5l3-8 4 16 3-8h5','M2 12h5l3-8 4 16 3-8h5','M4 4l16 16M20 4L4 20M3 18a3 3 0 1 0 6 0 3 3 0 1 0-6 0M15 18a3 3 0 1 0 6 0 3 3 0 1 0-6 0','M8 7a4 4 0 1 0 8 0 4 4 0 1 0-8 0M4 21v-2a8 6 0 0 1 16 0v2M12 15v6m-3-3h6','M3 5h18v16H3zM3 10h18M8 3v4m8-4v4','M3 5h18v14H3zM3 10h18M6 15h4','M8 3h8m-6 0v7L4 20h16l-6-10V3M8 14h8','M3 4h18v14H3zM8 21h8m-4-3v3M8 11h8m-4-4v8','M5 12l7-7a5 5 0 0 1 7 7l-7 7a5 5 0 0 1-7-7M8 9l7 7','M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10','M3 6h18M3 12h18M3 18h18M7 4v4m9 2v4m-9 2v4']
const keys=['Dashboard','Analytics','Patients','OPD','Admissions','ICU','Emergency','Surgery','Medical staff','Appointments','Billing','Laboratory','Radiology','Pharmacy','Inventory','Settings']
const names={OPD:'OPD Management',Admissions:'IPD Management',ICU:'ICU Management',Surgery:'Surgery / OT',Billing:'Billing & Revenue',Radiology:'Radiology / PACS'}
const icon=k=>'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[keys.indexOf(k)]+'"/></svg>'
let state,db,byId,page='Dashboard',period=7,listing,offset=0
const date=(i=0)=>{let d=new Date();d.setDate(d.getDate()-i);return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
const all=k=>db.rows.filter(r=>r.kind===k),last=r=>r.v[r.v.length-1],money=n=>'Rs '+n.toLocaleString('en-US'),sum=a=>a.reduce((s,r)=>s+Number(r.v[3]),0)
function index(){db=state.data;byId=new Map(db.rows.map(r=>[String(r.id),r]))}
async function load(){try{state=await(await fetch('/data')).json();index();go(page)}catch(e){view.textContent='Unable to load local data. Restart HospitalRun.';console.error(e)}}
async function save(){
try{let r=await fetch('/data',{method:'POST',headers:{'X-Key':'__KEY__','Content-Type':'application/json'},body:JSON.stringify(state)})
if(!r.ok)throw Error();state.rev++;index();go(page)}
catch(e){alert('Could not save. Check the Python window or reload to get the latest changes.');location.reload()}}
function go(k,q=''){
modal.close();page=k;if(innerWidth<=850)document.body.classList.remove('hide')
$('nav').innerHTML='<div class="brand"><div class="logo">✚</div><div>'+esc(db.hospital)+'<span>Hospital information system</span></div></div>'+keys.map((s,i)=>({0:'<small>OVERVIEW</small>',2:'<small>CLINICAL CARE</small>',10:'<small>OPERATIONS</small>',15:'<small>SYSTEM</small>'}[i]||'')+'<button class="'+(s===k?'active':'')+'" onclick="go(\''+s+'\')">'+icon(s)+(names[s]||s)+'</button>').join('')
$('crumb').textContent=k==='Dashboard'?'Command Center':names[k]||k
if(k==='Dashboard'||k==='Analytics')dashboard()
else if(k==='Settings')view.innerHTML='<article><h1>Settings</h1><p>Zara Faisal · Administrator</p><form onsubmit="event.preventDefault();db.hospital=this.elements.titleText.value.trim()||\'HospitalRun\';save()"><label>Hospital name<input name="titleText" maxlength="42" required value="'+esc(db.hospital)+'"></label><button class="primary">Save changes</button></form><p>Learning prototype · Fictional records only. Data is stored locally in hospitalrun.sqlite3 beside the Python file.</p></article>'
else list(k,null,q)
window.scrollTo(0,0)}
const colors=['#235ddf','#8051dc','#da3860','#1775c9','#d84969','#784bd6','#00876e','#bf710d']
let cards=[]
function plot(series,mini=false,c=0){
let w=mini?240:630,h=mini?28:193,n=series[0].length,top=Math.max(1,...series.flat())*1.12,low=mini?Math.min(...series.flat())*.85:0
let x=i=>mini?w*i/(n-1):28+(w-56)*i/(n-1),y=v=>h-(mini?3:22)-(v-low)/(top-low)*(h-(mini?6:32))
let s='<svg class="'+(mini?'spark':'chart')+'" viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="'+(mini?'none':'xMidYMid meet')+'">'
if(!mini){for(let a=0;a<=4;a++){let v=Math.round(top*a/4);s+='<path stroke="#e8edf5" d="M26 '+y(v)+'H608"/><text font-size="11" fill="#687c99" x="0" y="'+(y(v)+4)+'">'+v+'</text>'}
for(let i=0;i<n;i++)if(n===7||i%5===0||i===n-1)s+='<text x="'+x(i)+'" y="190" text-anchor="middle" font-size="11" fill="#687c99">'+date(n-1-i).slice(5)+'</text>'}
series.forEach((a,j)=>{let col=colors[c+j],points=a.map((v,i)=>x(i)+','+y(v)).join(' ')
if(!j)s+='<polygon points="'+x(0)+','+y(low)+' '+points+' '+x(n-1)+','+y(low)+'" fill="'+col+'12"/>'
s+='<polyline fill="none" stroke="'+col+'" stroke-width="2" points="'+points+'"/>'
if(!mini)a.forEach((v,i)=>s+='<circle cx="'+x(i)+'" cy="'+y(v)+'" r="3" fill="'+col+'"><title>'+date(n-1-i)+' · '+['OPD','Appointments','Emergency'][j]+': '+v+'</title></circle>')})
return s+'</svg>'}
function dashboard(){
let today=date(),op=all('OPD').filter(r=>r.v[1]===today),ip=all('Admissions').filter(r=>last(r)==='Admitted'),er=all('Emergency').filter(r=>last(r)==='Active'),icu=ip.filter(r=>r.v[2]==='ICU'),ot=all('Surgery').filter(r=>r.v[1]===today&&last(r)!=='Cancelled'),paid=all('Billing').filter(r=>last(r)==='Paid'&&r.v[1]===today),due=all('Billing').filter(r=>last(r)==='Pending'),wait=op.filter(r=>last(r)==='Waiting'),cap=Object.values(wards).reduce((a,b)=>a+b),pct=(a,b)=>+(100*a/b).toFixed(1)+'%'
let series=['OPD','Appointments','Emergency'].map(k=>{let a=all(k);return Array.from({length:period},(_,i)=>{let d=date(period-i-1);return a.filter(r=>r.v[1]===d).length})})
cards=[['OPD visits today','OPD',op,op.length,wait.length+' waiting',series[0]],['IPD patients','Admissions',ip,ip.length,'Currently admitted'],['Emergency now','Emergency',er,er.length,er.filter(r=>r.v[3]==='Immediate').length+' immediate',series[2]],['Bed occupancy','Admissions',ip,pct(ip.length,cap),cap-ip.length+' available'],['ICU occupancy','ICU',icu,pct(icu.length,wards.ICU),icu.length+' / '+wards.ICU+' beds'],['Surgery today','Surgery',ot,ot.length,ot.filter(r=>last(r)==='In progress').length+' in progress'],['Revenue today','Billing',paid,money(sum(paid)),paid.length+' paid invoices'],['Pending bills','Billing',due,money(sum(due)),due.length+' outstanding']]
let low=[...all('Inventory'),...all('Pharmacy')].filter(r=>+r.v[1]<=+r.v[2])
view.innerHTML='<div class="heading"><div><h1>'+(page==='Dashboard'?'Hospital Command Center':'Activity analytics')+'</h1><p>'+new Date().toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'})+' · Fictional data</p></div><div class="row actions wrap"><button onclick="load()">↻ Refresh</button><button onclick="print()">Print</button><button onclick="csv([[\'Metric\',\'Value\'],...cards.map(a=>[a[0],a[3]])])">↓ Export</button><button class="primary" onclick="edit(\'Patients\')">＋ Add patient</button></div></div><div class="strip"><button class="tag red" onclick="show(2)">Emergency · '+er.length+' active</button><button class="tag amber" onclick="show(4)">ICU · '+(wards.ICU-icu.length)+' beds free</button>'+low.map(r=>'<button class="tag amber" onclick="edit(null,'+r.id+')">'+esc(r.v[0])+' · '+r.v[1]+' left</button>').join('')+'</div><div class="grid">'+cards.map(([label,k,a,num,hint,trend],i)=>'<button onclick="show('+i+')" class="card" style="--c:'+colors[i]+';--bg:'+colors[i]+'12"><div class="row"><span class="symbol">'+icon(k)+'</span>'+label+'</div><strong>'+num+'</strong><small>'+hint+'</small>'+(trend?plot([trend],true,i):'<div style="position:absolute;bottom:12px;left:14px;right:14px" class="bar"><div style="background:'+colors[i]+';width:'+(i===4?pct(icu.length,10):i===5?pct(ot.filter(r=>last(r)==='Completed').length,ot.length||1):i>=6?pct(i===6?sum(paid):sum(due),sum(paid)+sum(due)||1):pct(ip.length,cap))+'"></div></div>')+'</button>').join('')+'</div><div class="pair"><article><div class="spread"><h2>Patient trend</h2><div class="row">'+[7,30].map(n=>'<button class="tiny '+(period===n?'active':'')+'" onclick="period='+n+';dashboard()">'+n+'D</button>').join('')+'</div></div><div class="row legend">'+['OPD','Appointments','Emergency'].map((s,i)=>'<span style="color:'+colors[i]+'">● '+s+'</span>').join('')+'</div>'+plot(series)+'</article><article><div class="spread"><h2>Bed occupancy</h2><button class="link" onclick="show(3)">'+ip.length+' / '+cap+' ↗</button></div><p>'+pct(ip.length,cap)+' occupied · '+(cap-ip.length)+' free</p>'+Object.entries(wards).map(([w,n])=>{let a=ip.filter(r=>r.v[2]===w).length;return '<div class="row ward"><span>'+w+'</span><div class="bar"><div style="width:'+pct(a,n)+';background:'+(a/n>=.85?'#df8721':'#2762df')+'"></div></div><b>'+a+'/'+n+'</b></div>'}).join('')+'</article></div><div class="three">'+panel('Live OPD queue',wait,'OPD')+panel('Emergency triage',er.sort((a,b)=>['Immediate','Urgent','Standard'].indexOf(a.v[3])-['Immediate','Urgent','Standard'].indexOf(b.v[3])),'Emergency')+panel('OT schedule',ot,'Surgery')+'</div><div class="foot">HospitalRun · Local learning prototype · Use fictional data only</div>'}
function panel(title,rows,k){return '<article><div class="spread"><h2>'+title+'</h2><button class="link" onclick="go(\''+k+'\')">View all ↗</button></div>'+rows.slice(0,5).map(r=>'<button class="line" onclick="edit(null,'+r.id+')"><span>'+esc(label(r,0))+'<small>'+esc(k==='OPD'?label(r,3):k==='Surgery'?r.v[4]:r.v[2])+'</small></span>'+badge(k==='Emergency'?r.v[3]:k==='OPD'?'T'+r.id:last(r))+'</button>').join('')+(rows.length?'':'<p>No entries</p>')+'</article>'}
function badge(s){return '<span class="tag '+(['Immediate','Active'].includes(s)?'red':['Pending','Urgent','Waiting'].includes(s)?'amber':['Paid','Completed','On duty','Checked in'].includes(s)?'green':'')+'">'+esc(s)+'</span>'}
function show(i){let [title,k,a]=cards[i];list(k,a,'',title);modal.showModal()}
function label(r,i){let f=schema[r.kind][i],v=r.v[i];return ['Patient','Doctor'].includes(f)?byId.get(v)?.v[0]+(f==='Patient'?' · MR'+v:''):v}
function list(k,subset,q='',title=''){
let kind=k==='ICU'?'Admissions':k,fields=schema[kind],rows=subset||all(kind).filter(r=>k!=='ICU'||r.v[2]==='ICU')
if(fields.includes('Time'))rows.sort((a,b)=>b.v[1].localeCompare(a.v[1])||a.v[2].localeCompare(b.v[2]))
else if(!subset)rows.reverse()
let headers=['ID',...fields.map(f=>f.includes('|')?f.startsWith('Immediate')?'Priority':'Status':f)]
listing={rows,headers,kind};offset=0
let target=subset?modal:view
target.innerHTML='<div class="heading"><div><h1>'+esc(title||names[k]||k)+'</h1><p>'+rows.length+' records · '+esc(db.hospital)+'</p></div>'+(subset?'<button aria-label="Close" onclick="modal.close()">✕</button>':'<button class="primary" onclick="edit(\''+kind+'\')">＋ '+({Patients:'Register patient',OPD:'New visit',Appointments:'Book appointment',Admissions:'Admit patient',ICU:'Admit to ICU',Billing:'Create invoice'}[k]||'Add record')+'</button>')+'</div><article><div class="row wrap actions" style="margin-bottom:15px"><input id="query" class="grow" aria-label="Search records" placeholder="Search records…" oninput="offset=0;draw()" value="'+esc(q)+'"><select id="filter" aria-label="Filter" onchange="offset=0;draw()"><option value="">All '+(lastField(fields).includes('|')?'statuses':'records')+'</option>'+(lastField(fields).includes('|')?lastField(fields).split('|').map(v=>'<option>'+v+'</option>').join(''):'')+'</select><button onclick="exportRows()">↓ Download CSV</button>'+(subset?'<button class="primary" onclick="go(\''+k+'\')">Open page ↗</button>':'<button onclick="print()">Print page</button>')+'</div><div class="scroll" id="results"></div><div id="pages" class="spread pages"></div></article>'
if(!subset)modal.innerHTML=''
draw()}
function lastField(a){return a[a.length-1]}
function values(r){return [(r.kind==='Patients'?'MR':r.kind==='OPD'?'T':'#')+r.id,...r.v.map((v,i)=>label(r,i))]}
function filtered(){return listing.rows.filter(r=>(!$('filter').value||last(r)===$('filter').value)&&values(r).join(' ').toLowerCase().includes($('query').value.trim().toLowerCase()))}
function draw(){let a=filtered();$('results').innerHTML='<table><thead><tr>'+[...listing.headers,'Actions'].map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+a.slice(offset,offset+10).map(r=>'<tr>'+values(r).map((v,i)=>'<td>'+(schema[r.kind][i-1]?.includes('|')?badge(v):esc(v))+'</td>').join('')+'<td><button class="link" onclick="edit(null,'+r.id+')">Edit</button>'+(r.kind==='OPD'?'<button class="link" onclick="token('+r.id+')">Token</button>':'')+'</td></tr>').join('')+'</tbody></table>'+(a.length?'':'<p>No matching records.</p>')
$('pages').innerHTML='<small>'+a.length+' matches · Page '+(offset/10+1)+' of '+Math.max(1,Math.ceil(a.length/10))+'</small><div class="row"><button '+(!offset?'disabled':'')+' onclick="offset-=10;draw()">Previous</button><button '+(offset+10>=a.length?'disabled':'')+' onclick="offset+=10;draw()">Next</button></div>'}
function csv(rows){let blob=new Blob(['\ufeff'+rows.map(a=>a.map(v=>'"'+String(v).replace(/^([\s]*[=+@-])/,"'$1").replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='HospitalRun-'+page+'-'+date()+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}
function exportRows(){csv([listing.headers,...filtered().map(values)])}
function token(id){let r=byId.get(String(id));modal.close();$('ticket').innerHTML='<h2>'+esc(db.hospital)+' · OPD</h2><h1 style="font-size:52px">T'+id+'</h1>'+[0,1,2,3].map(i=>'<p>'+esc(label(r,i))+'</p>').join('');document.body.classList.add('printTicket');print();document.body.classList.remove('printTicket')}
function edit(k,id){
let r=byId.get(String(id));if(r)k=r.kind
modal.innerHTML='<div class="spread"><h2>'+(id?'Edit #'+id:'New record')+' · '+k+'</h2><button aria-label="Close" onclick="modal.close()">✕</button></div><form>'+schema[k].map((f,i)=>{
let opts=f.includes('|')?f.split('|'):f==='Ward'?Object.keys(wards):null
let val=r?r.v[i]:f==='Date'?date():f==='Ward'&&page==='ICU'?'ICU':''
let title=f.includes('|')?f.startsWith('Immediate')?'Priority':'Status':f
let choices=opts?.map(v=>[v,v])
if(f==='Patient'||f==='Doctor')choices=all(f==='Patient'?'Patients':'Medical staff').map(a=>[String(a.id),a.v[0]+(f==='Patient'?' · MR'+a.id:' · '+a.v[1])]).sort((a,b)=>a[1].localeCompare(b[1]))
let type=['Age','Amount','Quantity','Minimum','Bed'].includes(f)?'number':f==='Date'?'date':f==='Time'?'time':'text'
return '<label>'+title+(choices?'<select required name="f'+i+'">'+(!opts?'<option value="">Select '+f+'</option>':'')+choices.map(([v,t])=>'<option value="'+esc(v)+'" '+(v===val?'selected':'')+'>'+esc(t)+'</option>').join('')+'</select>':'<input name="f'+i+'" required maxlength="90" type="'+type+'" value="'+esc(val)+'" min="'+(f==='Bed'?1:0)+'" '+(f==='Age'?'max="125"':'')+'>')+'</label>'}).join('')+'<p id="error" role="alert" style="color:#b32245"></p><div class="spread">'+(id?'<button type="button" class="red" id="remove">Delete</button>':'<span></span>')+'<button class="primary">Save record</button></div></form>'
let error=s=>$('error').textContent=s
if(id)$('remove').onclick=()=>{if(db.rows.some(a=>a.v.some((v,i)=>v===String(id)&&['Patient','Doctor'].includes(schema[a.kind][i]))))return error('This record is linked to other entries and cannot be deleted.')
if(confirm('Delete this record permanently?')){db.rows=db.rows.filter(a=>a.id!==id);save()}}
modal.querySelector('form').onsubmit=e=>{
e.preventDefault();let v=[...new FormData(e.target).values()].map(x=>x.trim()),others=all(k).filter(a=>a.id!==id)
if(v.includes(''))return error('Fill in every field.')
if(k==='Admissions'){
v[3]=String(Number(v[3]))
if(+v[3]>wards[v[2]])return error('Choose bed 1–'+wards[v[2]]+'.')
if(v[4]==='Admitted'&&others.some(a=>last(a)==='Admitted'&&(a.v[0]===v[0]||a.v[2]===v[2]&&a.v[3]===v[3])))return error('Patient already admitted or bed occupied.')}
if(['Appointments','Surgery','OPD'].includes(k)&&lastField(v)!=='Cancelled'&&db.rows.some(a=>a.id!==id&&['Appointments','Surgery','OPD'].includes(a.kind)&&last(a)!=='Cancelled'&&a.v[1]===v[1]&&a.v[2]===v[2]&&(a.v[3]===v[3]||a.v[0]===v[0])&&(!r||r.v.slice(0,4).join()!==v.slice(0,4).join()||last(r)==='Cancelled')))return error('Doctor or patient already booked at that time.')
if(r)r.v=v;else db.rows.push({id:db.next++,kind:k,v})
if(!id&&k==='Patients')page='Patients'
e.submitter.disabled=true;save()}
if(!modal.open)modal.showModal()}
function clock(){$('clock').textContent=new Date().toLocaleTimeString('en-US')}
clock();setInterval(clock,1000);load()
</script></html>"""
if __name__=='__main__':
    import sys
    try:
        import webview
    except ModuleNotFoundError:
        sys.exit('Install the desktop window package in your VS Code terminal first:\npython -m pip install pywebview')
    with database() as db:
        db.execute('create table if not exists state(rev integer,data text)')
        if not db.execute('select 1 from state').fetchone():
            db.execute('insert into state values(0,?)',(json.dumps(initial()),))
    with ThreadingHTTPServer(('127.0.0.1',0),App) as server:
        HOST='127.0.0.1:'+str(server.server_port)
        worker=threading.Thread(target=server.serve_forever,daemon=True)
        worker.start()
        try:
            webview.settings['ALLOW_DOWNLOADS']=True
            webview.create_window('HospitalRun', 'http://'+HOST+'/', width=1280, height=800,
                                  min_size=(820,560), maximized=True, background_color='#F2F6FC')
            webview.start(gui='edgechromium' if sys.platform=='win32' else None)
        finally:
            server.shutdown()
            worker.join()

"""Phase 3 vendor regression tests: isolated database and controlled pricing timestamps."""
import json, sqlite3, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import httpx
import os, socket, subprocess, tempfile, time

def launch():
    temp=tempfile.TemporaryDirectory(prefix='ee-vendor-')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    env={**os.environ,'ECHOEATS_DB_PATH':str(Path(temp.name)/'test.sqlite3')}
    server=subprocess.Popen([sys.executable,'-m','uvicorn','backend.main:app','--host','127.0.0.1','--port',str(port)],cwd=Path(__file__).resolve().parent.parent,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    base=f'http://127.0.0.1:{port}'
    for _ in range(100):
        try:
            if httpx.get(base+'/api/health',timeout=.2,trust_env=False).is_success:return temp,server,base
        except httpx.HTTPError:pass
        time.sleep(.1)
    server.terminate();temp.cleanup();raise RuntimeError('Server did not start')

def run():
    temp, server, base = launch()
    dbfile=Path(temp.name)/'test.sqlite3'
    results=[]
    v,c=httpx.Client(trust_env=False),httpx.Client(trust_env=False)
    def record(id,feature,steps,expected,actual,ok):
        results.append([id,feature,steps,expected,str(actual),'Pass' if ok else 'Fail'])
        print(id, results[-1][-1],actual,flush=True)
    def req(s,method,url,body=None):
        return s.request(method,base+url,json=body,timeout=8)
    def iso(dt):return dt.isoformat(timespec='milliseconds')
    def now():return datetime.now(timezone.utc)
    def food(id):return next(x for x in req(v,'GET','/api/snapshot').json()['listings'] if x['id']==id)
    def create(**changes):
        p={**good,**changes};r=req(v,'POST','/api/listings',p);return r,p
    def reserve(id,q):return req(c,'POST','/api/reservations',{'listing_id':id,'quantity':q})
    def sql(query,args):
        with sqlite3.connect(dbfile) as db:db.execute(query,args)
    def invalid(id,feature,key,value,expected,edit=None):
        p={**good,key:value};r=req(v,'PUT' if edit else 'POST','/api/listings'+('/'+edit if edit else ''),p)
        record(id,feature,f'Submit {key} = {value!r}',expected,f'HTTP {r.status_code}: {r.json().get("detail")}',r.status_code==400)
    try:
        for s,role in [(v,'vendor'),(c,'consumer')]:
            assert req(s,'POST','/api/auth/login',{'email':f'{role}@echoeats.test','password':'Demo12345!'}).is_success
        good=dict(name='Phase 3 Lunch Box',description='Fresh surplus lunch',category='Meals',quantity=10,original_price=6,initial_price=4,min_price=1,pickup_deadline=iso(now()+timedelta(hours=2)),expires_at=iso(now()+timedelta(hours=3)),pricing_curve='linear')
        r,p=create();id=r.json()['id'];f=food(id)
        record('V01','Create listing','Log in as vendor; POST valid lunch box, 10 portions','Created; 10 portions, BD 4.000',f'{r.status_code}; {f["name"]}; {f["quantity"]} portions; BD {f["current_price"]:.3f}',r.is_success and f['quantity']==10 and f['current_price']==4)
        p.update(name='Edited Lunch Box',description='Updated description',quantity=7)
        r=req(v,'PUT','/api/listings/'+id,p);f=food(id)
        record('V02','Edit listing','Rename and change description, set portions to 7','Updated name/description; 7 portions',f'{f["name"]}; {f["description"]}; {f["quantity"]}',r.is_success and f['name']==p['name'] and f['description']==p['description'] and f['quantity']==7)
        invalid('V03','Missing name','name','','Reject blank name')
        invalid('V04','Invalid category','category','Other','Reject invalid category')
        invalid('V05','Negative quantity','quantity',-1,'Reject negative stock',id)
        invalid('V06','Fractional quantity','quantity',2.5,'Reject fractional stock')
        invalid('V07','Non-numeric quantity','quantity','abc','Reject non-numeric stock')
        invalid('V08','Missing quantity','quantity','','Reject empty quantity')
        invalid('V20','Zero on creation','quantity',0,'Reject creation with zero portions')
        invalid('V09','Past pickup','pickup_deadline',iso(now()-timedelta(hours=1)),'Reject past deadline')
        invalid('V10','Pickup after expiry','expires_at',iso(now()+timedelta(minutes=30)),'Reject expiry before pickup')
        invalid('V11','Invalid dates','pickup_deadline','invalid','Reject invalid date')
        r=reserve(id,3);f=food(id)
        record('V12','Inventory deduction','Consumer reserves 3 of 7','4 portions remain',f'{r.status_code}; {f["quantity"]} remain',r.is_success and f['quantity']==4)
        r=reserve(id,5);f=food(id)
        record('V13','Overselling','Try reserve 5 when 4 remain','Reject; stock remains 4',f'{r.status_code}: {r.json().get("detail")}; stock {f["quantity"]}',r.status_code==409 and f['quantity']==4)
        r=reserve(id,1.5);f=food(id)
        record('V14','Fractional reservation','Reserve 1.5 portions','Reject; stock remains 4',f'{r.status_code}: {r.json().get("detail")}; stock {f["quantity"]}',r.status_code==400 and f['quantity']==4)
        p['quantity']=0;r=req(v,'PUT','/api/listings/'+id,p);f=food(id);rr=reserve(id,1)
        record('V15','Sold out','Set stock to 0; reserve 1','Store zero; reject reservation',f'Edit {r.status_code}; stock {f["quantity"]}; reserve {rr.status_code}: {rr.json().get("detail")}',r.is_success and f['quantity']==0 and rr.status_code==409)
        p['quantity']=5;r=req(v,'PUT','/api/listings/'+id,p);f=food(id)
        record('V16','Restock','Set zero stock to 5','5 portions available',f'{r.status_code}; {f["quantity"]} portions',r.is_success and f['quantity']==5)
        r,_=create(name='Expired test');eid=r.json()['id'];sql('UPDATE listings SET pickup_deadline=?,expires_at=? WHERE id=?',(iso(now()-timedelta(minutes=2)),iso(now()-timedelta(minutes=1)),eid));rr=reserve(eid,1)
        record('V17','Expired listing','Move deadline and expiry into past (test fixture); reserve','Reject as unavailable',f'{rr.status_code}: {rr.json().get("detail")}',rr.status_code==409)
        r=req(v,'DELETE','/api/listings/'+id);rr=reserve(id,1);f=food(id)
        record('V18','Deactivate listing','Deactivate; then request reservation','Inactive; reservation rejected',f'Active={f["active"]}; HTTP {rr.status_code}: {rr.json().get("detail")}',r.is_success and not f['active'] and rr.status_code==409)
        r=req(v,'PUT','/api/listings/'+id,p)
        record('V19','Inactive edit','Try editing inactive listing','Reject editing',f'{r.status_code}: {r.json().get("detail")}',r.status_code==409)
        for i,curve,progress,demand,minimum,expected in [
            (1,'linear',.25,0,1,3.175),(2,'linear',.5,0,1,2.350),(3,'exponential',.5,0,1,3.282),(4,'stepped',.49,0,1,3.175),(5,'stepped',.50,0,1,2.350),(6,'linear',.75,5,1,2.538),(7,'linear',.50,2,1,2.650),(8,'linear',.90,0,2,2.000),(9,'exponential',.90,0,2,2.000)]:
            r,_=create(name=f'Pricing {i} {curve}',pricing_curve=curve,min_price=minimum);pid=r.json()['id']
            t=now();start=t-timedelta(hours=2*progress);deadline=start+timedelta(hours=2)
            sql('UPDATE listings SET created_at=?,pickup_deadline=?,expires_at=?,demand_count=?,last_price_update=? WHERE id=?',(iso(start),iso(deadline),iso(deadline+timedelta(hours=1)),demand,iso(t-timedelta(minutes=16)),pid))
            f=food(pid);actual=f['current_price']
            record(f'P{i:02}',curve.title()+' pricing',f'2h window, {round((1-progress)*120,1)} min left; demand {demand}/10; minimum BD {minimum:.3f}',f'BD {expected:.3f}',f'BD {actual:.3f}',abs(actual-expected)<=.001)
        invalid('P10','Minimum above starting','min_price',5,'Reject min > starting')
        invalid('P11','Starting above original','initial_price',7,'Reject starting > original')
        invalid('P12','Zero minimum','min_price',0,'Reject zero price')
        invalid('P13','Negative starting','initial_price',-2,'Reject negative price')
        invalid('P14','Sub-fils precision','min_price',.0001,'Reject more than 3 decimals')
        r,_=create(name='Interval test');pid=r.json()['id'];t=now()
        sql('UPDATE listings SET created_at=?,pickup_deadline=?,last_price_update=? WHERE id=?',(iso(t-timedelta(hours=1)),iso(t+timedelta(hours=1)),iso(t),pid))
        f=food(pid);record('P15','15-minute schedule','50% elapsed, last update just now','BD 4.000 unchanged',f'BD {f["current_price"]:.3f}',f['current_price']==4)
        sql('UPDATE listings SET last_price_update=? WHERE id=?',(iso(t-timedelta(minutes=16)),pid));f=food(pid)
        record('P16','Scheduled update','Set last update to 16 min ago','BD 2.350',f'BD {f["current_price"]:.3f}',abs(f['current_price']-2.35)<=.001)
        return results
    finally:
        server.terminate();server.wait(timeout=5);temp.cleanup()

if __name__=='__main__':
    results=run()
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(results,indent=2))
    print(f'{sum(r[-1]=="Pass" for r in results)}/{len(results)} passed')
    sys.exit(any(r[-1]=='Fail' for r in results))

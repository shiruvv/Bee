"""Additional local-only 3.1 checks (disposable local database)."""
import os,json,urllib.request,urllib.error,http.cookiejar,datetime
base=os.environ.get('BB_TEST_URL','http://127.0.0.1:8787')
assert base.startswith(('http://127.0.0.1:','http://localhost:'))
opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));csrf=''
def call(p,d=None,status=200):
 h={'Origin':base,'X-CSRF':csrf}
 if d is not None:h['Content-Type']='application/json'
 req=urllib.request.Request(base+p,data=None if d is None else json.dumps(d).encode(),headers=h)
 try:r=opener.open(req);code=r.status;body=r.read()
 except urllib.error.HTTPError as e:code=e.code;body=e.read()
 assert code==status,(p,code,body[:250])
 return json.loads(body)
x=call('/api/login',{'role':'owner','password':os.environ.get('BB_TEST_PASSWORD','Diversity@123')});csrf=x['csrf']
settings=call('/api/settings')
date=(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()+datetime.timedelta(days=12));day=date.isoformat();month=day[:7]
call('/api/calendar',{'date':day,'action':'reset'})
def availability():return next(x for x in call('/api/availability?month='+month)['dates'] if x['date']==day)
call('/api/settings',{'closed_days':[(date.weekday()+1)%7],'open':'10:00','close':'20:00'})
assert not availability()['open']
call('/api/calendar',{'date':day,'open':True})
assert availability()['times'][0]=='10:00' and availability()['times'][-1]=='19:45'
call('/api/calendar',{'action':'time','date':day,'time':'10:00','open':False})
assert '10:00' not in availability()['times']
call('/api/calendar',{'action':'time','date':day,'time':'10:00','open':True})
assert '10:00' in availability()['times']
call('/api/calendar',{'date':day,'action':'reset'});assert not availability()['open']
call('/api/settings',{'closed_days':settings['closed_days'],'open':settings['open'],'close':settings['close'],'theme_mode':'light','light_theme':{'background':'#FAF4E7'}})
assert call('/api/settings')['light_theme']['background']=='#FAF4E7'
call('/api/settings',{'theme_mode':settings['theme_mode'],'light_theme':settings['light_theme']})
assert call('/api/integrations')['instagram'][0]['configured']==False
call('/api/logout',{})
x=call('/api/login',{'role':'staff','password':os.environ.get('BB_STAFF_PASSWORD','BeeStaff@1234')});csrf=x['csrf']
assert x['role']=='staff';call('/api/settings',status=403);call('/api/logout',{})
print('PASS local owner/staff defaults, weekly holiday override/reset, business hours, block/reopen arrival times, light palette, integration status and staff permission')

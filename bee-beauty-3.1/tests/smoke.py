"""Run on disposable LOCAL Wrangler only. Creates synthetic records."""
import os,json,urllib.request,urllib.error,datetime,uuid,http.cookiejar,xml.etree.ElementTree as ET
base=os.environ.get('BB_TEST_URL','http://127.0.0.1:8787')
assert base.startswith(('http://127.0.0.1:','http://localhost:'))
jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));csrf=''
def request(path,method='GET',data=None,want=200,raw=False,origin=None):
 headers={'Origin':origin or base}
 if csrf:headers['X-CSRF']=csrf
 if data is not None:headers['Content-Type']='application/json'
 r=urllib.request.Request(base+path,method=method,data=json.dumps(data).encode() if data is not None else None,headers=headers)
 try:res=opener.open(r);code=res.status;body=res.read()
 except urllib.error.HTTPError as ex:code=ex.code;body=ex.read()
 assert code==want,(path,code,body[:500])
 return body if raw else json.loads(body)
for p in ['/','/services','/gallery','/bridal','/offers','/about','/contact','/book','/ta','/ta/services','/ta/book','/admin','/robots.txt','/manifest.webmanifest','/photos/favicon.ico','/photos/logo-web.webp']:
 b=request(p,raw=True);assert len(b)>15,p
xml=request('/sitemap.xml',raw=True);root=ET.fromstring(xml);assert len(root)>270 and b'/admin' not in xml and b'/blog' not in xml
svc=request('/api/public/services');assert len(svc)>=137 and all('price' not in r and 'duration' not in r for r in svc)
service=svc[0];assert b'canonical' in request('/services/'+service['slug'],raw=True)
assert b'priceCurrency' not in request('/services/'+service['slug'],raw=True)
request('/blog',want=404,raw=True);request('/ta/blog',want=404,raw=True);request('/missing',want=404,raw=True);request('/api/customers',want=401);request('/api/calendar',want=401)
auth=request('/api/login','POST',{'role':'owner','password':os.environ['BB_TEST_PASSWORD']});csrf=auth['csrf']
s=request('/api/settings');assert s['open']=='09:00' and s['close']=='22:00' and s['theme_mode']=='system';assert s['whatsapp']=='917397098474' and s['founder']=='PREMA'
original_title=s['copy']['home']['title'];original_theme=s['theme'];s=request('/api/settings','POST',{'theme':{'gold':'#D4AF37'},'copy':{'home':{'title':['Test editable headline','சோதனை']}}})
assert b'Test editable headline' in request('/',raw=True)
assert 'சோதனை'.encode() in request('/ta',raw=True)
request('/api/settings','POST',{'copy':{'home':{'title':original_title}},'theme':original_theme})
date=(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()+datetime.timedelta(days=5)).isoformat()
month=date[:7]
assert next(x for x in request('/api/availability?month='+month)['dates'] if x['date']==date)['times']==[f'{h:02d}:{m:02d}' for h in range(9,22) for m in range(0,60,15)];request('/api/calendar','POST',{'date':date,'open':False})
stamp=str(uuid.uuid4().int)[-8:];p='90'+stamp
a={'name':'Synthetic customer','phone':p,'service_ids':[svc[0]['id'],svc[1]['id']],'date':date,'time':'09:00','other':'','notes':'test','consent':True}
request('/api/book','POST',a,want=400);assert not next(x for x in request('/api/availability?month='+month)['dates'] if x['date']==date)['open']
request('/api/calendar','POST',{'date':date,'open':True})
assert next(x for x in request('/api/availability?month='+month)['dates'] if x['date']==date)['open']
request('/api/book','POST',{**a,'consent':False},want=400)
v=request('/api/book','POST',a,want=201);assert v['status']=='Confirmed' and len(v['services'])==2 and v['time']=='09:00' and 'staff_id' not in v
v2=request('/api/book','POST',{**a,'name':'Another customer','service_ids':[],'other':'Other treatment'},want=201);assert v2['status']=='Confirmed'
request('/api/calendar','POST',{'action':'time','date':date,'time':'09:00','open':False});assert '09:00' not in next(x for x in request('/api/availability?month='+month)['dates'] if x['date']==date)['times'];request('/api/book','POST',a,want=400)
request('/api/calendar','POST',{'date':date,'open':False});assert not next(x for x in request('/api/availability?month='+month)['dates'] if x['date']==date)['open']
assert request('/api/appointments/'+v['id'])['status']=='Confirmed'
request('/api/appointments/'+v['id'],'PUT',{**a,'status':'Cancelled'})
cust=request('/api/customers','POST',{'name':'Synthetic customer','phone':p,'consent':False})
request('/api/customers','POST',{'name':'Duplicate','phone':p},want=409)
i=request('/api/invoices','POST',{'customer_id':cust['id'],'items':[{'name':'Facial','qty':1,'price':500}],'tax':18,'paid':100,'method':'UPI'})
assert i['total']==59000 and request('/api/invoice/'+i['token'],raw=True).startswith(b'%PDF')
assert request('/api/invoices/'+i['id'],'PUT',{'amount':490,'method':'Cash'})['status']=='Paid'
request('/api/campaigns','POST',{'name':'Test','confirmed':True,'recipients':[cust['id']]},want=400)
boundary='bee-smoke-boundary';image=open('public/photos/hero.webp','rb').read()
data=('--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="hero.webp"\r\nContent-Type: image/webp\r\n\r\n').encode()+image+('\r\n--'+boundary+'--\r\n').encode()
res=opener.open(urllib.request.Request(base+'/api/upload',data=data,method='POST',headers={'Origin':base,'X-CSRF':csrf,'Content-Type':'multipart/form-data; boundary='+boundary}));url=json.loads(res.read())['url'];assert request(url,raw=True)==image
album=request('/api/albums','POST',{'name':'Synthetic test album','published':True,'images':[url]});assert b'Synthetic test album' in request('/gallery/'+album['id'],raw=True)
assert 'booking_dates' in request('/api/backup')
request('/api/logout','POST',{});request('/api/customers',want=401);staff=request('/api/login','POST',{'role':'staff','password':os.environ.get('BB_STAFF_PASSWORD','BeeStaff@1234')});csrf=staff['csrf'];assert staff['role']=='staff';request('/api/calendar',want=403);request('/api/logout','POST',{})
print('PASS public routes, XML sitemap, private prices, theme/copy editing EN+TA, calendar manual opening/closing, unlimited confirmed multi-service bookings, consent, Others, CRM, billing PDF, payment, gallery R2, backup, authentication')

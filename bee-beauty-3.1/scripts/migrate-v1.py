"""Read-only export of the v1 SQLite database to D1 SQL. Review report and upload media before applying."""
import argparse,sqlite3,json,re,pathlib
p=argparse.ArgumentParser();p.add_argument('database');p.add_argument('--output',default='v1-import.sql');p.add_argument('--uploads',default='');args=p.parse_args()
src=sqlite3.connect('file:'+pathlib.Path(args.database).resolve().as_posix()+'?mode=ro',uri=True)
out=pathlib.Path(args.output);lines=['-- Review before applying. Use a fresh D1 database and retain v1 backup.'];media={};warnings=[]
def quote(v):return "'"+str(v).replace("'","''")+"'"
def convert(x):
 if isinstance(x,str) and re.fullmatch(r'/uploads/[a-f0-9]{32}\.(jpg|png|webp)',x):
  name=x.split('/')[-1];media[name]=str(pathlib.Path(args.uploads)/name);return '/api/media/'+name
 if isinstance(x,list):return [convert(a) for a in x]
 if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
 return x
for k,i,raw,created in src.execute('SELECT kind,id,data,created FROM records'):
 d=convert(json.loads(raw))
 if k=='services':
  slug=re.sub('[^a-z0-9]+','-',d['name'].lower()).strip('-');d['slug']=slug
  try: duration=int(d.get('duration') or 30);assert duration%15==0 and 15<=duration<=480
  except (ValueError,AssertionError):duration=30;warnings.append('Review service duration: '+d['name'])
  d['duration']=duration
  lines.append("DELETE FROM records WHERE kind='services' AND json_extract(data,'$.slug')="+quote(slug)+" AND id="+quote(slug)+";")
 if k=='appointments':
  warnings.append('Appointment '+i+' requires staff/service mapping and manual confirmation in new system; original status preserved as legacy_status.')
  d['legacy_status']=d.get('status');d['status']='Requested';d['service_id']='';d['staff_id']=''
 if k=='invoices':
  # Old v1 tokens may use URL-safe base64; replace for v2.
  import secrets
  d['token']=secrets.token_hex(32)
 if k=='campaigns':warnings.append('Historical campaigns imported only; old messages never requeued.')
 lines.append("INSERT OR REPLACE INTO records(kind,id,data,created) VALUES("+','.join(map(quote,[k,i,json.dumps(d,ensure_ascii=False,separators=(',',':')),created]))+");")
row=src.execute("SELECT value FROM config WHERE key='business'").fetchone()
if row:lines.append("UPDATE config SET value="+quote(json.dumps(convert(json.loads(row[0])),ensure_ascii=False))+" WHERE key='business';")
for name in media:
 mime='image/'+('jpeg' if name.endswith('.jpg') else name.split('.')[-1]);lines.append("INSERT OR IGNORE INTO media VALUES("+','.join(map(quote,[name,mime,'migrated']))+");")
out.write_text('\n'.join(lines)+'\n',encoding='utf-8');out.with_suffix('.media.json').write_text(json.dumps(media,indent=2));out.with_suffix('.review.txt').write_text('\n'.join(warnings+['Do not migrate users/sessions. Set new owner/staff secrets. Old invoice links change; send replacements. Check customer duplicates, booking history and every imported photo.']))
print('Generated',out,'and media/review files. No original data modified.')

import sqlite3, pathlib, json
root=pathlib.Path(__file__).resolve().parents[1]
db=sqlite3.connect(':memory:')
for f in sorted((root/'migrations').glob('*.sql')): db.executescript(f.read_text())
records=[json.loads(r[0]) for r in db.execute("SELECT data FROM records WHERE kind='services'")]
published=[r for r in records if r['published']]
assert len(published)==137 and len({r['category'] for r in published})==20
assert all(r['price'] is None for r in published)
assert db.execute("SELECT count(*) FROM booking_dates").fetchone()[0]==0
condition=(root/'src/lib/schedule.mjs').read_text().split('availableSQL=`',1)[1].split('`',1)[0]
stmt="INSERT INTO records(kind,id,data,created) SELECT 'appointments',?3,?4,?5 WHERE "+condition
assert db.execute(stmt,('2027-01-01','09:00','a','{}','now')).rowcount==1
assert db.execute(stmt,('2027-01-01','09:00','b','{}','now')).rowcount==1
db.execute("INSERT INTO booking_time_blocks VALUES('2027-01-01','09:00')")
assert db.execute(stmt,('2027-01-01','09:00','c','{}','now')).rowcount==0
db.execute("INSERT INTO booking_dates VALUES('2027-01-01',0,'now')")
assert db.execute(stmt,('2027-01-01','09:15','d','{}','now')).rowcount==0
assert db.execute("SELECT count(*) FROM records WHERE kind='appointments'").fetchone()[0]==2
assert db.execute(stmt,('2027-01-02','22:00','e','{}','now')).rowcount==0
for ident in ['a','b']:
 try:
  db.execute("INSERT INTO records VALUES('customers',?,?,?)",(ident,json.dumps({'phone':'919999999999'}),'now'))
  assert ident=='a'
 except sqlite3.IntegrityError: assert ident=='b'
print('PASS 137 services, 20 categories, no prices, open by default, unlimited open dates, atomic date/time closure, customer uniqueness')

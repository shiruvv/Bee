import {siteMerge} from './site.mjs';
import {defaults,now,id} from './core.mjs';
export const runtime=c=>c.locals.runtime.env;
export async function settings(db){const r=await db.prepare("SELECT value FROM config WHERE key='business'").first();return siteMerge({...defaults,...JSON.parse(r?.value||'{}')})}
export async function list(db,k){const r=await db.prepare('SELECT data FROM records WHERE kind=? ORDER BY created DESC').bind(k).all();return r.results.map(x=>JSON.parse(x.data))}
export async function get(db,k,i){let x=await db.prepare('SELECT data FROM records WHERE kind=? AND id=?').bind(k,i).first();return x?JSON.parse(x.data):null}
export function statement(db,k,d){d={...d,id:d.id||id(),created:d.created||now(),updated:now()};return db.prepare('INSERT INTO records VALUES(?,?,?,?) ON CONFLICT(kind,id) DO UPDATE SET data=excluded.data').bind(k,d.id,JSON.stringify(d),d.created)}
export async function save(db,k,d){d={...d,id:d.id||id(),created:d.created||now()};await statement(db,k,d).run();return d}
export async function audit(db,role,action){await db.prepare('INSERT INTO audit(actor,action,created) VALUES(?,?,?)').bind(role,action,now()).run()}
export async function pub(db,k){let rows=(await list(db,k)).filter(x=>x.published===true);if(k==='offers')rows=rows.filter(x=>!x.until||x.until>=new Date(Date.now()+19800000).toISOString().slice(0,10));return k==='services'?rows.sort((a,b)=>(a.sort??9999)-(b.sort??9999)||a.name.localeCompare(b.name)):rows}

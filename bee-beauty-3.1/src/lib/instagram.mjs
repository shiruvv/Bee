// Official Instagram API with Instagram Login. Account IDs and account-specific
// access tokens are provisioned by the owner; no public-account scraping.
const accounts=e=>[1,2].map(n=>({key:String(n),id:e['IG_ACCOUNT_'+n],token:e['IG_TOKEN_'+n]}));
export const igReady=e=>accounts(e).map(a=>({account:a.key,configured:!!(/^\d+$/.test(a.id||'')&&a.token&&/^v\d+\.\d+$/.test(e.IG_API_VERSION||''))}));
function postURL(url){try{let u=new URL(url);return u.protocol==='https:'&&['instagram.com','www.instagram.com'].includes(u.hostname)&&/^\/(p|reel|tv)\/[A-Za-z0-9_-]+\/?$/.test(u.pathname)?'https://www.instagram.com'+u.pathname.replace(/\/$/,'')+'/':''}catch{return''}}
export function normalisePosts(rows){return(Array.isArray(rows)?rows:[]).slice(0,8).map(p=>({url:postURL(p.permalink),type:String(p.media_type||''),caption:String(p.caption||'').slice(0,140),timestamp:String(p.timestamp||'')})).filter(p=>p.url)}
export async function instagramFeed(db){let r=await db.prepare('SELECT account,data,fetched,status FROM instagram_cache ORDER BY account').all();return r.results.map(x=>({account:x.account,posts:x.fetched>Date.now()-7*86400000?JSON.parse(x.data):[],fetched:x.fetched,status:x.status}))}
export async function refreshInstagram(db,e,force=false,fetcher=fetch){
 for(let a of accounts(e)){
  if(!igReady(e).find(x=>x.account===a.key).configured)continue;
  let old=await db.prepare('SELECT * FROM instagram_cache WHERE account=?').bind(a.key).first();
  if(!force&&old&&Date.now()-old.fetched<30*60000)continue;
  let data,stamp=Date.now(),status='ok';
  try{let u=new URL('https://graph.instagram.com/'+e.IG_API_VERSION+'/'+a.id+'/media');u.searchParams.set('fields','id,caption,media_type,permalink,timestamp');u.searchParams.set('limit','8');let response=await fetcher(u,{headers:{Authorization:'Bearer '+a.token},signal:AbortSignal.timeout(10000)});if(!response.ok)throw Error('provider');let body=await response.json();if(!Array.isArray(body.data))throw Error('provider');data=JSON.stringify(normalisePosts(body.data))}
  catch{data=old?.data||'[]';status='error';stamp=old?.fetched||0;}
  // Error cache retains last successful timestamp; scheduled refresh retries.
  await db.prepare('INSERT INTO instagram_cache VALUES(?,?,?,?) ON CONFLICT(account) DO UPDATE SET data=excluded.data,fetched=excluded.fetched,status=excluded.status').bind(a.key,data,stamp,status).run();
 }
}

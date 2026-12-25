import astro from './dist/_worker.js/index.js';
import {refreshInstagram} from './src/lib/instagram.mjs';
import {sendBatch} from './src/lib/api.mjs';
export default {
 fetch(request,env,ctx){return astro.fetch(request,env,ctx)},
 async scheduled(event,env,ctx){
   ctx.waitUntil(refreshInstagram(env.DB,env).catch(()=>console.error('Instagram refresh failed')));
   if(env.WA_TOKEN&&env.WA_PHONE_ID&&env.WA_TEMPLATE)ctx.waitUntil(sendBatch(env.DB,env).catch(e=>console.error('Campaign processor:',e.message)));
   ctx.waitUntil(env.DB.batch([env.DB.prepare('DELETE FROM sessions WHERE expires<?').bind(Date.now()),env.DB.prepare('DELETE FROM limits WHERE expires<?').bind(Date.now())]));
 }
};

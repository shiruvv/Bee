import test from 'node:test';import assert from 'node:assert/strict';import {invoice,slotKeys,availability,pdf,phone,dateOK,safeURL} from '../src/lib/core.mjs';
test('invoice uses integer paise, discount and GST',()=>{let i=invoice({items:[{name:'Haircut',qty:2,price:'250.25'}],discount_type:'percent',discount:10,tax:18,paid:100});assert.equal(i.subtotal,50050);assert.equal(i.discount,5005);assert.equal(i.tax,8108);assert.equal(i.total,53153);assert.equal(i.paid,10000);assert.equal(i.status,'Partially Paid');assert.throws(()=>invoice({items:[{name:'x',price:10,qty:1}],paid:11}));assert.throws(()=>invoice({items:[{name:'x',price:-1,qty:1}]}))});
test('duration and overlapping slots',()=>{let used=new Set(slotKeys('2027-01-01','10:00',45));assert.deepEqual(availability('2027-01-01',30,'09:00','11:00',used),['09:00','09:15','09:30']);assert.throws(()=>slotKeys('2027-01-01','10:00',20));assert.equal(dateOK('2027-02-30'),false)});
test('phone and URLs',()=>{assert.equal(phone('63698 83116'),'916369883116');assert.equal(safeURL('javascript:alert(1)',['google.com']),'');assert.equal(safeURL('https://google.com.evil.org',['google.com']),'')});
test('PDF cross references valid',()=>{let x=invoice({items:[{name:'Facial (basic)',qty:1,price:200}],paid:0});let p=pdf({...x,number:'BB-1',customer:{name:'Test'}});assert.ok(p.startsWith('%PDF-1.4'));let start=Number(p.match(/startxref\n(\d+)/)[1]);assert.equal(p.slice(start,start+4),'xref');assert.ok(p.includes('Total INR 200.00'))});

import {arrivalTimes,indianMobile,isDateOpen,validArrival} from '../src/lib/schedule.mjs';
import {normalisePosts,igReady} from '../src/lib/instagram.mjs';
test('arrival schedule and strict mobile validation',()=>{
 const t=arrivalTimes({open:'09:00',close:'22:00'});assert.equal(t.length,52);assert.equal(t.at(-1),'21:45');
 assert.equal(indianMobile('9876543210'),'919876543210');assert.throws(()=>indianMobile('abc9876543210'));assert.throws(()=>indianMobile('1234567890'));
 assert.equal(isDateOpen('2027-01-03',{closed_days:[0]},new Map()),false);assert.equal(isDateOpen('2027-01-03',{closed_days:[0]},new Map([['2027-01-03',true]])),true);assert.equal(validArrival('2020-01-01','09:00'),false);
});
test('official Instagram media filtering and credential status',()=>{
 assert.equal(normalisePosts([{permalink:'https://www.instagram.com/reel/ABC123/'},{permalink:'https://evil.example/p/abc'}]).length,1);
 assert.equal(igReady({IG_ACCOUNT_1:'12345',IG_API_VERSION:'v24.0',IG_TOKEN_1:'secret'})[0].configured,true);
});

import {refreshInstagram,instagramFeed} from '../src/lib/instagram.mjs';
test('Instagram official sync caches sanitized posts and retains last good data on error',async()=>{
 let cache=new Map(),db={prepare(sql){return {bind(...a){return {first:async()=>cache.get(a[0])||null,run:async()=>{cache.set(a[0],{account:a[0],data:a[1],fetched:a[2],status:a[3]})}}},all:async()=>({results:[...cache.values()]})}}};
 let env={IG_API_VERSION:'v24.0',IG_ACCOUNT_1:'123',IG_TOKEN_1:'test-token',IG_ACCOUNT_2:'456',IG_TOKEN_2:'test-token-two'};
 let calls=0;await refreshInstagram(db,env,true,async (url,req)=>{calls++;assert.equal(url.hostname,'graph.instagram.com');assert.match(req.headers.Authorization,/^Bearer /);return new Response(JSON.stringify({data:[{permalink:'https://www.instagram.com/p/abc/',caption:'Test post'}]}))});
 assert.equal(calls,2);let feed=await instagramFeed(db);assert.equal(feed.length,2);assert.equal(feed[0].posts[0].url,'https://www.instagram.com/p/abc/');assert.equal(JSON.stringify(feed).includes('test-token'),false);
 await refreshInstagram(db,env,true,async()=>new Response('',{status:401}));feed=await instagramFeed(db);assert.equal(feed[0].status,'error');assert.equal(feed[0].posts.length,1);
});

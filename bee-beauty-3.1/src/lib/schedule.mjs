import {dateOK,mins,hhmm} from './core.mjs';
export const indiaNow=()=>new Date(Date.now()+19800000).toISOString();
export const today=()=>indiaNow().slice(0,10);
export const future=()=>new Date(Date.now()+19800000+366*86400000).toISOString().slice(0,10);
export const weekday=d=>new Date(d+'T00:00:00Z').getUTCDay();
export const isDateOpen=(d,s,overrides)=>overrides.has(d)?overrides.get(d):!(s.closed_days||[]).includes(weekday(d));
export function arrivalTimes(s){let start=mins(s.open||'09:00'),end=mins(s.close||'22:00');if(start%15||end%15||start>=end)throw Error('Opening and closing times must be ordered, in 15-minute increments');return Array.from({length:(end-start)/15},(_,i)=>hhmm(start+i*15))}
export function indianMobile(v){let p=String(v??'').trim();if(/^91[6-9]\d{9}$/.test(p))p=p.slice(2);if(!/^[6-9]\d{9}$/.test(p))throw Error('Enter a valid 10-digit Indian mobile number');return '91'+p}
export function validArrival(d,t){return dateOK(d)&&d>=today()&&d<=future()&&/^([01]\d|2[0-3]):(00|15|30|45)$/.test(t||'')&&(d+'T'+t)>indiaNow().slice(0,16)}
// Recheck current settings, manual date overrides and time blocks inside the write.
export const availableSQL=`EXISTS (SELECT 1 FROM config c WHERE c.key='business'
 AND COALESCE((SELECT open FROM booking_dates WHERE date=?1),NOT EXISTS(SELECT 1 FROM json_each(COALESCE(json_extract(c.value,'$.closed_days'),'[]')) WHERE CAST(value AS INTEGER)=CAST(strftime('%w',?1) AS INTEGER)))=1
 AND ?2>=COALESCE(NULLIF(json_extract(c.value,'$.open'),''),'09:00')
 AND ?2<COALESCE(NULLIF(json_extract(c.value,'$.close'),''),'22:00')
 AND NOT EXISTS(SELECT 1 FROM booking_time_blocks WHERE date=?1 AND time=?2))`;

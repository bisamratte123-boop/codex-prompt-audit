'use strict';
// Portable reducer for an authorised, read-only page provider. Never pass messaging callbacks.
async function countHistory(source,archived,fetchPage,from,until,maxPages=3){
 const seen=new Set(),cursors=new Set(),projects=new Set(),models=new Map();
 let cursor, pages=0,duplicates=0,work=0,linked=0,invalid=0,updated=0,exhausted=false,problem=null;
 if(!['codex','chatgpt'].includes(source)||typeof archived!=='boolean'||!Number.isSafeInteger(from)||!Number.isSafeInteger(until)||from>=until)throw Error('invalid scope');
 if(!Number.isSafeInteger(maxPages)||maxPages<1||maxPages>100)throw Error('invalid budget');
 while(pages<maxPages){
   let r;try{r=await fetchPage({source,archived,mode:"history",limit:50,...(cursor?{cursor}:{})})}catch{problem="fetch";break}
   if(!Array.isArray(r?.threads)||r.threads.length>50){problem="unavailable";break}
   pages++;
   for(const x of r.threads){
     if(typeof x?.id!=="string"||!x.id){invalid++;continue}
     if(seen.has(x.id)){duplicates++;continue}
     seen.add(x.id);
     if(x.isWork===true)work++;
     if(x.projectId){projects.add(x.projectId);linked++}
     const t=typeof x.updatedAt==="number"?x.updatedAt*(x.updatedAt<1e12?1000:1):Date.parse(x.updatedAt);
     if(!Number.isFinite(t))invalid++;else if(t>=from&&t<until)updated++;
     if(source==="codex"){let k=/^gpt-6(\.\d+)?-(sol|astra|luna|terra)$/.test(x.model)&&['low','medium','high','xhigh','ultra'].includes(x.reasoningEffort)?x.model+"/"+x.reasoningEffort:"other";models.set(k,(models.get(k)||0)+1)}
   }
   cursor=r.nextCursor;
   if(Object.hasOwn(r,"nextCursor")&&(cursor===null||cursor==="")){exhausted=true;break}
   if(typeof cursor!=="string"||cursors.has(cursor)){problem="cursor";break}
   cursors.add(cursor);
 }
 return {source,archived,pages,total:seen.size,updated,linked,projects:projects.size,work,duplicates,invalid,exhausted,problem:problem??(exhausted?null:"limit"),models:Object.fromEntries(models)}
}
module.exports={countHistory};

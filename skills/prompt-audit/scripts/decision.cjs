'use strict';
// Deliberate separation between the quality gate and price assumptions.
const ok=n=>Number.isSafeInteger(n)&&n>=0;
function triage(f){
  if(!['high','medium','low'].includes(f.impact)||!['high','medium','low'].includes(f.risk))throw Error();
  const direct=f.observed===true && f.reproduced===true;
  const confidence=direct?'high':f.observed===true&&f.supported===true?'medium':'low';
  const priority=f.boundaryViolation===true?'P0':f.impact==='high'?'P1':f.impact==='medium'?'P2':'P3';
  let action='propose';
  if(f.protected===true)action='preserve';
  else if(f.protected!==false||f.boundaryViolation!==false||f.risk==='high'||confidence==='low'||f.historyChecked!==true||f.dependentsChecked!==true||f.unresolved!==false)action='review';
  else if(confidence==='medium'||f.risk==='medium')action='test';
  return {priority,impact:f.impact,risk:f.risk,confidence,action};
}
function compare(pairs){
  if(!Array.isArray(pairs)||!pairs.length)throw Error();
  const aggregate=()=>({input:0,cached:0,output:0,cases:0,accepted:0,credits:0,elapsed:0});
  const before=aggregate(),after=aggregate(),seen=new Set();
  let incomparable=false,regression=false,uncertain=false,unrated=false,missingTime=false;
  const rows=[];
  for(const pair of pairs){
    const a=pair.before,b=pair.after;
    if(!a||!b)throw Error();
    if(typeof a.promptHash!=='string'||!a.promptHash.trim()||a.promptHash!==b.promptHash||typeof a.rubric!=='string'||!a.rubric.trim()||a.rubric!==b.rubric||a.cases!==b.cases||seen.has(a.promptHash))incomparable=true;
    seen.add(a.promptHash);
    const prices=[];
    for(const [z,t] of [[a,before],[b,after]]){
      if(![z.input,z.cached,z.output,z.cases,z.accepted].every(ok)||z.cached>z.input||!z.cases||z.accepted>z.cases)throw Error();
      if(!z.input||!z.output)uncertain=true;
      for(const key of ['input','cached','output','cases','accepted'])t[key]+=z[key];
      if(z.reviewed!==true||z.allAttempts!==true||z.safe!==true)uncertain=true;
      if(!Number.isFinite(z.elapsed)||z.elapsed<=0)missingTime=true;else t.elapsed+=z.elapsed;
      let cost=null;
      if(z.verifiedRates===true&&Array.isArray(z.rates)&&z.rates.length===3&&z.rates.every(n=>Number.isFinite(n)&&n>0)){
        cost=((z.input-z.cached)*z.rates[0]+z.cached*z.rates[1]+z.output*z.rates[2])/1e6;
        t.credits+=cost;
      }else unrated=true;
      prices.push(cost);
    }
    if(b.safe===false||b.accepted<b.cases||pair.materialRegression===true)regression=true;
    if(a.accepted!==a.cases||pair.materialRegression!==false)uncertain=true;
    rows.push({rawTokenChange:b.input+b.output-a.input-a.output,creditChange:prices.some(x=>x===null)?null:prices[1]-prices[0]});
  }
  for(const t of [before,after]){
    if(unrated)t.credits=null;
    t.creditsPerAccepted=unrated||!t.accepted?null:t.credits/t.accepted;
    if(missingTime)t.elapsed=null;
    t.tokens=t.input+t.output;
  }
  const status=regression?'quality_failed':incomparable||uncertain?'inconclusive':unrated?'quality_pass_rates_unknown':
    after.creditsPerAccepted<before.creditsPerAccepted?'quality_pass_lower_estimate':'quality_pass_no_estimated_savings';
  const pct=(a,b)=>a>0&&!incomparable?(1-b/a)*100:null;
  return {status,before,after,rawTokenReductionPct:pct(before.tokens,after.tokens),estimatedCreditReductionPct:pct(before.creditsPerAccepted,after.creditsPerAccepted),rows};
}
module.exports={compare,triage};
if(require.main===module){
  try{
    const raw=require('node:fs').readFileSync(0,'utf8').replace(/^\uFEFF/,'');
    if(raw.length>262144)throw Error();
    const action=process.argv[2],data=JSON.parse(raw);
    if(action==='compare')console.log(JSON.stringify(compare(data)));
    else if(action==='triage')console.log(JSON.stringify(data.map(triage)));
    else throw Error();
  }catch{console.error('Pass a valid compare or triage array on stdin.');process.exitCode=1;}
}

'use strict';
// Trace a specific instruction, public symbol or local file. Output locations and metadata only.
const fs=require('node:fs'),p=require('node:path'),os=require('node:os'),cp=require('node:child_process');
const hash=b=>require('node:crypto').createHash('sha256').update(b).digest('hex');
const norm=s=>s.replaceAll('\\','/'),limit=256*1024;
const under=(root,file)=>!p.isAbsolute(p.relative(root,file))&&!/^\.\.(?:[\\/]|$)/.test(p.relative(root,file));
const skip=/^(?:\.git|\.env.*|\.ssh|\.aws|vendor|\.venv|venv|third_party|dist|out|build|node_modules|__pycache__|\.system|sessions|archived_sessions|memories_v2|plugins|auth\.json|credentials.*|secrets?.*|private|cache|backups?|\.cache|\.next|.*\.bak|.*\.local|\.local|.*lock\.json|.*\.min\.js)$/i;
const textFile=/(?:\.md|\.txt|\.ya?ml|\.toml|\.json|\.sh|\.ps1|\.py|\.[cm]?[jt]sx?)$/i;
const lines=s=>s.replace(/^\uFEFF/,'').split(/\r?\n/);
function inspect(root,name){
  const full=p.resolve(root,name);
  if(!under(root,full)||p.relative(root,full).split(p.sep).some(x=>skip.test(x)))throw Error('scope');
  const real=fs.realpathSync(full);
  if(!under(root,real)||real!==full||fs.lstatSync(full).isSymbolicLink())throw Error('scope');
  const st=fs.statSync(full);
  if(!st.isFile()||st.size>limit||!textFile.test(full))throw Error('unsupported');
  const body=fs.readFileSync(full);
  if(body.includes(0))throw Error('binary');
  return {body,rows:lines(body.toString('utf8'))};
}
function compare(target,line,other){
  const old=typeof other==='string'?lines(other):other.rows;
  const result={};
  if(line){
    const x=target.rows[line-1].trim();
    result.exactLineMatches=old.flatMap((r,i)=>r.trim()===x?[i+1]:[]).slice(0,4);
  }
  const existing=new Set(old.map(x=>x.trim()).filter(Boolean)),fresh=new Set(target.rows.map(x=>x.trim()).filter(Boolean));
  result.uniqueAdded=[...fresh].filter(x=>!existing.has(x)).length;
  result.uniqueRemoved=[...existing].filter(x=>!fresh.has(x)).length;
  return result;
}
function history(root,rel,target,line){
  const unavailable={status:'unknown'};
  try{
    const dot=p.join(root,'.git');
    if(!fs.existsSync(dot)||fs.realpathSync(dot)!==dot||!fs.lstatSync(dot).isDirectory()||fs.existsSync(p.join(dot,'objects','info','alternates')))return unavailable;
    const env={PATH:process.env.PATH,SystemRoot:process.env.SystemRoot,GIT_CONFIG_NOSYSTEM:'1',GIT_CONFIG_GLOBAL:process.platform==='win32'?'NUL':'/dev/null',GIT_TERMINAL_PROMPT:'0',GIT_OPTIONAL_LOCKS:'0',GIT_NO_LAZY_FETCH:'1',GIT_NO_REPLACE_OBJECTS:'1',GIT_LITERAL_PATHSPECS:'1'};
    const run=(...args)=>{
      const r=cp.spawnSync('git',['--no-pager','--no-lazy-fetch','--git-dir='+dot,'--work-tree='+root,'-c','core.fsmonitor=false','-c','core.hooksPath='+(process.platform==='win32'?'NUL':'/dev/null'),'-c','log.showSignature=false',...args],
        {env,cwd:os.tmpdir(),encoding:'utf8',maxBuffer:limit,windowsHide:true,timeout:4500,shell:false,stdio:['ignore','pipe','pipe']});
      if(r.status!==0)throw Error();return r.stdout;
    };
    const ids=run('log','--no-renames','--no-ext-diff','--no-textconv','--no-show-signature','--max-count=6','--format=%H','--',rel).split(/\r?\n/).filter(x=>/^[0-9a-f]{40,64}$/.test(x));
    return {status:ids.length?'sampled':'untracked',versions:ids.map(id=>({revision:id.slice(0,12),...compare(target,line,run('cat-file','blob',id+':'+rel))}))};
  }catch{return unavailable;}
}
function trace(args){
  const scope=args.shift(),global=scope==='global';
  if(!global&&scope!=='project')throw Error();
  const root=fs.realpathSync(global?(process.env.CODEX_HOME||p.join(os.homedir(),'.codex')):args.shift());
  let options={};
  while(args.length){
    const k=args.shift();
    if(!['--target','--name','--line','--prior','--history'].includes(k)||k in options)throw Error();
    options[k]=k==='--history'?true:args.shift();
    if(!options[k])throw Error();
  }
  const rel=norm(options['--target']||''),name=options['--name']||'',line=Number(options['--line']||0);
  if(!rel||rel!==norm(p.relative(root,p.resolve(root,rel)))||rel.includes(':')||!Number.isSafeInteger(line)||line<0)throw Error();
  if(global&&!/^(?:AGENTS(?:\.override)?\.md|(?:agents|skills|prompts)\/.+)$/i.test(rel))throw Error();
  if(name&&!/^[\w.$-]{3,90}$/.test(name))throw Error();
  const item=inspect(root,rel);
  if(line&&!item.rows[line-1]?.trim())throw Error();
  const res={sha256:hash(item.body),history:{status:'unknown'},checked:0,skipped:0,truncated:false,consumers:[],scheduleReferences:0,schedulesChecked:0,links:[]};
  if(options['--prior']){
    const f=p.resolve(options['--prior']);
    if(p.basename(f)!==p.basename(rel)||fs.realpathSync(f)!==f)throw Error();
    const prior=inspect(p.dirname(f),p.basename(f));
    res.prior={sha256:hash(prior.body),...compare(item,line,prior)};
  }
  if(options['--history'])res.history=history(root,rel,item,line);
  const literal=name&&new RegExp('(?:^|[^a-zA-Z0-9_-])'+name.replace(/[.$]/g,'\\$&')+'(?![a-zA-Z0-9_-])','i');
  let budget=8*1024*1024,visits=0;
  function walk(d){
    if(res.truncated)return;
    let entries;
    try{entries=fs.readdirSync(d,{withFileTypes:true});}catch{res.skipped++;return;}
    for(const f of entries){
      const file=p.join(d,f.name),r=norm(p.relative(root,file));
      if(++visits>12000||res.checked>=700||budget<=0){res.truncated=true;return;}
      if(global&&d===root&&!['AGENTS.md','AGENTS.override.md','skills','prompts','agents','automations','hooks.json'].includes(f.name))continue;
      if(f.isSymbolicLink()||skip.test(f.name)){res.skipped++;continue;}
      if(f.isDirectory()){walk(file);continue;}
      if(!f.isFile()||!textFile.test(r)||r===rel)continue;
      const scheduled=global&&r.startsWith('automations/');
      if(scheduled&&f.name!=='automation.toml')continue;
      let other;
      try{other=inspect(root,r);}catch{res.skipped++;continue;}
      budget-=other.body.length;res.checked++;
      if(scheduled)res.schedulesChecked++;
      const hits=[],short=norm(p.relative(p.dirname(file),p.join(root,rel)));
      for(const [i,s] of other.rows.entries()){
        const t=norm(s);
        if(t.includes(rel)||(short!==rel&&t.includes(short))||(literal&&literal.test(t)))hits.push(i+1);
      }
      if(hits.length){
        if(scheduled)res.scheduleReferences++;
        else if(res.consumers.length<25)res.consumers.push({file:r,lines:hits.slice(0,6),matches:hits.length});
        else res.truncated=true;
      }
    }
  }
  walk(root);
  if(rel.endsWith('.md'))for(const [i,s] of item.rows.entries()){
    for(const m of s.matchAll(/\[[^\]]*\]\(([^)\s]+)\)/g)){
      if(/^(?:#|[a-z]+:|\/\/)/i.test(m[1]))continue;
      if(res.links.length>=60){res.truncated=true;break;}
      let status='unknown';
      try{
        const link=p.resolve(p.dirname(p.join(root,rel)),decodeURIComponent(m[1].split('#')[0]));
        if(!under(root,link))status='outside';
        else{
          let part=root;
          for(const seg of p.relative(root,link).split(p.sep)){
            part=p.join(part,seg);
            if(fs.lstatSync(part).isSymbolicLink()){status='link-skipped';break;}
          }
          if(status==='unknown')status='present';
        }
      }catch(e){if(e.code==='ENOENT')status='missing';}
      res.links.push({line:i+1,status});
    }
  }
  return res;
}
module.exports={trace};
if(require.main===module){
  try{console.log(JSON.stringify(trace(process.argv.slice(2))));}
  catch{console.error('Check scope, target, line, optional same-name prior and public symbol. No external paths or linked targets.');process.exitCode=1;}
}

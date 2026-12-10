const {chromium}=require('playwright');
const S='/tmp/claude-0/-home-user-biographies/1efb6d43-f271-5fa4-8690-d2be2acfc681/scratchpad/';
const R='file:///home/user/biographies/chen-chengfeng/';
(async()=>{const b=await chromium.launch();
async function go(url,w,h,name,opts={},fn){const p=await b.newPage({viewport:{width:w,height:h},colorScheme:opts.dark?'dark':'light'});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto(url,{waitUntil:'load'});await p.waitForTimeout(400);if(fn)await fn(p);await p.waitForTimeout(1500);
 await p.screenshot({path:S+name+'.png'});console.log(name,await p.evaluate(()=>document.documentElement.scrollWidth),errs);await p.close();}
const jump=id=>async p=>{await p.evaluate(id=>{document.documentElement.style.scrollBehavior='auto';const e=document.getElementById(id);scrollTo(0,e.getBoundingClientRect().top+scrollY-120)},id);};
await go(R+'diary/index.html',1280,1500,'x-top',{});
await go(R+'diary/index.html',1280,1000,'x-leaf',{},async p=>{await jump('d1007')(p);await p.waitForTimeout(800);const c=await p.$('#d1007 .front .corner');const bb=await c.boundingBox();await p.mouse.move(bb.x+bb.width/2,bb.y+bb.height/2);});
await go(R+'diary/index.html',1280,1000,'x-drag',{},async p=>{await jump('d1025')(p);await p.waitForTimeout(800);const c=await p.$('#d1025 .front .corner');const bb=await c.boundingBox();await p.mouse.move(bb.x+20,bb.y+20);await p.mouse.down();await p.mouse.move(bb.x-180,bb.y+10,{steps:8});});
await go(R+'diary/index.html',1280,1000,'x-third',{dark:true},async p=>{await jump('d1108')(p);await p.click('[data-person="3"]');});
await go(R+'diary/index.html',1280,1100,'x-scale',{},async p=>{await jump('scale')(p);await p.waitForTimeout(600);for(let i=0;i<4;i++){await p.click('[data-tally]');await p.waitForTimeout(150);}});
await go(R+'diary/index.html',1280,1100,'x-qa',{},async p=>{await jump('qa')(p);});
await go(R+'diary/index.html',390,1500,'x-m',{},async p=>{await jump('d1007')(p);});
await go(R+'diary/back/index.html',1280,1200,'x-back',{},async p=>{await jump('m12')(p);});
await b.close();})();

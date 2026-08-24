
/* ===== 导航切换 ===== */
function goto(mod){
  document.querySelectorAll('#nav button').forEach(x=>x.classList.remove('active'));
  const btn=document.querySelector('#nav button[data-mod="'+mod+'"]');
  if(btn)btn.classList.add('active');
  document.querySelectorAll('main section').forEach(s=>s.classList.remove('active'));
  const sec=document.getElementById('mod-'+mod);
  if(sec)sec.classList.add('active');
  try{window.scrollTo({top:0,behavior:'smooth'});}catch(e){}
}
document.querySelectorAll('#nav button').forEach(b=>{
  b.addEventListener('click',()=>goto(b.dataset.mod));
});

/* ===== ① 职业规划 ===== */
const HOURS=[['<=40','40h以内'],['40-50','40-50h'],['>50','50h+（可接受）']];
const DAYTYPE=['远程办公','固定坐班','弹性时间','短通勤','可旅行'];
const VALUES=['工作生活平衡','高收入','成长性','稳定性','创造性','人际连接','自主权','社会价值'];
const AVOID=['加班严重','低薪','通勤远','无意义感','人际消耗','不稳定'];
const DIRS=[
  {n:'后端/算法工程师',pay:9,grow:9,bal:5,stable:8,remote:6,tags:['高收入','成长性','稳定性'],kw:['后端','算法','开发','程序员','Java','Python','Go','C++','软件工程','计算机'],skills:['Java','Python','Go','C++','SQL','Redis','Linux','微服务','机器学习','深度学习']},
  {n:'产品/项目经理',pay:8,grow:8,bal:6,stable:7,remote:5,tags:['人际连接','成长性','自主权'],kw:['产品','项目','PM','需求','原型','Axure','Figma','产品经理','项目经理'],skills:['Axure','Figma','PRD','需求分析','项目管理','沟通','数据分析']},
  {n:'UI/UX设计',pay:7,grow:7,bal:7,stable:6,remote:8,tags:['创造性','远程办公','工作生活平衡'],kw:['UI','UX','设计','视觉','交互','美工','设计师','Figma','Sketch'],skills:['Figma','Sketch','PS','AI','视觉设计','交互设计','用户体验']},
  {n:'运营/市场',pay:6,grow:6,bal:6,stable:5,remote:5,tags:['人际连接','创造性'],kw:['运营','市场','营销','推广','品牌','内容','社群','新媒体','电商','活动','用户增长'],skills:['Excel','数据分析','文案','活动策划','社群运营','新媒体','PS','剪映','SEO','投放']},
  {n:'销售/商务',pay:8,grow:6,bal:4,stable:5,remote:4,tags:['高收入','人际连接'],kw:['销售','商务','BD','客户经理','渠道','大客户','地推','电销'],skills:['沟通','谈判','客户关系','商务拓展','演讲','抗压']},
  {n:'自由职业/独立开发',pay:6,grow:7,bal:9,stable:3,remote:10,tags:['自主权','远程办公','工作生活平衡','创造性'],kw:['自由职业','独立开发','接单','副业','个人工作室','自由工作者'],skills:['前端','后端','设计','写作','运营','接单','独立交付']},
  {n:'数据分析/BI',pay:8,grow:8,bal:6,stable:7,remote:6,tags:['成长性','高收入','稳定性'],kw:['数据分析','数据','BI','商业分析','数据仓库','ETL','数分'],skills:['SQL','Python','Excel','Tableau','PowerBI','统计学','A/B测试']},
  {n:'公务员/事业单位',pay:5,grow:4,bal:8,stable:10,remote:2,tags:['稳定性','工作生活平衡'],kw:['公务员','事业编','国企','央企','体制内','行政','人事','文员'],skills:['公文写作','行政','沟通协调','政策理解','稳定执行']}
];
function fillC(kw,arr,single){
  const box=document.getElementById(kw);box.innerHTML='';
  arr.forEach(o=>{
    const v=Array.isArray(o)?o[0]:o, t=Array.isArray(o)?o[1]:o;
    const el=document.createElement('span');el.className='pill';el.textContent=t;
    el.dataset.val=v;
    el.onclick=()=>{
      if(single){
        [...box.children].forEach(c=>c.classList.remove('sel'));
        el.classList.add('sel');
      }else{
        el.classList.toggle('sel');
      }
    };
    box.appendChild(el);
  });
}
fillC('c-hours',HOURS,true);fillC('c-daytype',DAYTYPE);fillC('c-values',VALUES);fillC('c-avoid',AVOID);
function selV(kw){return [...document.getElementById(kw).children].filter(e=>e.classList.contains('sel')).map(e=>e.textContent);}
function loadResumeFile(input){
  const f=input.files&&input.files[0];
  if(!f) return;
  const reader=new FileReader();
  reader.onload=e=>{ document.getElementById('c-resume').value=e.target.result; };
  reader.readAsText(f,'UTF-8');
}
function parseResume(){
  const raw=(document.getElementById('c-resume').value||'')+' '+(document.getElementById('c-now').value||'');
  const text=raw.toLowerCase();
  const hits={};
  DIRS.forEach(d=>{
    let kw=0, sk=0, matched=[];
    (d.kw||[]).forEach(k=>{ if(text.includes(k.toLowerCase())){kw++;matched.push(k);} });
    (d.skills||[]).forEach(k=>{ if(text.includes(k.toLowerCase())){sk++;matched.push(k);} });
    hits[d.n]={kw,sk,matched};
  });
  return hits;
}
function genCareer(){
  const life=document.getElementById('c-life').value;
  const sat=+document.getElementById('c-sat').value||5;
  const cur=+document.getElementById('c-cur').value||0;
  const exp=+document.getElementById('c-exp').value||0;
  const vals=selV('c-values'), avoid=selV('c-avoid'), day=selV('c-daytype'), hrs=selV('c-hours');
  const wantRemote=day.includes('远程办公');
  const wantBal=vals.includes('工作生活平衡')||avoid.includes('加班严重');
  const wantPay=(exp-cur)>5||vals.includes('高收入');
  const wantStable=vals.includes('稳定性')||avoid.includes('不稳定');
  const resume=document.getElementById('c-resume').value.trim();
  const hits=parseResume();
  // 计算最强相关方向，用于排除空泛推荐
  const bestMatch=DIRS.map(d=>hits[d.n]).sort((a,b)=>(b.kw+b.sk)-(a.kw+a.sk))[0];
  const hasResume=resume.length>10 || bestMatch.kw+bestMatch.sk>0;
  const scored=DIRS.map(d=>{
    let s=0;
    if(wantPay)s+=d.pay*1.2; if(wantBal)s+=d.bal; if(wantRemote)s+=d.remote; if(wantStable)s+=d.stable; if(vals.includes('成长性'))s+=d.grow;
    if(avoid.includes('加班严重')&&d.bal<5)s-=3;
    // 基于简历的匹配：命中加分，完全不相关降分
    const h=hits[d.n];
    s+=h.kw*18+h.sk*8;
    if(h.kw===0 && h.sk===0 && hasResume) s-=20; // 有简历却完全不沾边，大幅降分
    return {d,score:Math.round(s*10),h};
  }).sort((a,b)=>b.score-a.score);
  const A=scored.slice(0,2), B=scored.slice(2,4);
  let html=`# 职业规划报告\n\n## 基于简历的识别`;
  if(resume.length>10 || bestMatch.kw+bestMatch.sk>0){
    html+=`\n从你的简历/当前方向中，识别到最相关的方向是：**${A[0].d.n}**。`;
    if(A[0].h.matched.length) html+=` 关键词命中：${[...new Set(A[0].h.matched)].slice(0,8).join('、')}。`;
    html+=`\n`;
  }else{
    html+=`\n你尚未上传/粘贴简历，建议先填写第一步，让推荐更贴合你的真实背景。\n`;
  }
  html+=`\n## 你的画像\n- 理想生活：${life||'（未填）'}\n- 当前方向：${document.getElementById('c-now').value||'未知'}（满意度 ${sat}/10）\n- 收入目标：${cur}万 → ${exp}万\n- 价值倾向：${vals.join('、')||'—'}\n- 想逃离：${avoid.join('、')||'—'}\n\n## A类推荐（匹配你的背景 + 能兑换想要生活）\n`;
  A.forEach(x=>{
    html+=`- **${x.d.n}**（匹配 ${x.score}）`;
    if(x.h.matched.length) html+=` 与你已有经历相关：${[...new Set(x.h.matched)].slice(0,6).join('、')}。`;
    html+=` 生活兑换：${x.d.tags.join('、')}\n`;
  });
  html+=`\n## B类推荐（可稳定兑换、痛苦可承受）\n`;
  B.forEach(x=>html+=`- **${x.d.n}**（匹配 ${x.score}）生活兑换：${x.d.tags.join('、')}\n`);
  html+=`\n## 3年成长路径（以首选 ${A[0].d.n} 为例）\n- 第1年：补齐核心技能，完成 1-2 个落地项目\n- 第2年：独立负责模块，建立行业人脉\n- 第3年：向目标收入 ${exp}万 靠拢，形成个人壁垒\n`;
  const out=document.getElementById('c-out');out.style.display='block';out.textContent=html;
  window._career={life,sat,cur,exp,vals,avoid,day,hrs,resume,A:A.map(x=>x.d.n),B:B.map(x=>x.d.n)};
  try{localStorage.setItem('jh_sig_plan','1');}catch(e){}
}
function dlCareer(){
  if(!window._career){alert('请先点「生成规划」');return;}
  const blob=new Blob([JSON.stringify(window._career,null,2)],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='career-profile.json';a.click();
}

/* ===== ③ 简历生成 ===== */
function addRow(type,data){
  data=data||{};
  const map={edu:['school','专业','degree','时间'],work:['company','岗位','时间','描述'],proj:['name','角色','时间','描述']};
  const [k1,l1,k2,l2,k3,l3,k4,l4]=map[type];
  const div=document.createElement('div');div.className='quest';
  div.innerHTML=`<input placeholder="${l1}" value="${data[k1]||''}">
    <div class="row"><input placeholder="${l2}" value="${data[k2]||''}"><input placeholder="${l3}" value="${data[k3]||''}"></div>
    <textarea placeholder="${l4}" style="margin-top:6px">${data[k4]||''}</textarea>
    <button class="ghost" style="margin-top:6px" onclick="this.parentNode.remove();renderResume()">删除</button>`;
  document.getElementById(type+'-list').appendChild(div);
  renderResume();
}
function gv(id){return (document.getElementById(id).value||'').trim();}
function rows(type){return [...document.getElementById(type+'-list').children].map(d=>{
  const i=d.querySelectorAll('input'),t=d.querySelector('textarea');
  return {a:i[0].value,b:i[1].value,c:i[2].value,d:t.value};
});}
let resumePhoto='';
function esc(s){return (s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function handlePhoto(input){const f=input.files&&input.files[0];if(!f)return;const r=new FileReader();r.onload=e=>{resumePhoto=e.target.result;renderResume();};r.readAsDataURL(f);}
function sv(id,v){const el=document.getElementById(id);if(el)el.value=v;}
function openTemplates(){window.open('resume-templates.html','_blank');}
// 一键填入示例占位数据并渲染，方便用户在挑选模板前先看真实排版效果
function fillSample(){
  sv('i-name','张明');sv('i-target','后端开发工程师');sv('i-phone','138-0000-0000');sv('i-email','zhang@example.com');
  sv('i-summary','5 年互联网后端开发经验，主导过日均千万级请求的服务重构；熟悉高并发、分布式架构与性能优化。');
  sv('i-skills','Go, Java, Python, MySQL, Redis, Kafka, Kubernetes');
  ['edu','work','proj'].forEach(t=>{const box=document.getElementById(t+'-list');if(box)box.innerHTML='';});
  addRow('edu',{school:'某某大学',major:'计算机科学与技术',degree:'本科',time:'2014.09 - 2018.06'});
  addRow('work',{company:'某科技有限公司',role:'高级后端工程师',time:'2021.07 - 至今',desc:'负责核心交易链路重构，接口 P99 延迟下降 40%；主导服务网格落地，发布效率提升 50%。'});
  addRow('work',{company:'某网络科技',role:'后端工程师',time:'2018.06 - 2021.06',desc:'搭建订单履约系统，支撑大促峰值 3 万 QPS。'});
  addRow('proj',{name:'实时风控引擎',role:'技术负责人',time:'2022',desc:'基于 Flink 实现毫秒级风控决策，拦截准确率 99.2%。'});
  const tpl=document.getElementById('i-template');if(tpl)tpl.value='t-classic';
  renderResume();
  alert('已填入示例占位数据（仅用于预览模板排版）。请把它替换成你自己的真实经历——本工具绝不编造任何信息。切换上方「模板」即可实时对比 4 种排版。');
}
function renderResume(){
  const tpl=document.getElementById('i-template').value||'t-classic';
  const name=gv('i-name'),target=gv('i-target'),phone=gv('i-phone'),email=gv('i-email');
  const summary=gv('i-summary'),skills=gv('i-skills');
  const edu=rows('edu'),work=rows('work'),proj=rows('proj');
  const photo=resumePhoto?('<img class="r-photo" src="'+resumePhoto+'">'):'';
  const contactParts=[target,phone,email].filter(Boolean);
  const contact=contactParts.length?('<div class="r-contact">'+contactParts.map(esc).join(' ｜ ')+'</div>'):'';
  const secSummary=summary?('<div class="r-block"><h2>自我评价</h2><p>'+esc(summary)+'</p></div>'):'';
  const skillItems=skills.split(/[,，]/).filter(Boolean).map(s=>'<li>'+esc(s.trim())+'</li>').join('');
  const secSkills=skillItems?('<div class="r-block"><h2>技能特长</h2><ul>'+skillItems+'</ul></div>'):'';
  const secEdu=edu.length?('<div class="r-block"><h2>教育背景</h2><ul>'+edu.map(e=>'<li><b>'+esc(e.a||'学校')+'</b> '+esc(e.b||'')+'（'+esc(e.c||'')+'）'+(e.d?('<br>'+esc(e.d)):'')+'</li>').join('')+'</ul></div>'):'';
  const secWork=work.length?('<div class="r-block"><h2>工作经历</h2><ul>'+work.map(e=>'<li><b>'+esc(e.a||'公司')+'</b> '+esc(e.b||'')+'（'+esc(e.c||'')+'）<br>'+esc(e.d||'')+'</li>').join('')+'</ul></div>'):'';
  const secProj=proj.length?('<div class="r-block"><h2>项目经历</h2><ul>'+proj.map(e=>'<li><b>'+esc(e.a||'项目')+'</b> '+esc(e.b||'')+'（'+esc(e.c||'')+'）<br>'+esc(e.d||'')+'</li>').join('')+'</ul></div>'):'';
  let html;
  if(tpl==='t-sidebar'){
    const side=photo+'<h1>'+esc(name||'你的名字')+'</h1>'+contact+secSummary+secSkills;
    html='<div class="resume-doc t-sidebar"><div class="r-side">'+side+'</div><div class="r-main">'+secEdu+secWork+secProj+'</div></div>';
  }else{
    html='<div class="resume-doc '+tpl+'">'+photo+'<h1>'+esc(name||'你的名字')+'</h1>'+contact+secSummary+secSkills+secEdu+secWork+secProj+'</div>';
  }
  document.getElementById('resume-preview').innerHTML=html;
  if(name||target){try{localStorage.setItem('jh_sig_resume','1');}catch(e){}}
}
function printResume(){
  const prev=document.getElementById('resume-preview');
  if(!prev.innerHTML.trim()){
    alert('简历预览区还是空的哦！\n\n请先填写左侧信息，或点「✨ 填入示例并预览」生成内容后再导出 PDF。');return;
  }
  const ok=confirm('即将打开浏览器打印对话框。\n\n操作步骤：\n1. 打印机选「另存为 PDF」\n2. 点「保存」\n3. 文件会保存到你的「下载」文件夹\n\n现在打开？');
  if(ok) window.print();
}
function saveResume(){localStorage.setItem('resume',JSON.stringify({
  name:gv('i-name'),target:gv('i-target'),phone:gv('i-phone'),email:gv('i-email'),
  summary:gv('i-summary'),skills:gv('i-skills'),
  edu:rows('edu'),work:rows('work'),proj:rows('proj'),photo:resumePhoto,template:document.getElementById('i-template').value
}));alert('已保存（本地）');}
function loadResume(){try{const d=JSON.parse(localStorage.getItem('resume')||'{}');
  ['name','target','phone','email','summary','skills'].forEach(k=>{if(d[k])document.getElementById('i-'+k).value=d[k];});
  if(d.photo){resumePhoto=d.photo;}
  if(d.template){document.getElementById('i-template').value=d.template;}
  (d.edu||[]).forEach(o=>addRow('edu',{school:o.a,degree:o.b,time:o.c,desc:o.d}));
  (d.work||[]).forEach(o=>addRow('work',{company:o.a,role:o.b,time:o.c,desc:o.d}));
  (d.proj||[]).forEach(o=>addRow('proj',{name:o.a,role:o.b,time:o.c,desc:o.d}));
  renderResume();
}catch(e){}}
function dlResume(){const d={name:gv('i-name'),target:gv('i-target'),phone:gv('i-phone'),email:gv('i-email'),summary:gv('i-summary'),skills:gv('i-skills'),edu:rows('edu'),work:rows('work'),proj:rows('proj'),photo:resumePhoto,template:document.getElementById('i-template').value};
  const blob=new Blob([JSON.stringify(d,null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='resume.json';a.click();}
function importResume(input){const f=input.files&&input.files[0];if(!f)return;const r=new FileReader();r.onload=e=>{try{const d=JSON.parse(e.target.result);['edu','work','proj'].forEach(t=>{const el=document.getElementById(t+'-list');if(el)el.innerHTML='';});['name','target','phone','email','summary','skills'].forEach(k=>{const el=document.getElementById('i-'+k);if(el&&d[k]!=null)el.value=d[k];});if(d.photo)resumePhoto=d.photo;if(d.template)document.getElementById('i-template').value=d.template;(d.edu||[]).forEach(o=>addRow('edu',{school:o.a,degree:o.b,time:o.c,desc:o.d}));(d.work||[]).forEach(o=>addRow('work',{company:o.a,role:o.b,time:o.c,desc:o.d}));(d.proj||[]).forEach(o=>addRow('proj',{name:o.a,role:o.b,time:o.c,desc:o.d}));saveResume();renderResume();alert('已从 JSON 恢复简历数据（已填好表单并刷新预览）');}catch(err){alert('导入失败：该文件不是有效的简历 JSON');}input.value='';};r.readAsText(f);}
function digDeep(type){
  const list=document.getElementById(type+'-list');
  const divs=[...list.children];
  if(!divs.length){alert('请先点「+ 添加」添加一条'+(type==='work'?'工作经历':'项目经历'));return;}
  let target=divs[divs.length-1];
  const ta=target.querySelector('textarea');
  const nameEl=target.querySelector('input');
  const nm=(nameEl&&nameEl.value)||(type==='work'?'这段工作':'这个项目');
  const a1=prompt('关于「'+nm+'」，你最核心的一项职责/任务是什么？（如实描述，没有就直接确定跳过）')||'';
  const a2=prompt('这段里有没有可量化的结果？如增长 X%、节省 Y 小时、服务 Z 用户。没有就写"暂无量化的结果"。')||'';
  const a3=prompt('你解决了什么难点 / 用了什么工具或方法？')||'';
  const add=[];
  if(a1.trim())add.push('职责/任务：'+a1.trim());
  if(a2.trim())add.push('结果：'+a2.trim());
  if(a3.trim())add.push('难点/方法：'+a3.trim());
  if(add.length){
    const cur=ta.value.replace(/\s*$/,'');
    ta.value=(cur?cur+'\n':'')+add.join('\n');
    renderResume();
    alert('已把你的真实回答补进该条描述（绝不替你编造）。可继续编辑，或再点一次深挖其他条目。');
  }else{alert('未填写，已跳过。请直接在文本框里补充真实细节。');}
}
['i-name','i-target','i-phone','i-email','i-summary','i-skills'].forEach(id=>document.getElementById(id).addEventListener('input',renderResume));
document.getElementById('i-template').addEventListener('change',renderResume);
document.getElementById('i-photo').addEventListener('change',function(e){handlePhoto(e.target);});
loadResume();

/* ===== ④ JD分析 ===== */
const SKILLS=['Python','Java','JavaScript','SQL','React','Vue','数据分析','机器学习','深度学习','沟通','团队协作','项目管理','英语','Go','C++','产品','运营','Testing','Linux','云原生'];
function analyzeJD(){
  const t=document.getElementById('jd-text').value;
  const co=(document.getElementById('jd-co').value||'').trim()||'未填写';
  if(!t.trim()){alert('请先粘贴JD');return;}
  const job=(t.match(/(前端|后端|算法|测试|产品|运营|数据|开发|工程师|经理|分析师)/g)||['未识别'])[0];
  const pay=(t.match(/(\d+)\s*(万|k|K|元)/g)||['未提取']).join('、');
  const exp=(t.match(/(\d+)\s*年/g)||['未提取']).join('、');
  const hit=SKILLS.filter(s=>t.includes(s));
  let html=`# JD 解析（${co}）\n- 公司：${co}\n- 岗位：*${job}*\n- 薪资线索：${pay}\n- 经验要求：${exp}\n- 技能关键词：${hit.length?hit.map(s=>'`'+s+'`').join(' '):'未匹配到内置词库'}\n`;
  const out=document.getElementById('jd-out');out.style.display='block';out.textContent=html;
  const box=document.getElementById('jd-skills');box.innerHTML='';
  hit.forEach(s=>{const el=document.createElement('span');el.className='pill sel';el.textContent=s;el.style.cursor='pointer';el.onclick=()=>el.classList.toggle('sel');box.appendChild(el);});
  document.getElementById('jd-match').style.display=hit.length?'block':'none';
  window._jdTotal=hit.length;window._jdHit=[];
  scoreJD();
  try{localStorage.setItem('jh_sig_jd',String((+localStorage.getItem('jh_sig_jd')||0)+1));}catch(e){}
}
function scoreJD(){
  const total=window._jdTotal||0;
  const got=[...document.getElementById('jd-skills').children].filter(e=>e.classList.contains('sel')).map(e=>e.textContent);
  if(!total){return;}
  const pct=Math.round(got.length/total*100);
  document.getElementById('jd-bar').style.width=pct+'%';
  document.getElementById('jd-score').textContent=`匹配度：${pct}%（你掌握 ${got.length}/${total} 项）`;
  const miss=[...document.getElementById('jd-skills').children].filter(e=>!e.classList.contains('sel')).map(e=>e.textContent);
  document.getElementById('jd-miss').textContent=miss.length?('建议补强：'+miss.join('、')):'';
}
document.getElementById('jd-skills').addEventListener('click',scoreJD);

/* ===== ④ JD分析 · 公司背景速查（联动 ⑩） ===== */
function companyScan(){
  const co=(document.getElementById('jd-co').value||'').trim();
  if(!co){alert('请先在上方填写「公司名称」');return;}
  const out=document.getElementById('jd-scan');out.style.display='block';
  out.innerHTML=
    '<h3>🔍 '+co+' · 公司背景速查清单</h3>'+
    '<p class="muted">网页不爬数据。按下面维度去对应平台自查，把结论填进 <b>⑩ 公司评价</b> 模块即可（点按钮会自动带入公司名）。</p>'+
    '<table border="1" style="width:100%;border-collapse:collapse;font-size:13px">'+
    '<tr><th style="text-align:left;padding:4px">查什么</th><th style="text-align:left;padding:4px">去哪查</th></tr>'+
    '<tr><td style="padding:4px">工商/成立时间/注册资本/法定代表人</td><td style="padding:4px">天眼查、企查查、国家企业信用信息公示系统</td></tr>'+
    '<tr><td style="padding:4px">融资/轮次/母公司/股权</td><td style="padding:4px">企查查融资历程、IT桔子、官网「关于我们」</td></tr>'+
    '<tr><td style="padding:4px">主营业务/产品/客户</td><td style="padding:4px">官网、公众号、招股书、行业研报</td></tr>'+
    '<tr><td style="padding:4px">员工规模/办公地点</td><td style="padding:4px">LinkedIn、脉脉、招聘页在招岗位数量</td></tr>'+
    '<tr><td style="padding:4px">口碑/加班/薪资/管理风格</td><td style="padding:4px">看准网、脉脉职言、牛客、小红书</td></tr>'+
    '<tr><td style="padding:4px">劳动纠纷/投诉/裁撤</td><td style="padding:4px">黑猫投诉、裁判文书网、搜「公司名+裁员/仲裁」</td></tr>'+
    '<tr><td style="padding:4px">近期负面/舆情</td><td style="padding:4px">百度新闻、微信搜一搜、知乎</td></tr>'+
    '</table>'+
    '<div style="margin-top:12px"><button class="act" onclick="gotoCompany(\''+co.replace(/'/g,'')+'\')">➡️ 带着公司名去「⑩ 公司评价」填写</button></div>';
}
function gotoCompany(co){
  const el=document.getElementById('co-name');if(el)el.value=co;
  goto('company');
}

/* ===== ⑥ 面试模拟（语音/电话面试） ===== */
const BANK={
  chu:['请做一个1分钟的自我介绍。','你为什么想投递我们公司的这个岗位？','你的职业规划是什么？','请用三个词形容自己，并各举一个例子。','你最大的优点和缺点分别是什么？'],
  qun:['如果小组意见分歧，你会如何推动大家达成一致？','作为无领导小组的 leader，你会怎么组织讨论？','请谈谈你对「远程办公利大于弊」这个观点的看法，并说明论据。','如果队友抢了你的功劳，你会怎么处理？'],
  tech:['请讲讲你最熟悉的一个项目的技术架构，以及你的角色。','遇到一个线上突发故障，你的排查思路是怎样的？','说说你对某个常用技术框架底层原理的理解。','如果要设计一个高并发的接口，你会考虑哪些方面？'],
  hr:['你的期望薪资是多少？为什么是这个数？','你为什么想离开上一家公司？','你能接受加班或出差吗？','你大概什么时候能到岗？'],
  zhong:['你对我们公司 / 这个行业有什么了解？','你未来 3 年的目标是什么？','你有什么想问我们的问题？','如果给你这个 offer，你最看重的是什么？']
};
const KEYPT={
  chu:['经历匹配','动机清晰','结构清楚','自我认知'],
  qun:['倾听他人','推动共识','逻辑清晰','角色意识'],
  tech:['架构清晰','原理扎实','排查思路','性能意识'],
  hr:['薪资合理','动机正当','稳定度高','到岗明确'],
  zhong:['了解公司','目标清晰','有思考','反问质量']
};
const ROUND_NAME={chu:'初面（HR/综合）',qun:'群面',tech:'技术面',hr:'HR面',zhong:'终面（总监/合伙人）'};
let ivPool=[],ivIdx=0,ivFinalText='',ivCurrent=null,ivTimerId=null,recog=null,recogSupported=false;
let ivAnswering=false,ivMedia=null,ivRec=null,ivChunks=[];
function fmt(s){const m=Math.floor(s/60),ss=s%60;return (m<10?'0':'')+m+':'+(ss<10?'0':'')+ss;}
function startCountdown(sec,onTick,onEnd){
  clearInterval(ivTimerId);
  const el=document.getElementById('iv-timer');let left=sec;
  el.textContent=fmt(left);el.classList.remove('warn');
  if(left<=10)el.classList.add('warn');
  ivTimerId=setInterval(()=>{
    left--;
    el.textContent=fmt(left);
    if(left<=10)el.classList.add('warn');
    if(onTick)onTick(left);
    if(left<=0){clearInterval(ivTimerId);el.textContent='00:00';if(onEnd)onEnd();}
  },1000);
}
function speak(text){
  if(!('speechSynthesis' in window))return;
  try{window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);u.lang='zh-CN';u.rate=1;u.pitch=1;window.speechSynthesis.speak(u);}catch(e){}
}
function setupRecognition(){
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR)return false;
  recog=new SR();recog.lang='zh-CN';recog.continuous=true;recog.interimResults=true;
  recog.onresult=function(e){
    let t='';
    for(let i=e.resultIndex;i<e.results.length;i++){t+=e.results[i][0].transcript;}
    ivFinalText=t;document.getElementById('iv-asr').textContent=t||'（聆听中…）';
  };
  recog.onerror=function(e){ if(e&&e.error==='not-allowed'){recogSupported=false;} };
  recog.onend=function(){ if(ivAnswering && recogSupported){ try{recog.start();}catch(e){} } };
  return true;
}
function ivStart(){
  const co=gv('iv-co'),job=gv('iv-job'),round=document.getElementById('iv-round').value;
  if(!co||!job){alert('请先填写目标公司和岗位');return;}
  document.getElementById('iv-setup').style.display='none';
  document.getElementById('iv-stage').style.display='block';
  document.getElementById('iv-company').textContent=co;
  document.getElementById('iv-job2').textContent=job;
  document.getElementById('iv-round2').textContent=ROUND_NAME[round];
  recogSupported=setupRecognition();
  if(!recogSupported){document.getElementById('iv-manual').style.display='block';document.getElementById('iv-note').textContent='提示：当前浏览器不支持语音识别（建议用 Chrome/Edge）。已被自动切换到手动输入框作答。';}
  ivNext();
}
function ivNext(){
  if(!ivCurrent && ivIdx!==0 && ivPool._r!==undefined){} // 首题由 ivStart 触发
  const round=document.getElementById('iv-round').value;
  if(ivIdx===0||ivPool._r!==round){
    ivPool=BANK[round].map((q,i)=>({q,k:KEYPT[round][i%KEYPT[round].length]}));
    ivPool._r=round;ivIdx=0;
  }
  if(ivIdx>=ivPool.length)ivIdx=0;
  ivCurrent=ivPool[ivIdx++];
  ivFinalText='';
  document.getElementById('iv-qbox').textContent=ivCurrent.q;
  document.getElementById('iv-asr').textContent='（思考时间，可在纸上打草稿）';
  document.getElementById('iv-score').style.display='none';document.getElementById('iv-score').textContent='';
  document.getElementById('iv-manual-ans').value='';
  document.getElementById('btn-iv-ans').disabled=true;
  document.getElementById('btn-iv-stop').disabled=true;
  document.getElementById('btn-iv-next').disabled=true;
  document.getElementById('iv-wave').classList.remove('on');
  speak('面试题目如下：'+ivCurrent.q);
  const think=Math.max(0,parseInt(document.getElementById('iv-think').value)||60);
  document.getElementById('iv-phase').textContent='🤔 思考中…（'+think+'秒）';
  startCountdown(think,null,()=>{ ivStartAnswer(); });
}
function ivStartAnswer(){
  if(!ivCurrent)return;
  ivAnswering=true;
  document.getElementById('iv-phase').textContent='🎤 答题中…请开始说';
  document.getElementById('btn-iv-ans').disabled=true;
  document.getElementById('btn-iv-stop').disabled=false;
  if(recogSupported){
    try{ivFinalText='';recog.start();document.getElementById('iv-wave').classList.add('on');document.getElementById('iv-asr').textContent='（正在聆听…请说话）';}catch(e){}
  }else{
    document.getElementById('iv-manual').style.display='block';
    document.getElementById('iv-asr').textContent='（浏览器不支持语音识别，请在下方手动输入框作答）';
  }
  const ansTime=Math.max(30,parseInt(document.getElementById('iv-ans-time').value)||300);
  startCountdown(ansTime,null,()=>{ ivFinishAnswer(); });
}
function ivFinishAnswer(){
  if(!ivCurrent)return;
  clearInterval(ivTimerId);
  document.getElementById('iv-wave').classList.remove('on');
  ivAnswering=false;
  if(recogSupported){try{recog.stop();}catch(e){}}
  if(ivRec&&ivRec.state==='recording'){try{ivRec.stop();}catch(e){}}
  let text;
  if(recogSupported && ivFinalText && ivFinalText.trim()){
    text=ivFinalText;document.getElementById('iv-asr').textContent=text;
  }else{
    text=document.getElementById('iv-manual-ans').value;
  }
  document.getElementById('iv-phase').textContent='✅ 已结束，评分中…';
  const k=ivCurrent.k;
  const hit=k.filter(x=>text.includes(x)).length;
  const pct=Math.round(hit/(k.length||1)*100);
  const sc=document.getElementById('iv-score');sc.style.display='block';
  sc.textContent=`【规则评分】命中参考要点 ${hit}/${k.length} → ${pct}%（关键词命中率，仅供参考）\n参考要点：${k.join('、')}\n\n你的回答：\n${text||'（空）'}`;
  document.getElementById('btn-iv-next').disabled=false;
  if(aiReady() && text && text.trim()){
    sc.textContent+='\n\n🤖 AI 深度点评中…';
    const sys='你是资深面试教练。用户刚完成一道面试题。请基于题目、参考要点和用户回答，给出：1.亮点；2.不足；3.改进建议（给具体话术）。中文，300字内。';
    const user=`题目：${ivCurrent.q}\n参考要点：${k.join('、')}\n用户回答：${text}`;
    callAI(sys,user).then(res=>{
      if(res.err){sc.textContent+='\n（AI点评失败：'+(res.msg||res.err)+'）';}
      else{sc.textContent+='\n\n'+res.text;}
    });
  }
}
function ivExit(){
  clearInterval(ivTimerId);
  if(recogSupported){try{recog.stop();}catch(e){}}
  if('speechSynthesis' in window)window.speechSynthesis.cancel();
  document.getElementById('iv-stage').style.display='none';
  document.getElementById('iv-setup').style.display='block';
  ivCurrent=null;ivIdx=0;ivPool=[];
  try{const rl=document.getElementById('iv-round');const rlMap={chu:'初面',qun:'群面',tech:'技术面',hr:'HR面',zhong:'终面'};const rlLabel=rl?(rlMap[rl.value]||rl.value):'未填';const rv=JSON.parse(localStorage.getItem('jh_reviews')||'[]');rv.push({ts:Date.now(),kind:'模拟',round:rlLabel,co:gv2('iv-co'),job:gv2('iv-job'),self:null,summary:(gv2('iv-co')||'?')+(gv2('iv-job')||'')+' 完成一次模拟',uid:Date.now()+'-'+Math.random().toString(36).slice(2,7)});localStorage.setItem('jh_reviews',JSON.stringify(rv));}catch(e){}
}
function ivToggleRecord(){
  const list=document.getElementById('iv-rec-list');
  const btn=document.getElementById('btn-iv-rec');
  if(ivRec&&ivRec.state==='recording'){try{ivRec.stop();}catch(e){}return;}
  if(!navigator.mediaDevices||!window.MediaRecorder){
    alert('当前浏览器不支持录音（部分旧版 Safari 可能不支持）。可改用 Chrome/Edge，或在下方手动输入框作答。');
    document.getElementById('iv-manual').style.display='block';return;
  }
  if(!ivCurrent){alert('请先点「开始答题」再录音');return;}
  navigator.mediaDevices.getUserMedia({audio:true}).then(stream=>{
    ivMedia=stream;ivChunks=[];
    const mr=window.MediaRecorder;
    const opt=(mr.isTypeSupported&&mr.isTypeSupported('audio/webm'))?{mimeType:'audio/webm'}:undefined;
    ivRec=new mr(opt);
    ivRec.ondataavailable=e=>{if(e.data&&e.data.size)ivChunks.push(e.data);};
    ivRec.onstop=()=>{
      const blob=new Blob(ivChunks,{type:ivRec.mimeType||'audio/webm'});
      const url=URL.createObjectURL(blob);
      const co=(document.getElementById('iv-co').value||'回答').replace(/\s+/g,'');
      const a=document.createElement('audio');a.controls=true;a.src=url;
      const dl=document.createElement('a');dl.href=url;dl.download=co+'-回答'+Date.now()+'.webm';dl.textContent='⬇️ 下载录音';
      const box=document.createElement('div');box.style.margin='6px 0';
      box.appendChild(a);box.appendChild(document.createTextNode(' '));box.appendChild(dl);
      list.appendChild(box);
      if(ivMedia){ivMedia.getTracks().forEach(t=>t.stop());ivMedia=null;}
      if(btn)btn.textContent='🎙️ 录音';
      document.getElementById('iv-manual').style.display='block';
      const note=document.createElement('div');note.className='muted';note.style.fontSize='12px';
      note.textContent='已保存录音（可回听/下载）。本机无语音识别时，请边听边在上方手动框整理文字稿，AI 点评将基于文字稿。';
      list.appendChild(note);
    };
    ivRec.start();
    if(btn)btn.textContent='⏹ 停止录音';
    document.getElementById('iv-asr').textContent='（录音中…说完后点「停止录音」）';
  }).catch(err=>{
    alert('无法访问麦克风：'+(err&&err.message||err)+'。请检查浏览器权限，或用下方手动输入框。');
    document.getElementById('iv-manual').style.display='block';
  });
}
function genReview(){
  const f={co:gv('rv-co'),job:gv('rv-job'),date:gv('rv-date'),type:gv('rv-type'),len:gv('rv-len'),diff:gv('rv-diff'),
    q:gv('rv-q'),best:gv('rv-best'),worst:gv('rv-worst'),react:gv('rv-react'),self:gv('rv-self'),act:gv('rv-act')};
  let h=`# 面试复盘报告\n- 公司/岗位：${f.co} ${f.job}\n- 日期：${f.date} | 类型：${f.type} | 时长：${f.len}分钟 | 难度：${f.diff}/10\n\n## 题目回顾\n${f.q||'—'}\n## 最佳回答\n${f.best||'—'}\n## 待改进\n${f.worst||'—'}\n## 面试官互动\n${f.react||'—'}\n## 自我评估\n${f.self||'—'}\n## 下一步行动项\n${f.act||'—'}\n`;
  const out=document.getElementById('rv-out');out.style.display='block';out.textContent=h;
}

/* ===== ⑥ 日程管理 ===== */
const RM={'1d':{label:'提前1天',trig:'-P1D',ms:864e5},'2h':{label:'提前2小时',trig:'-PT2H',ms:72e5},'30m':{label:'提前30分钟',trig:'-PT30M',ms:18e5}};
let SCHED=JSON.parse(localStorage.getItem('sched')||'[]');
function addSchedule(){
  let rm=[...document.querySelectorAll('.rm-chk:checked')].map(c=>c.value);
  if(!rm.length)rm=['30m'];
  const o={co:gv('sc-co'),job:gv('sc-job'),dt:gv('sc-dt'),loc:gv('sc-loc'),type:gv('sc-type'),len:gv('sc-len'),con:gv('sc-con'),remind:rm};
  if(!o.co||!o.dt){alert('公司和时间必填');return;}
  SCHED.push(o);localStorage.setItem('sched',JSON.stringify(SCHED));renderSched();
}
function renderSched(){
  const box=document.getElementById('sc-list');box.innerHTML='';
  SCHED.forEach((o,i)=>{
    const d=new Date(o.dt), t=d.getTime();
    const rem=(o.remind&&o.remind.length)?o.remind:['30m'];
    const tips=rem.map(r=>`· ${RM[r].label}（${new Date(t-RM[r].ms).toLocaleString()}）${o.type?(' 准备：'+o.type):''}`).join('\n');
    const div=document.createElement('div');div.className='quest';
    div.innerHTML=`<div class="q">${o.co} · ${o.job} <span class="soon">(${o.type||''})</span></div>
      <div>时间：${o.dt} ｜ 地点：${o.loc||'—'} ｜ 时长：${o.len||'?'}分钟 ｜ 联系人：${o.con||'—'}</div>
      <div class="muted" style="white-space:pre-wrap;margin-top:6px">提醒清单：\n${tips}</div>
      <div style="margin-top:8px"><span class="ics-link" onclick="dlICS(${i})">导出 .ics 日历</span> ｜ <span class="ics-link" style="color:var(--warn)" onclick="delSched(${i})">删除</span></div>`;
    box.appendChild(div);
  });
}
function delSched(i){SCHED.splice(i,1);localStorage.setItem('sched',JSON.stringify(SCHED));renderSched();}
function pad(n){return n<10?'0'+n:n;}
function dlICS(i){
  const o=SCHED[i];const d=new Date(o.dt);const end=new Date(d.getTime()+(+o.len||60)*60000);
  const f=x=>{const t=new Date(x);return t.getFullYear()+pad(t.getMonth()+1)+pad(t.getDate())+'T'+pad(t.getHours())+pad(t.getMinutes())+pad(t.getSeconds());};
  const rem=(o.remind&&o.remind.length)?o.remind:['30m'];
  const alarms=rem.map(r=>`BEGIN:VALARM\nTRIGGER:${RM[r].trig}\nACTION:DISPLAY\nDESCRIPTION:面试提醒 ${o.co}\nEND:VALARM`).join('\n');
  const ics=`BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//JobHelper//CN\nBEGIN:VEVENT\nUID:${i}@jobhelper\nDTSTAMP:${f(d)}\nDTSTART:${f(d)}\nDTEND:${f(end)}\nSUMMARY:面试 ${o.co} ${o.job}\nLOCATION:${o.loc||''}\nDESCRIPTION:类型:${o.type||''} 联系人:${o.con||''}\n${alarms}\nEND:VEVENT\nEND:VCALENDAR`;
  const blob=new Blob([ics],{type:'text/calendar'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=`interview_${o.co}.ics`;a.click();
}
renderSched();

/* ===== ⑦ Offer比较 ===== */
const O_DIMS=['薪资','地点','前景','文化','强度','福利','稳定','成长','生活平衡'];
let OFFERS=[];
function addOffer(){
  const id=OFFERS.length;
  OFFERS.push(O_DIMS.map(()=>5));
  const div=document.createElement('div');div.className='quest';div.dataset.id=id;
  let h=`<label>Offer 名称</label><input class="oname" placeholder="公司A">`;
  O_DIMS.forEach((dm,j)=>{h+=`<div class="row"><div style="flex:0 0 110px">${dm}</div><input type="number" min="1" max="10" value="5" data-d="${j}" oninput="updOffer(${id},${j},this.value)"></div>`;});
  div.innerHTML=h;document.getElementById('offer-forms').appendChild(div);
}
function updOffer(id,j,v){OFFERS[id][j]=+v||0;}
function buildWeights(){
  const box=document.getElementById('offer-weights');box.innerHTML='';
  O_DIMS.forEach((dm,j)=>{const d=document.createElement('div');d.innerHTML=`<label>${dm}</label><input type="number" value="10" data-w="${j}" id="w${j}">`;box.appendChild(d);});
}
buildWeights();
function calcOffer(){
  const names=[...document.querySelectorAll('.oname')].map(i=>i.value||'未命名');
  const W=O_DIMS.map((_,j)=>+(document.getElementById('w'+j).value||0));
  const sum=W.reduce((a,b)=>a+b,0);
  if(sum!==100){alert('权重总和需=100，当前='+sum);return;}
  const res=OFFERS.map((o,i)=>{let s=0;o.forEach((v,j)=>s+=v*W[j]);return {n:names[i],s:Math.round(s/10)};}).sort((a,b)=>b.s-a.s);
  let html=`<h3>决策矩阵</h3><table><tr><th>维度</th>${names.map(n=>`<th>${n}</th>`).join('')}</tr>`;
  O_DIMS.forEach((dm,j)=>{html+=`<tr><th>${dm}</th>${OFFERS.map(o=>`<td>${o[j]}</td>`).join('')}</tr>`;});
  html+=`<tr><th>加权总分</th>${res.map(r=>`<td class="ok">${r.s}</td>`).join('')}</tr></table>`;
  html+=`<h3>排名</h3>`+res.map((r,i)=>`${i+1}. ${r.n} — ${r.s} 分`).join('\n');
  document.getElementById('offer-out').innerHTML=html.replace(/\n/g,'<br>');
  drawRadar();
}
function drawRadar(){
  const cv=document.getElementById('offer-radar');cv.style.display='block';const ctx=cv.getContext('2d');
  const cx=210,cy=180,R=130,N=O_DIMS.length;ctx.clearRect(0,0,420,360);
  ctx.strokeStyle='#ccc';for(let r=1;r<=4;r++){ctx.beginPath();for(let i=0;i<=N;i++){const a=Math.PI*2*i/N-Math.PI/2;const x=cx+R*r/4*Math.cos(a),y=cy+R*r/4*Math.sin(a);i?ctx.lineTo(x,y):ctx.moveTo(x,y);}ctx.stroke();}
  ctx.fillStyle='#6b7280';O_DIMS.forEach((dm,i)=>{const a=Math.PI*2*i/N-Math.PI/2;ctx.fillText(dm,cx+(R+14)*Math.cos(a),cy+(R+14)*Math.sin(a));});
  const cols=['#4f46e5','#16a34a','#dc2626','#f59e0b'];
  OFFERS.forEach((o,oi)=>{ctx.strokeStyle=cols[oi%4];ctx.fillStyle=cols[oi%4];ctx.beginPath();
    o.forEach((v,i)=>{const a=Math.PI*2*i/N-Math.PI/2;const x=cx+R*(v/10)*Math.cos(a),y=cy+R*(v/10)*Math.sin(a);i?ctx.lineTo(x,y):ctx.moveTo(x,y);});ctx.closePath();ctx.stroke();});
}
addOffer();

/* ===== ⑧ 公司评价 ===== */
const GUIDE={'看准网':'员工评价、薪资水平','脉脉':'内部人士反馈、公司文化','职友会':'面试经验、工作环境','Glassdoor':'国际公司英文评价','知乎/小红书':'相关讨论'};
document.getElementById('co-guide').textContent='# 自查指引（去对应平台搜公司名）\n'+Object.entries(GUIDE).map(([k,v])=>`- **${k}**：查${v}`).join('\n')+'\n\n维度：薪资 / 加班 / 团队氛围 / 发展前景 / 稳定性 / 管理层';
function genCompany(){
  const name=gv('co-name'),info=gv('co-info');
  if(!name){alert('请填公司名');return;}
  let h=`# ${name} 公司评估报告\n## 信息来源\n`+Object.entries(GUIDE).map(([k])=>`- ${k}`).join('\n')+`\n## 搜集到的信息\n${info||'（待补充）'}\n## 评估维度\n薪资 / 加班 / 团队氛围 / 发展前景 / 稳定性 / 管理层 —— 请对照上方信息逐维度评价。`;
  const out=document.getElementById('co-out');out.style.display='block';out.textContent=h;
}

/* ===== ⑨ 辅助抉择 ===== */
function dcSwitch(){
  const m=document.getElementById('dc-method').value,box=document.getElementById('dc-box');box.innerHTML='';
  if(m==='weight'){box.innerHTML='<div class="muted">为各选项按维度打分，算加权总分（类似 Offer 比较，可在⑦使用）</div>';}
  else if(m==='swot'){box.innerHTML=['优势S','劣势W','机会O','威胁T'].map(x=>`<label>${x}</label><textarea data-sw="${x}" placeholder="列出${x}…"></textarea>`).join('');}
  else if(m==='tree'){box.innerHTML='<label>关键决策条件（如：是否接受异地？薪资是否达标？）</label><textarea id="dc-tree" placeholder="每行一个条件…"></textarea>';}
  else if(m==='cba'){box.innerHTML='<label>长期收益</label><textarea id="dc-ben" placeholder=""></textarea><label>短期成本</label><textarea id="dc-cost" placeholder=""></textarea>';}
}
function genDecision(){
  const m=document.getElementById('dc-method').value;let h='# 决策分析报告\n';
  if(m==='weight'){h+='请使用「⑦ Offer比较」模块完成加权评分。';}
  else if(m==='swot'){[...document.querySelectorAll('[data-sw]')].forEach(t=>{h+=`\n## ${t.dataset.sw}\n${t.value||'—'}\n`;});}
  else if(m==='tree'){h+='## 决策树条件\n'+(gv('dc-tree').split('\n').filter(Boolean).map(c=>'- '+c).join('\n')||'—');}
  else if(m==='cba'){h+=`## 长期收益\n${gv('dc-ben')||'—'}\n## 短期成本\n${gv('dc-cost')||'—'}\n`;
    h+='\n> 量化对比：若长期收益明显高于短期成本，倾向推进。';}
  h+='\n\n> ⚠️ 最终决定权在你，本分析仅供参考。';
  const out=document.getElementById('dc-out');out.style.display='block';out.textContent=h;
}
dcSwitch();

/* ===== ⑦ 面试复盘 ===== */
function gv2(id){return (document.getElementById(id).value||'').trim();}
function genReviewFull(){
  const f={
    co:gv2('rv2-co'),job:gv2('rv2-job'),date:gv2('rv2-date'),type:gv2('rv2-type'),cnt:gv2('rv2-cnt'),len:gv2('rv2-len'),
    diff:gv2('rv2-diff'),atm:gv2('rv2-atm'),self:gv2('rv2-self'),conf:gv2('rv2-conf'),
    memo:gv2('rv2-memo'),best:gv2('rv2-best'),worst:gv2('rv2-worst'),unexp:gv2('rv2-unexp'),tech:gv2('rv2-tech'),
    react:gv2('rv2-react'),follow:gv2('rv2-follow'),q:gv2('rv2-q'),body:gv2('rv2-body'),
    well:gv2('rv2-well'),bad:gv2('rv2-bad'),gap:gv2('rv2-gap'),comm:gv2('rv2-comm'),
    prob:gv2('rv2-prob'),next:gv2('rv2-next'),sig:gv2('rv2-sig'),time:gv2('rv2-time'),
    learn:gv2('rv2-learn'),prac:gv2('rv2-prac'),res:gv2('rv2-res'),followup:gv2('rv2-followup')
  };
  let h=`# 面试复盘报告\n- 公司/岗位：${f.co||'—'} ${f.job||''}\n- 日期：${f.date||'—'} ｜ 类型：${f.type||'—'} ｜ 时长：${f.len||'?'}分钟 ｜ 面试官：${f.cnt||'?'}人 ｜ 难度：${f.diff||'—'}\n\n`;
  h+=`## 一、难度与状态\n- 氛围：${f.atm||'—'} ｜ 自评：${f.self||'?'} /10 ｜ 信心变化：${f.conf||'—'}\n\n`;
  h+=`## 二、题目回顾\n- 印象最深：${(f.memo||'—').replace(/\n/g,'；')}\n- 答得最好：${f.best||'—'}\n- 答得最差：${f.worst||'—'}\n- 没准备到的：${f.unexp||'—'}\n- 技术深挖：${f.tech||'—'}\n\n`;
  h+=`## 三、面试官互动\n- 反应：${f.react||'—'} ｜ 追问：${f.follow||'—'}\n- 我的反问：${f.q||'—'}\n- 肢体语言：${f.body||'—'}\n\n`;
  h+=`## 四、自我反思\n- 做得好：${f.well||'—'}\n- 可改进：${f.bad||'—'}\n- 知识盲区：${f.gap||'—'}\n- 沟通问题：${f.comm||'—'}\n\n`;
  h+=`## 五、结果预判\n- 通过概率：${f.prob||'—'} ｜ 下一轮：${f.next||'—'}\n- 信号：${f.sig||'—'}\n- 出结果：${f.time||'—'}\n\n`;
  h+=`## 六、下一步行动\n- 补知识点：${f.learn||'—'}\n- 重准备：${f.prac||'—'}\n- 简历调整：${f.res||'—'}\n- 跟进：${f.followup||'—'}\n`;
  window._review=h;
  try{localStorage.setItem('jh_sig_review',String((+localStorage.getItem('jh_sig_review')||0)+1));}catch(e){}
  try{const rv=JSON.parse(localStorage.getItem('jh_reviews')||'[]');rv.push({ts:Date.now(),kind:'复盘',round:(document.getElementById('rv2-round')?document.getElementById('rv2-round').value:'')||gv2('rv2-type')||'未填',co:gv2('rv2-co'),job:gv2('rv2-job'),self:(+gv2('rv2-self')||0)||null,summary:((gv2('rv2-co')||'')+(gv2('rv2-job')||'')+' 难度 '+(gv2('rv2-diff')||'?')+' 自评 '+(gv2('rv2-self')||'?')),uid:Date.now()+'-'+Math.random().toString(36).slice(2,7)});localStorage.setItem('jh_reviews',JSON.stringify(rv));}catch(e){}
  const out=document.getElementById('rv2-out');out.style.display='block';out.textContent=h;
}
function dlReview(){
  if(!window._review){alert('请先生成复盘报告');return;}
  const b=new Blob([window._review],{type:'text/markdown;charset=utf-8'});
  const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='面试复盘报告.md';a.click();
}
function matchOpt(val,opts){if(!val)return null;val=String(val);for(const o of opts){if(val.indexOf(o)>=0)return o;}return null;}
async function aiReview(){
  if(!aiReady()){alert('请先点右上角 ⚙️ AI设置，填入你的 DeepSeek Key');return;}
  if(!window._review){genReviewFull();}
  const sys='你是面试教练。用户会给你一份结构化的面试复盘记录（7 维度）。请严格按格式回复：先用 ```json 代码块包裹一个 JSON 对象，字段为 prob（通过概率，取值只能是「很高/较高/一般/较低」之一）、next（是否提下一轮，取值只能是「有/未提/不确定」之一）、sig（面试官释放的信号，1-2句）、time（大概多久出结果，1句）、learn（要补的知识点，分点）、prac（要重准备的问题，分点）、res（简历是否要调整/怎么调，1-2句）、followup（是否发感谢信/跟进要点，含话术要点）。JSON 之后再用中文 Markdown 输出：1) 本次综合诊断（优势/不足）；2) 最该补的 3 个能力点（排优先级）；3) 下一场同类面试的具体准备清单；4) 是否该发感谢信及话术要点。理性、具体、可操作。';
  const out=document.getElementById('rv2-out');out.style.display='block';out.textContent=window._review+'\n\n---\n\n🤖 深度复盘中…';
  const res=await callAI(sys,window._review);
  if(res.err){out.textContent=window._review+'\n\n⚠️ AI 调用失败：'+(res.msg||res.err);if(res.err==='NET')out.textContent+='\n（可能是网络/CORS 限制）';return;}
  const txt=res.text||'';
  let json=null;
  const m=txt.match(/```json\s*([\s\S]*?)```/i);
  if(m){try{json=JSON.parse(m[1]);}catch(e){}}
  if(!json){const s=txt.indexOf('{'),e=txt.lastIndexOf('}');if(s>=0&&e>s){try{json=JSON.parse(txt.slice(s,e+1));}catch(e){}}}
  if(json){
    const set=(id,v)=>{const el=document.getElementById(id);if(el&&v!=null&&v!=='')el.value=v;};
    const pv=matchOpt(json.prob,['很高','较高','一般','较低']);if(pv)document.getElementById('rv2-prob').value=pv;
    const nv=matchOpt(json.next,['有','未提','不确定']);if(nv)document.getElementById('rv2-next').value=nv;
    set('rv2-sig',json.sig);set('rv2-time',json.time);set('rv2-learn',json.learn);set('rv2-prac',json.prac);set('rv2-res',json.res);set('rv2-followup',json.followup);
  }
  let report=txt.replace(/```json[\s\S]*?```/i,'').trim();
  if(!report)report=txt;
  out.textContent=window._review+'\n\n---\n\n'+report;
  if(json)out.textContent+='\n\n> ✅ 上方「结果预判 / 下一步行动」已由 AI 填好，你可直接修改，再点「生成复盘报告」导出。';
  window._review=out.textContent;
}

/* ===== 方案1：自填 key + localStorage + callAI ===== */
const AI_KEY_LS='jh_ai_settings';
function getAI(){try{return JSON.parse(localStorage.getItem(AI_KEY_LS)||'{}');}catch(e){return{};}}
function aiReady(){const s=getAI();return !!(s.apiKey&&s.apiKey.indexOf('sk-')===0);}
function openAI(){const s=getAI();document.getElementById('ai-key').value=s.apiKey||'';document.getElementById('ai-base').value=s.baseUrl||'https://api.deepseek.com';document.getElementById('ai-model').value=s.model||'deepseek-v4-flash';document.getElementById('ai-modal').style.display='flex';}
function closeAI(){document.getElementById('ai-modal').style.display='none';}
function saveAI(){const s={apiKey:document.getElementById('ai-key').value.trim(),baseUrl:document.getElementById('ai-base').value.trim().replace(/\/$/,''),model:document.getElementById('ai-model').value};if(!s.apiKey){alert('请填写 Key');return;}if(s.apiKey.indexOf('sk-')!==0){alert('Key 应以 sk- 开头');return;}localStorage.setItem(AI_KEY_LS,JSON.stringify(s));closeAI();refreshAITag();document.getElementById('ai-status').textContent='已保存（仅本机浏览器）';}
function clearAI(){localStorage.removeItem(AI_KEY_LS);refreshAITag();document.getElementById('ai-status').textContent='已清除';}
function refreshAITag(){const tag=document.getElementById('ai-tag');if(aiReady()){tag.textContent='🤖 AI已启用';tag.style.background='rgba(34,197,94,.3)';tag.style.color='#063';}else{tag.textContent='免Key · 规则模板';tag.style.background='rgba(255,255,255,.18)';tag.style.color='';}}
async function callAI(system,user){
  const s=getAI();
  if(!aiReady())return {err:'NO_KEY'};
  const url=s.baseUrl+'/v1/chat/completions';
  try{
    const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+s.apiKey},body:JSON.stringify({model:s.model,messages:[{role:'system',content:system},{role:'user',content:user}],max_tokens:1600,temperature:0.7})});
    if(!r.ok){const e=await r.text();return {err:'HTTP_'+r.status,msg:e.slice(0,300)};}
    const d=await r.json();
    return {text:(d.choices&&d.choices[0]&&d.choices[0].message&&d.choices[0].message.content)||''};
  }catch(e){return {err:'NET',msg:String(e)};}
}

/* ===== ④ JD分析 · AI 深度版 ===== */
async function aiJD(){
  const t=document.getElementById('jd-text').value;
  if(!t.trim()){alert('请先粘贴 JD 文案');return;}
  if(!aiReady()){alert('请先点右上角 ⚙️ AI设置，填入你的 DeepSeek Key');return;}
  const sys='你是资深HR与招聘专家。用户会粘贴一段招聘JD，请结构化分析并输出：\n1.岗位核心职责（3-5条）\n2.硬性要求（学历/经验年限/必备技能）\n3.软性要求（沟通、协作、抗压等）\n4.薪资与福利线索（若文中提及）\n5.候选人如何针对性准备简历与面试（具体可操作建议）\n用中文、分点、专业但易懂，控制在400字内。';
  const out=document.getElementById('jd-out');out.style.display='block';out.textContent='🤖 深度分析中…';
  const res=await callAI(sys,t);
  if(res.err){out.textContent='⚠️ AI 调用失败：'+(res.msg||res.err)+(res.err==='NO_KEY'?'（请先设置 Key）':'');if(res.err==='NET')out.textContent+='\n（可能是网络/CORS 限制，可改用本地部署或后端代理）';return;}
  out.textContent=res.text;
}

/* ===== ③ 简历 · AI 润色 ===== */
async function aiResume(){
  if(!aiReady()){alert('请先点右上角 ⚙️ AI设置，填入你的 DeepSeek Key');return;}
  const data={name:gv('i-name'),target:gv('i-target'),phone:gv('i-phone'),email:gv('i-email'),summary:gv('i-summary'),skills:gv('i-skills'),edu:rows('edu'),work:rows('work'),proj:rows('proj')};
  if(!data.name&&!data.target&&!data.summary&&!data.work.length&&!data.proj.length){alert('先填点基本信息（姓名/求职意向/自我评价/经历）再润色');return;}
  const sys='你是简历优化专家。用户会给你一份结构化简历草稿（JSON，字段含 name/target/summary/skills/edu/work/proj）。【严禁编造】绝不允许臆测或虚构任何用户未提供的公司、项目、数字、百分比、排名、奖项或成果——只能基于用户给出的真实素材进行改写、润色、结构化与修正。请：\n1.把自我评价、工作经历、项目描述改写成专业、动词开头、条理清晰的表达；量化成果仅可使用用户已明确写出的数字，不得自行估算或编造；\n2.若某处缺少量化成果或关键细节，不要替用户虚构，而是在末尾「## 优化建议」下用「⚠️ 需你补充的真实信息」清单（以提问方式引导用户自行补全）；\n3.修正不专业的表述。\n直接输出优化后的完整简历文本（Markdown 格式），末尾用「## 优化建议」列出改进点。中文。';
  const out=document.getElementById('resume-ai');out.style.display='block';out.textContent='🤖 润色中…';
  const res=await callAI(sys,JSON.stringify(data,null,2));
  if(res.err){out.style.display='block';out.textContent='⚠️ AI 调用失败：'+(res.msg||res.err)+(res.err==='NO_KEY'?'（请先设置 Key）':'');if(res.err==='NET')out.textContent+='\n（可能是网络/CORS 限制）';return;}
  out.textContent=res.text;
}

/* ===== ⑧ 我的求职画像 ===== */
const PF_DIMS=[
  {k:'skill',label:'硬技能匹配',hint:'与目标岗位的硬性技能/项目经验匹配度'},
  {k:'comm', label:'表达沟通',  hint:'面试中把想法说清楚、结构化表达的能力'},
  {k:'prep', label:'面试准备度',hint:'对岗位/公司/常见题的准备充分程度'},
  {k:'char', label:'性格匹配',  hint:'与岗位所需特质的契合（抗压/主动/协作）'},
  {k:'refl', label:'自我认知反思',hint:'复盘、发现盲区、持续改进的意识'},
  {k:'stab', label:'稳定性规划清晰',hint:'职业方向清晰、规划稳定、长期意愿'}
];
function buildPfGrid(){
  const g=document.getElementById('pf-grid');if(!g)return;g.innerHTML='';
  PF_DIMS.forEach((d,i)=>{
    const id='pf-'+d.k;
    const wrap=document.createElement('div');wrap.style.minWidth='150px';
    wrap.innerHTML='<label>'+(i+1)+'. '+d.label+'<br><span class="muted" style="font-size:11px">'+d.hint+'</span></label>'+
      '<input id="'+id+'" type="range" min="1" max="10" value="6" oninput="document.getElementById(\''+id+'-v\').textContent=this.value">'+
      ' <span id="'+id+'-v" style="font-weight:700">6</span> /10';
    g.appendChild(wrap);
  });
}
function pfSignals(){
  const get=k=>+localStorage.getItem(k)||0;
  return {review:get('jh_sig_review'),jd:get('jh_sig_jd'),resume:get('jh_sig_resume'),plan:get('jh_sig_plan')};
}
function pfShowSignals(){
  const el=document.getElementById('pf-signals');if(!el)return;
  const s=pfSignals();
  let rounds=0;try{rounds=JSON.parse(localStorage.getItem('jh_reviews')||'[]').length;}catch(e){}
  el.innerHTML='📡 已收集到你在本页的痕迹：面试复盘 <b>'+s.review+'</b> 次 ｜ JD分析 <b>'+s.jd+'</b> 次 ｜ 简历生成 <b>'+(s.resume?'已':'未')+'</b> ｜ 职业规划 <b>'+(s.plan?'已':'未')+'</b> ｜ 模拟/复盘时间线 <b>'+rounds+'</b> 条。（测评刷题在独立题库页，本页暂不自动统计）';
}
function pfScores(){
  const sc={};PF_DIMS.forEach(d=>sc[d.k]=+(document.getElementById('pf-'+d.k).value||6));
  const s=pfSignals();
  if(s.review>0)sc.refl=Math.min(10,sc.refl+1);
  if(s.jd>0)sc.prep=Math.min(10,sc.prep+1);
  if(s.resume)sc.skill=Math.min(10,sc.skill+1);
  if(s.plan)sc.stab=Math.min(10,sc.stab+1);
  return sc;
}
function savePerson(){
  const p={name:gv2('pf-name'),target:gv2('pf-target'),stage:document.getElementById('pf-stage').value};
  try{localStorage.setItem('jh_person',JSON.stringify(p));}catch(e){}
  loadPerson();
}
function loadPerson(){
  const el=document.getElementById('pf-person-view');if(!el)return;
  let p={};try{p=JSON.parse(localStorage.getItem('jh_person')||'{}');}catch(e){}
  if(p.name||p.target||p.stage){el.innerHTML='当前画像对象：<b>'+(p.name||'（未填姓名）')+'</b> ｜ 目标岗位：'+(p.target||'未填')+' ｜ 阶段：'+(p.stage||'未填');}
  else{el.innerHTML='<span class="muted">填好姓名 / 目标岗位 / 阶段并点「保存」，画像顶部就会显示这是「谁、面什么、到哪一步」。</span>';}
}
function roundOrder(label){
  const o={'初面':1,'2面':2,'技术面':2,'群面':2,'HR面':3,'终面':4};
  return o[label]!==undefined?o[label]:0;
}
function pfTimeline(){
  const el=document.getElementById('pf-timeline');if(!el)return;
  let arr=[];try{arr=JSON.parse(localStorage.getItem('jh_reviews')||'[]');}catch(e){}
  if(!arr.length){el.innerHTML='<span class="muted">还没有任何模拟 / 复盘记录。去 ⑥ 面试模拟、⑦ 面试复盘 用过之后，这里会自动把每一次「轮次 · 公司 · 岗位」串成你的「面试成长时间线」，并一起算进画像。</span>';return;}
  arr.sort((a,b)=>a.ts-b.ts);
  let h='<b>📈 面试成长时间线（共 '+arr.length+' 次记录）</b><ol style="margin:8px 0 0 18px;padding:0">';
  arr.forEach(r=>{
    const d=new Date(r.ts);const ds=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
    h+='<li>'+ds+' ｜ <b>'+r.round+'</b> ｜ '+(r.kind==='模拟'?'🎤 模拟':'📝 复盘')+' ｜ '+(r.co||'?')+(r.job?(' · '+r.job):'')+(r.self?(' 自评 '+r.self+'/10'):'')+'</li>';
  });
  h+='</ol>';
  const revs=arr.filter(r=>r.kind==='复盘'&&r.self);
  if(revs.length>=2){
    revs.sort((a,b)=>a.ts-b.ts);
    const first=revs[0],last=revs[revs.length-1];
    const of=roundOrder(first.round),ol=roundOrder(last.round);
    if(of&&ol&&ol>of){
      const diff=last.self-first.self;
      h+='<p class="note" style="margin-top:8px">📊 从「'+first.round+'」到「'+last.round+'」，你的面试自评从 <b>'+first.self+'</b> 升到 <b>'+last.self+'</b>（'+(diff>=0?'+':'')+diff+' 分）——越面越稳了 👍</p>';
    }
  }
  el.innerHTML=h;
}
function genProfile(){
  pfShowSignals();pfTimeline();
  const sc=pfScores();
  const order=PF_DIMS.map(d=>({d,score:sc[d.k]})).sort((a,b)=>b.score-a.score);
  drawProfileRadar(document.getElementById('pf-radar'),PF_DIMS.map(d=>sc[d.k]));
  document.getElementById('pf-radar').style.display='block';
  const out=document.getElementById('pf-out');out.style.display='block';
  let h='# 我的求职画像（6 维）\n\n';
  PF_DIMS.forEach((d,i)=>{
    const v=sc[d.k],pct=Math.round(v/10*100);
    const lv=v>=8?'强':v>=6?'中':'弱';
    h+='- '+(i+1)+'. **'+d.label+'**：'+v+'/10（'+pct+'% · '+lv+'）\n';
  });
  const top=order.slice(0,2), low=order.slice(-2).reverse();
  h+='\n## 最强项\n'+top.map(x=>'- '+x.d.label+'（'+x.score+'/10）：'+x.d.hint).join('\n');
  h+='\n\n## 最该提升\n'+low.map(x=>'- '+x.d.label+'（'+x.score+'/10）：'+x.d.hint).join('\n');
  const ch=sc.char,rf=sc.refl,st=sc.stab;
  let trait=(ch>=8?'特质契合度高、容易融入团队':ch>=6?'特质基本匹配、可塑性不错':'特质契合偏弱、需找更合拍的岗位');
  trait+='；'+(rf>=8?'复盘意识强、成长快':rf>=6?'有复盘习惯':'复盘偏少、容易重复踩坑');
  trait+='；'+(st>=8?'方向清晰、稳定性好':st>=6?'方向大致清楚':'方向还模糊、建议先定规划');
  h+='\n\n## 一句话画像\n你是一个「'+trait+'」的求职者。建议把提升重心放在「'+low[0].d.label+'」上。';
  out.textContent=h;
}
function aiProfile(){
  if(!aiReady()){alert('请先点右上角 ⚙️ AI设置，填入你的 DeepSeek Key');return;}
  const sc=pfScores();pfShowSignals();
  const s=pfSignals();
  const lines=PF_DIMS.map((d,i)=>(i+1)+'. '+d.label+'：'+sc[d.k]+'/10').join('\n');
  let rounds=[];try{rounds=JSON.parse(localStorage.getItem('jh_reviews')||'[]');}catch(e){}
  const rs=rounds.map(r=>r.round+'·'+(r.co||'')+(r.job?('·'+r.job):'')+(r.self?('·自评'+r.self):'')).join('；');
  const sig='已收集痕迹：面试复盘'+s.review+'次、JD分析'+s.jd+'次、简历'+(s.resume?'已生成':'未')+'、规划'+(s.plan?'已生成':'未')+'、模拟/复盘时间线 '+rounds.length+' 条（'+rs+'）。';
  const user='【6维自评】\n'+lines+'\n【使用痕迹】'+sig+'\n请结合以上，给我一份求职画像。';
  const sys='你是职业教练。用户会给你 6 维求职能力自评（每项 1-10）和在本页的使用痕迹。请输出中文 Markdown：1) 一句话综合画像定调；2) 最强 2 项 + 简要证据；3) 最该提升 2 项 + 具体可操作提升路径；4) 性格/职业特质推断；5) 下一步 3 条行动建议。语气理性、具体、鼓励，不要空话。';
  const out=document.getElementById('pf-out');out.style.display='block';out.textContent='🤖 深度画像生成中…';
  drawProfileRadar(document.getElementById('pf-radar'),PF_DIMS.map(d=>sc[d.k]));
  document.getElementById('pf-radar').style.display='block';
  callAI(sys,user).then(res=>{
    if(res.err){out.textContent='⚠️ AI 调用失败：'+(res.msg||res.err)+(res.err==='NO_KEY'?'（请先设置 Key）':'');if(res.err==='NET')out.textContent+='\n（可能是网络/CORS 限制）';return;}
    out.textContent=res.text;
  });
}
function pfReset(){
  PF_DIMS.forEach(d=>{const el=document.getElementById('pf-'+d.k);if(el){el.value=6;const v=document.getElementById('pf-'+d.k+'-v');if(v)v.textContent='6';}});
  const c=document.getElementById('pf-radar');if(c)c.style.display='none';
  const o=document.getElementById('pf-out');if(o)o.style.display='none';
}
function drawProfileRadar(canvas,scores){
  if(!canvas)return;const ctx=canvas.getContext('2d');const W=canvas.width,H=canvas.height;
  const cx=W/2,cy=H/2+4,R=145,N=scores.length;
  ctx.clearRect(0,0,W,H);
  ctx.strokeStyle='rgba(120,120,140,.25)';ctx.fillStyle='#333';ctx.font='12px sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
  for(let ring=1;ring<=5;ring++){const rr=R*ring/5;ctx.beginPath();for(let i=0;i<N;i++){const a=-Math.PI/2+i*2*Math.PI/N;const x=cx+rr*Math.cos(a),y=cy+rr*Math.sin(a);i?ctx.lineTo(x,y):ctx.moveTo(x,y);}ctx.closePath();ctx.stroke();}
  for(let i=0;i<N;i++){const a=-Math.PI/2+i*2*Math.PI/N;const x=cx+R*Math.cos(a),y=cy+R*Math.sin(a);ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(x,y);ctx.stroke();const lx=cx+(R+20)*Math.cos(a),ly=cy+(R+16)*Math.sin(a);ctx.fillText(PF_DIMS[i].label,lx,ly);}
  ctx.beginPath();
  for(let i=0;i<N;i++){const a=-Math.PI/2+i*2*Math.PI/N;const v=Math.max(0,Math.min(10,scores[i]))/10;const x=cx+R*v*Math.cos(a),y=cy+R*v*Math.sin(a);i?ctx.lineTo(x,y):ctx.moveTo(x,y);}ctx.closePath();
  ctx.fillStyle='rgba(99,102,241,.25)';ctx.fill();ctx.strokeStyle='rgba(99,102,241,.95)';ctx.lineWidth=2;ctx.stroke();
}
buildPfGrid();pfShowSignals();loadPerson();pfTimeline();

refreshAITag();

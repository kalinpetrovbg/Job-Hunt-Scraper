"use strict";
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
let jobs=[];
const skills=j=>Array.isArray(j.tech_stack)?j.tech_stack:[];
function image(url,alt){try{const u=new URL(url);if(u.protocol!=="https:"||!(u.hostname==="dev.bg"||u.hostname.endsWith(".dev.bg")))return null;const img=el("img");img.referrerPolicy="no-referrer";img.src=u.href;img.alt=alt;img.loading="lazy";img.addEventListener("error",()=>img.remove());return img}catch{return null}}
function age(j){const t=Date.parse(j.posted_at);if(!Number.isFinite(t))return j.posted_label?j.posted_label+" (at collection)":"Date unavailable";const h=Math.max(0,Math.floor((Date.now()-t)/3600000));return h<1?"Less than an hour ago":h<24?h+"h ago":Math.floor(h/24)+"d ago"}

function render(){
 const q=$("search").value.trim().toLowerCase(), mode=$("location").value, company=$("company").value;
 const tech=$("technology").value;
 const rows=jobs.filter(j=>(j.title+" "+j.company).toLowerCase().includes(q)&&(!mode||j.location===mode)&&(!company||j.company===company)&&(!tech||skills(j).some(s=>s.name===tech)));
 if($("sort").value==="new")rows.sort((a,b)=>(Date.parse(b.posted_at)||0)-(Date.parse(a.posted_at)||0));
 $("status").textContent=rows.length+(rows.length===1?" matching listing":" matching listings");
 $("jobs").replaceChildren(...rows.map(j=>{
   const row=el("article",undefined,"job"), main=el("div"), h=el("h3");
   let safe=false;try{const u=new URL(j.url);safe=u.protocol==="https:"&&u.host==="dev.bg"&&u.pathname.startsWith("/company/jobads/")}catch{}
   if(safe){const a=el("a",j.title+" ↗");a.href=j.url;a.target="_blank";a.rel="noopener noreferrer";h.append(a)}else h.textContent=j.title;
   main.dataset.initials=(j.company||"Job").trim().split(/\s+/).slice(0,2).map(w=>w[0]).join("").toUpperCase();const logo=image(j.company_logo,j.company);if(logo){logo.className="company-logo";main.classList.add("has-logo");main.append(logo);logo.addEventListener("error",()=>main.classList.remove("has-logo"))}main.append(h,el("p",[j.company,j.city].filter(Boolean).join(" · ")));const badge=el("span",j.location,"mode");badge.dataset.mode=j.location;const meta=el("div",undefined,"job-meta");meta.append(badge,el("small",age(j),"posted"));row.append(main,meta);if(skills(j).length){const stack=el("div",undefined,"tech-stack");for(const skill of skills(j)){const chip=el("span",undefined,"tech-chip");const icon=image(skill.icon,skill.name);if(icon)chip.append(icon);chip.append(el("span",skill.name));stack.append(chip)}row.append(stack)}return row;
 }));
}
(async()=>{
 try{
  const r=await fetch("jobs.json",{cache:"no-cache"});if(!r.ok)throw Error("Snapshot unavailable");
  const data=await r.json();jobs=data.jobs;
  if(data.mode==="demo"){$("notice").hidden=false;$("notice").textContent="Demo data — fictional listings for portfolio purposes. No live job vacancies are represented."}
  $("updated").textContent=(data.mode==="demo"?"Built ":"Collected ")+new Date(data.generated_at).toLocaleString("en-GB",{dateStyle:"medium",timeStyle:"short"});
  $("total").textContent=jobs.length;$("companies").textContent=new Set(jobs.map(j=>j.company)).size;
  $("remote").textContent=jobs.filter(j=>j.location==="Remote").length;$("hybrid").textContent=jobs.filter(j=>j.location==="Hybrid").length;
  [...new Set(jobs.map(j=>j.company))].sort().forEach(c=>{const o=el("option",c);o.value=c;$("company").append(o)});
  const counts=new Map();for(const job of jobs)for(const name of new Set(skills(job).map(s=>s.name)))counts.set(name,(counts.get(name)||0)+1);
  [...counts.keys()].sort().forEach(name=>{const o=el("option",name);o.value=name;$("technology").append(o)});
  $("tech-stats").replaceChildren(...([...counts].filter(([name])=>name.trim().toLowerCase()!=="english").sort((a,b)=>b[1]-a[1]).slice(0,12).map(([name,count])=>(()=>{const row=el("div",undefined,"radar-row"),label=el("div",undefined,"radar-label"),track=el("div",undefined,"radar-track"),fill=el("div",undefined,"radar-fill");label.append(el("span",name),el("strong",String(count)));fill.style.width=(100*count/Math.max(1,jobs.length))+"%";track.append(fill);row.append(label,track);return row})())));if(![...counts.keys()].some(name=>name.trim().toLowerCase()!=="english"))$("tech-stats").textContent="Technology data not available in this snapshot.";
  ["search","location","company","technology","sort"].forEach(id=>$(id).addEventListener("input",render));render();
 }catch(e){$("status").textContent="Unable to load snapshot. "+e.message}
})();
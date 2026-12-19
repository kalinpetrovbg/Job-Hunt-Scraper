"use strict";
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
let jobs=[];
function render(){
 const q=$("search").value.trim().toLowerCase(), mode=$("location").value, company=$("company").value;
 const rows=jobs.filter(j=>(j.title+" "+j.company).toLowerCase().includes(q)&&(!mode||j.location===mode)&&(!company||j.company===company));
 $("status").textContent=rows.length+(rows.length===1?" matching listing":" matching listings");
 $("jobs").replaceChildren(...rows.map(j=>{
   const row=el("article",undefined,"job"), main=el("div"), h=el("h3");
   let safe=false;try{const u=new URL(j.url);safe=u.protocol==="https:"&&u.host==="dev.bg"&&u.pathname.startsWith("/company/jobads/")}catch{}
   if(safe){const a=el("a",j.title+" ↗");a.href=j.url;a.target="_blank";a.rel="noopener noreferrer";h.append(a)}else h.textContent=j.title;
   main.dataset.initials=(j.company||"Job").trim().split(/\s+/).slice(0,2).map(w=>w[0]).join("").toUpperCase();main.append(h,el("p",[j.company,j.city].filter(Boolean).join(" · ")));const badge=el("span",j.location,"mode");badge.dataset.mode=j.location;row.append(main,badge);return row;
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
  ["search","location","company"].forEach(id=>$(id).addEventListener("input",render));render();
 }catch(e){$("status").textContent="Unable to load snapshot. "+e.message}
})();
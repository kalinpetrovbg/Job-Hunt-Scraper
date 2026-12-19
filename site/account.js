"use strict";
(()=>{
 const $=id=>document.getElementById(id);
 let profile=null,mode="login",busy=false,available=false;
 const message=t=>$("account-message").textContent=t;
 async function api(path,method="GET",data){
  const options={method,credentials:"same-origin",cache:"no-store",headers:{}};
  if(method!=="GET"){
   const csrf=await fetch("/api/csrf",{credentials:"same-origin",cache:"no-store"});
   if(!csrf.ok)throw Error("Session unavailable");
   options.headers={"Content-Type":"application/json","X-CSRFToken":(await csrf.json()).token};
   options.body=JSON.stringify(data||{});
  }
  const response=await fetch("/api/"+path,options);
  if(response.status===401&&path==="profile"&&method==="GET")return null;
  const result=await response.json();
  if(!response.ok)throw Error(result.error||"Request failed");
  return result;
 }
 function view(next){
  mode=next;const p=mode==="profile",r=mode==="register";
  $("account-title").textContent=p?"My profile":r?"Create account":"Log in";
  $("credentials").hidden=p;$("profile-fields").hidden=!p;
  $("account-name").disabled=p;$("account-password").disabled=p;
  $("account-password").autocomplete=r?"new-password":"current-password";
  $("account-submit").textContent=p?"Save profile":r?"Register":"Log in";
  $("account-switch").hidden=p;$("account-switch").textContent=r?"Back to login":"Create account";
  $("account-logout").hidden=!p;
  if(p)$("profile-skills").value=(profile.skills||[]).join(", ");
  $("account-open").title=profile?"My profile":"Log in";
  message("");
 }
 async function run(fn){if(busy)return;busy=true;$("account-submit").disabled=true;try{await fn()}catch(e){message(e.message)}finally{busy=false;$("account-submit").disabled=false}}
 $("account-open").onclick=()=>{view(profile?"profile":"login");$("credentials").hidden=!available||mode==="profile";$("account-submit").hidden=!available;$("account-switch").hidden=!available||mode==="profile";if(!available)message("Accounts will be available when the backend is deployed.");$("account-dialog").showModal()};
 $("settings-open").onclick=()=>$("settings-dialog").showModal();
 $("settings-close").onclick=()=>$("settings-dialog").close();
 const sort=$("default-sort");try{const saved=localStorage.getItem("jobhunt-sort");if(["new","company"].includes(saved))sort.value=saved}catch{}
 $("sort").value=sort.value;
 sort.onchange=()=>{try{localStorage.setItem("jobhunt-sort",sort.value)}catch{}$("sort").value=sort.value;$("sort").dispatchEvent(new Event("input"))};
 $("account-close").onclick=()=>$("account-dialog").close();
 $("account-switch").onclick=()=>view(mode==="register"?"login":"register");
 $("account-logout").onclick=()=>run(async()=>{await api("logout","POST");profile=null;view("login");$("account-dialog").close()});
 $("cv-analyze").onclick=()=>run(async()=>{
  const file=$("cv-file").files[0];
  if(!file||file.size>5*1024*1024)throw Error("Select a PDF or DOCX up to 5 MB.");
  message("Analyzing CV…");
  const csrf=await fetch("/api/csrf",{cache:"no-store"});
  if(!csrf.ok)throw Error("Session unavailable");
  const body=new FormData();body.append("cv",file);
  const response=await fetch("/api/cv",{method:"POST",body,headers:{"X-CSRFToken":(await csrf.json()).token}});
  const result=await response.json();
  if(!response.ok)throw Error(result.error||"CV analysis failed");
  const existing=$("profile-skills").value.split(",").map(s=>s.trim()).filter(Boolean);
  $("profile-skills").value=[...new Set([...existing,...result.skills])].join(", ");
  $("cv-file").value="";message("Review extracted skills and save your profile.");
 });
 $("account-form").onsubmit=e=>{e.preventDefault();run(async()=>{
  if(mode==="profile"){const result=await api("profile","PUT",{skills:$("profile-skills").value.split(",").map(s=>s.trim()).filter(Boolean)});profile.skills=result.skills;message("Profile saved.");return}
  const data={username:$("account-name").value,password:$("account-password").value};
  if(mode==="register"){await api("register","POST",data);view("login");message("Account created. Please log in.");$("account-password").value="";return}
  await api("login","POST",data);$("account-password").value="";profile=await api("profile");if(!profile)throw Error("Session unavailable");view("profile");
 })};
 // Static Pages demo must never collect credentials.
 if(location.hostname.endsWith(".github.io"))return;
 api("profile").then(p=>{available=true;profile=p;view(p?"profile":"login");$("account-open").hidden=false}).catch(()=>{});
})();

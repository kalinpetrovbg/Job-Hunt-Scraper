(function(root){
"use strict";
const aliases={"amazon web services":"aws","postgres":"postgresql","k8s":"kubernetes","js":"javascript","nodejs":"node.js","node js":"node.js","amazon s3":"s3","aws lambda":"lambda","py.test":"pytest"};
function normalize(value){const s=String(value??"").trim().toLowerCase().replace(/\s+/g," ");return aliases[s]||s}
function unique(values){return [...new Set((values||[]).map(normalize).filter(Boolean))]}
function match(profile,requirements){const have=new Set(unique(profile));const need=unique(requirements);const matched=need.filter(s=>have.has(s)),missing=need.filter(s=>!have.has(s));return {score:need.length?Math.round(100*matched.length/need.length):null,matched,missing,total:need.length}}
function gaps(profile,jobs){const have=new Set(unique(profile)),counts=new Map();for(const job of jobs){for(const skill of unique(job)){if(!have.has(skill))counts.set(skill,(counts.get(skill)||0)+1)}}return [...counts].map(([skill,jobs])=>({skill,jobs})).sort((a,b)=>b.jobs-a.jobs||a.skill.localeCompare(b.skill))}
const api={normalize,match,gaps};if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.JobMatch=api;
})(typeof globalThis!=="undefined"?globalThis:this);

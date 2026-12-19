const test=require("node:test");
const assert=require("node:assert/strict");
const {match,gaps}=require("../site/matching.js");
test("aliases and duplicates",()=>assert.deepEqual(match(["AWS","Postgres"],["Amazon Web Services","PostgreSQL","K8s","Kubernetes"]),{score:67,matched:["aws","postgresql"],missing:["kubernetes"],total:3}));
test("unknown requirements",()=>assert.equal(match(["Python"],[]).score,null));
test("gap ranking",()=>assert.deepEqual(gaps(["Python"],[["Python","Docker"],["Docker","AWS"]]),[{skill:"docker",jobs:2},{skill:"aws",jobs:1}]));

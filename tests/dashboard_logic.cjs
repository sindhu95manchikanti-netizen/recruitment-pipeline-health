// DOM-light smoke tests of actual inline dashboard code. Not a visual browser test.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.join(__dirname,'..');
const elements={};
function element(id){return elements[id]??={value:id==='days'?'3':'',innerHTML:'',textContent:'',options:[],add(o){this.options.push(o);},addEventListener(){}};}
const context={window:{},document:{getElementById:element,createElement(){return {click(){}};}},Option:function(t,v){return {text:t,value:v};},console,Blob,URL};
vm.createContext(context);vm.runInContext(fs.readFileSync(path.join(root,'dashboard/data.js'),'utf8'),context);
const html=fs.readFileSync(path.join(root,'dashboard/index.html'),'utf8');
const code=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]).join('\n');vm.runInContext(code,context);
assert.match(element('cards').innerHTML,/2,400/);assert.match(element('cards').innerHTML,/567/);
assert.match(element('scenario').innerHTML,/20\.02/);assert.match(element('scenario').innerHTML,/17\.02/);
element('days').value='0';vm.runInContext('render()',context);assert.match(element('scenario').innerHTML,/0\.00/);
element('dept').value='Engineering';vm.runInContext('render()',context);assert.equal(vm.runInContext('filtered().length',context),600);
element('source').value='S1';vm.runInContext('render()',context);const expected=context.window.PORTFOLIO_DATA.applications.filter(a=>a.source_id==='S1'&&context.window.PORTFOLIO_DATA.vacancies.find(v=>v.vacancy_id===a.vacancy_id).department==='Engineering').length;assert.equal(vm.runInContext('filtered().length',context),expected);
element('dept').value='No such department';vm.runInContext('render()',context);assert.equal(vm.runInContext('filtered().length',context),0);assert.doesNotMatch(element('cards').innerHTML,/NaN|Infinity/);
element('reset').onclick();assert.equal(vm.runInContext('filtered().length',context),2400);assert.equal(element('days').value,3);
assert.match(element('quality').textContent,/34 quarantined/);
console.log('PASS: initial totals, default scenario, zero scenario, department filter, source intersection, empty state, reset and global quality reconciliation. No browser rendering or interaction was performed.');

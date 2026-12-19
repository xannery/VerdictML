const assert=require('node:assert/strict'),code=require('fs').readFileSync('dist/index.html','utf8').split('<script>')[1].split('</script>')[0]
let saved={},el={},window={scrollTo(){}},document={getElementById:id=>el[id]??={value:0,focus(){},insertAdjacentHTML(){}}},stored,localStorage={getItem:k=>saved[k],setItem:(k,v)=>saved[k]=v},confirm=()=>true
eval(code+`
assert.equal(cases.length,15)
for(let j=0;j<3;j++){reset();for(let i of order){show(i);assert(el.app.innerHTML.includes('Наставник'));choose(j);assert.equal(answers[i],j);assert(el.app.innerHTML.includes(cases[i][7]));for(let x=cases[i][10];x<=cases[i][11];x++)assert(!model(i,x).includes('NaN'))}}
reset();for(let i of order){show(i);choose(cases[i][6]);console.log(i,model(i,cases[i][12]))};home();assert.equal(stat()[1],15);console.log(['Как начать?','формула','где ошибка?'].map(intent))`)
eval(code+`assert.equal(stat()[0],15);reset();assert.equal(stat()[0],0)`)
eval(code+`
let [xs,ys]=require('./ml/reference.json')
xs.forEach((v,i)=>assert(Math.abs(predict(v)-ys[i])<1e-10))
console.log('Reference checks:',xs.length)
for(let j=0;j<15;j++){
 let i=recommend();assert(i>=0&&!(i in answers));show(i);choose(0)
}
assert.equal(recommend(),-1)
`)
eval(code+`
reset()
for(const j of [0,1,2,-1]){
 filter=j;home(true)
 assert.equal((el.app.innerHTML.match(/class="card"/g)||[]).length,j<0?15:5)
}
show(0);assert(el.app.innerHTML.includes('class="answers"'))
choose(2);const first=answers[0];choose(1);assert.equal(first,answers[0])
console.log('Filters and first answer OK')
`)

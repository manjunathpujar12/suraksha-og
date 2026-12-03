/* Node's built-in test runner exercises the shipped browser script with
   controlled speech engines. No audio, device or cloud recognition is used. */
const {test} = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname,'../static/voice.js'),'utf8');
function element() {
  const flags = new Set();
  return {dataset:{},value:'',children:[],classList:{
    add:k=>flags.add(k),contains:k=>flags.has(k),toggle:(k,on)=>on?flags.add(k):flags.delete(k)
  },append(...items){this.children.push(...items)},focus(){},remove(){},dispatchEvent(){},
  after(item){this.afterElement=item},closest(){return this}};
}
function device(lang, supported, auto=false) {
  const mic=element(), listen=element(), status=element(), field=element();
  mic.dataset.mic='age';
  field.id='age';
  Object.assign(status.dataset,{heard:'confirm',unavailable:'fallback',speaking:'speaking',listening:'listening'});
  let rec, spoken;
  const listeners={};
  const win={
    speechSynthesis:{getVoices:()=>[{lang:supported?lang+'-IN':'fr-FR'}],cancel(){},speak:u=>{spoken=u;u.onstart()}},
    SpeechSynthesisUtterance:class {constructor(text){this.text=text}},
    addEventListener:(k,f)=>listeners[k]=f
  };
  if(supported) win.SpeechRecognition=class {
    constructor(){rec=this} start(){this.onstart()} abort(){}
  };
  const root=element();root.lang=lang;
  const doc={documentElement:root,body:{dataset:{confirm:'confirm'}},
    querySelector:k=>k==='#voice-state'?status:k==='#budget'?null:k==='[data-autospeak]'&&!auto?null:{innerText:'localized prompt'},
    querySelectorAll:k=>k==='[data-mic]'?[mic]:k==='[data-speak]'?[listen]:[],
    createElement:element,getElementById:()=>field};
  vm.runInNewContext(source,{window:win,document:doc,SpeechSynthesisUtterance:win.SpeechSynthesisUtterance,Event:class{}});
  return {mic,listen,status,field,get rec(){return rec},get spoken(){return spoken}};
}
for (const [lang,words] of [['kn','೩೫'],['hi','३५'],['en','35']]) {
  test(lang+' automatic prompt and replay never start the microphone',()=>{
    const d=device(lang,true,true);
    assert.equal(d.spoken.voice.lang,lang+'-IN');
    assert.equal(d.rec,undefined);
    d.listen.onclick();
    assert.equal(d.rec,undefined);
  });
  test(lang+' input waits for confirmation and normalizes digits',()=>{
    const d=device(lang,true);
    assert.equal(d.rec,undefined);
    d.mic.onclick();
    assert.equal(d.rec.lang,lang+'-IN');
    assert.equal(d.status.textContent,'listening');
    d.rec.onresult({results:[[{transcript:words}]]});
    assert.equal(d.field.value,'35');
  });
  test(lang+' replay uses a language-matched voice',()=>{
    const d=device(lang,true);
    d.listen.onclick(); assert.equal(d.spoken.voice.lang,lang+'-IN');
    d.spoken.onend(); d.listen.onclick(); assert.equal(d.status.textContent,'speaking');
  });
  test(lang+' missing recognition, missing voice and permission denial',()=>{
    const d=device(lang,false);
    d.mic.onclick(); assert.equal(d.status.textContent,'fallback');
    d.listen.onclick(); assert.equal(d.spoken,undefined);
    assert.equal(d.field.value,'');
    const denied=device(lang,true);
    denied.mic.onclick();denied.rec.onerror({error:'not-allowed'});denied.rec.onend();
    assert.equal(denied.status.textContent,'fallback');
  });
}

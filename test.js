const assert=require('node:assert/strict'),fs=require('fs'),vm=require('vm');
const html=fs.readFileSync('app/src/main/assets/remote.html','utf8');
const store={},els={},log=[],timers=new Set();
class Element{
 constructor(data={}){this.dataset=data;this.hidden=false;this.value='';this.disabled=false;this.attrs={};this.style={};this.classList={add(){},remove(){}}}
 appendChild(b){if(b.id)els[b.id]=b}
 insertAdjacentHTML(){}
 setAttribute(k,v){this.attrs[k]=v}
 getAttribute(k){return this.attrs[k]}
 setPointerCapture(){}
 getBoundingClientRect(){return {top:0,height:100}}
}
const el=id=>els[id]??=new Element();
for(const m of html.matchAll(/<[^>]* id="([^"]+)"[^>]*>/g))el(m[1]).hidden=m[0].includes(' hidden');
const keys=[...html.matchAll(/data-key="([^"]+)"/g)].map(x=>new Element({key:x[1]}));
const context={assert,console,log,el,keys,setTimeout,clearTimeout,setInterval:()=>0,PointerEvent:true,
 document:{body:{dataset:{}},hidden:false,getElementById:el,createElement:()=>new Element(),querySelectorAll:q=>q==='[data-key]'?keys:[],addEventListener(){}},
 addEventListener(){},localStorage:{getItem:k=>store[k],setItem:(k,v)=>store[k]=v},
 bt:0,irOK:true,
 AdvikaNative:{
  tap(){},infrared(k){log.push(['ir',k]);return context.irOK},customNec(a,c){log.push(['custom',a,c]);return true},
  bluetoothKey(k){log.push(['bt',k]);return context.bt===5},btStatus(){return context.bt},
  enableBluetooth(){log.push(['enable']);context.bt=3},discoverBluetooth(){log.push(['discover']);context.bt=4},
  reconnectBluetooth(){log.push(['reconnect']);context.bt=4},stopBluetooth(){log.push(['stop']);context.bt=0}
 }
};
context.window=context;
const script=html.split('<script>')[1].split('</script>')[0];
vm.runInNewContext(script+`
(async()=>{
 assert.equal(transport,'ir');assert.equal(saved,null);
 el('setup').onclick();assert(!el('irPanel').hidden);assert.equal(el('profile').value,'2');
 assert(el('confirmIR').hidden);el('confirmIR').onclick();assert.equal(saved,null);
 el('testVol').onclick();assert.equal(log.at(-1).join(','),'ir,2025');assert(!el('confirmIR').hidden);
 el('profile').value='1';el('profile').onchange();assert(el('confirmIR').hidden);
 el('testPower').onclick();assert.equal(log.at(-1).join(','),'ir,1026');el('confirmIR').onclick();assert.equal(saved.profile,1);
 send(23);assert.equal(log.at(-1).join(','),'ir,1023');
 el('setup').onclick();el('profile').value='3';el('profile').onchange();el('addr').value='00 F7';el('cmd26').value='0C';
 let n=log.length;el('testVol').onclick();assert.equal(log.length,n);assert(el('confirmIR').hidden);
 el('testPower').onclick();assert.equal(log.at(-1).join(','),'custom,63232,12');
 el('confirmIR').onclick();assert.equal(saved.profile,3);send(26);assert.equal(log.at(-1).join(','),'custom,63232,12');
 n=log.length;send(24);assert.equal(log.length,n);
 // No native key sent prior to Bluetooth connection.
 el('btMode').onclick();n=log.length;send(25);assert.equal(log.length,n);
 el('enable').onclick();assert.equal(btState,3);assert(!el('discover').disabled);
 el('discover').onclick();assert.equal(log.at(-1)[0],'discover');window.bt=5;btRefresh();
 el('btTest').onclick();assert.equal(log.at(-1).join(','),'bt,25');closeSetup();
 for(const b of keys){b.onclick();assert.equal(log.at(-1).join(','),'bt,'+b.dataset.key)}
 powerAt=-Infinity;n=log.length;power();power();assert.equal(log.length,n+1);assert.equal(log.at(-1).join(','),'bt,26');
 hardwareAt=-Infinity;hardwareVolume(24);assert.equal(log.at(-1).join(','),'bt,24');
 hardwareAt=-Infinity;document.hidden=true;n=log.length;hardwareVolume(25);assert.equal(log.length,n);document.hidden=false;
 const pointerAt=y=>({button:0,pointerId:1,clientY:y});
 n=log.length;slider.onpointerdown(pointerAt(0));assert.equal(log.at(-1).join(','),'bt,24');slider.onpointerup(pointerAt(0));await new Promise(r=>setTimeout(r,240));assert.equal(log.length,n+1);
 n=log.length;keys[0].onpointerdown(pointerAt(0));await new Promise(r=>setTimeout(r,590));keys[0].onpointerup(pointerAt(0));const count=log.length;assert(count>=n+3);await new Promise(r=>setTimeout(r,210));assert.equal(log.length,count);
 el('setup').onclick();el('stop').onclick();assert.equal(btState,0);
 el('irMode').onclick();send(26);assert.equal(log.at(-1).join(','),'custom,63232,12');
 console.log('IR emitter test, profile confirmation and change, custom NEC validation, Bluetooth registration and pairing UI, all keys, hold/release, slider, power debounce, hardware volume, mode persistence passed');
})()`,context).catch(e=>{console.error(e);process.exit(1)});

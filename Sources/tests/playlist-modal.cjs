'use strict';
const assert=require('node:assert/strict');
const vm=require('node:vm');

function template(patched,name) {
  const marker='e.put("'+name+'",';
  const start=patched.indexOf(marker)+marker.length;
  assert.ok(start>=marker.length);
  const end=patched.indexOf('),e.put(',start);
  return vm.runInNewContext(patched.slice(start,end));
}

function controller(patched,settings,items=[],language='en-us') {
  const watches=[];let closed;
  const scope={$on:()=>{},$watchGroup:()=>{},$watch:(name,fn)=>watches.push({name,fn}),$broadcast:()=>{}};
  const angular={copy:x=>structuredClone(x),isString:x=>typeof x==='string',isNumber:x=>typeof x==='number',isArray:Array.isArray};
  const start=patched.indexOf('angular.module("wallpaperbrowserApp").controller("BrowsePlaylistSettingsModalCtrl",');
  const end=patched.indexOf(',window.effectListModalGalleryMode=',start);
  let constructor;
  angular.module=()=>({controller:(name,dependencies)=>{constructor=dependencies.at(-1);}});
  vm.runInNewContext(patched.slice(start,end),{angular});
  assert.equal(typeof constructor,'function');
  const utils={getTransitionOptions:()=>[],getTransitionButtons:()=>[],configureTransitionSlider:()=>({}),
               transitionPoolSelectAll:()=>{},transitionPoolToggle:()=>{}};
  const host=patched.includes('"host","modals","utils","data","$translate",function(t,e,i,n,a,r,o,s,')?[{callDeferred:()=>{}}]:[];
  constructor({when:()=>Promise.resolve()},fn=>fn(),scope,{close:x=>{closed=structuredClone(x);},dismiss:()=>{}},
              ...host,{open:()=>Promise.resolve()},utils,{settings,items,fnPreviewTransition:()=>{}},{use:()=>language});
  const digest=()=>{for(const w of watches){if(typeof w.name==='function'){w.fn(w.name());continue;}let v=scope;for(const key of w.name.split('.'))v=v?.[key];w.fn(v);}};
  digest();
  return {scope,digest,get closed(){return closed;}};
}

module.exports={controller,template};

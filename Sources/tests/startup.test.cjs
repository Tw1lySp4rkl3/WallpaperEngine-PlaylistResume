'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const modal=require('./playlist-modal.cjs');
const {loadManifests,transform}=require('./reference-patcher.cjs');
const read=name=>fs.readFileSync(path.resolve(__dirname,name),'utf8');
const model=read('../ui/startup.js'),panel=read('../ui/startup-dialog.js');
const {resumeStartup, resumeDialog}=new Function(model+panel+';return {resumeStartup,resumeDialog}')();
const items=Array.from({length:12},(_,i)=>({wallpaper:{previewsmall:'preview-'+(i+1)}}));
const settings={mode:'timer',order:'sorted',delay:60,beginfirst:false,playintro:true};
const demo=read('../../docs/PlaylistResume-Test.html');
const head=demo.split('<script>')[1].split('const $=id=>')[0];
const local=new Function(head+';return {classify,dialog,catalog,conclusion,observed}')();

test('seven slider positions, independent skip after an intro, wraparound and short playlists',()=>{
  for(let size=1;size<=12;size++)for(let last=0;last<=size;last++)
    for(let mode=-1;mode<=5;mode++)for(const skip of [false,true]){
      const plan=resumeStartup(mode,skip,last,size);
      const n=Math.max(0,Math.min(mode,size-1));
      const next=mode===-1||mode>0&&skip;
      let target=!last?n+1:next?last%size+1:last;
      if(n===target)target++;
      assert.equal(plan.intro,n);
      assert.equal(plan.target,target);
      assert.deepEqual(plan.list.slice(0,n),Array.from({length:n},(_,i)=>i+1));
      assert.equal(plan.list[n],target);
      if(size>1)assert.equal(plan.list[n+1],target%size+1);
      assert.ok(plan.list.every((v,i)=>v>=1&&v<=size&&(!i||size===1||v!==plan.list[i-1])));
    }
  for(const mode of [null,undefined,'-1',false,-3,6,2.4])assert.equal(resumeStartup(mode,true,8,12).mode,1);
});

test('the offline preview uses the same controller and model',()=>{
  assert.ok(demo.includes(model)&&demo.includes(panel));
  assert.match(demo,/min="-1" max="5"/);
  const d=local.dialog;
  d.pick('-1');assert.deepEqual(d.frames.map(x=>x.number),[9,10,11,12]);
  d.follow(false);assert.equal(d.mode,0);assert.equal(d.frames[0].number,8);
  d.follow(true);assert.equal(d.mode,-1);
  d.pick(3);assert.equal(d.frames[3].number,9);
  d.follow(false);d.pick(5);
  assert.deepEqual(d.frames.map(x=>x.number),[1,2,3,4,5,8,9]);
});

test('diagnostic report requires the whole observed set and correct file lengths',()=>{
  assert.deepEqual(local.observed,JSON.parse(read('../patches/observed.json')));
  const result={};
  for(const item of local.observed.files){
    const key=path.basename(item.filename),def=local.catalog[key];
    assert.equal(local.classify(item.sha256,item.size-1,def),'unknown');
    result[key]={state:local.classify(item.sha256,item.size,def)};
    assert.equal(result[key].state,'observed');
  }
  assert.match(local.conclusion(result),/2\.9\.0\.50/);
  result['playlistresume32.dll']={state:'patch'};
  result['playlistresume64.dll']={state:'patch'};
  assert.match(local.conclusion(result),/beiden DLLs/);
  result['scripts.js']={state:'original'};
  assert.match(local.conclusion(result),/Unterschiedliche/);
});

test('file comparison separates the two 2.9 UI revisions and the private test output',
  {skip:!process.env.WE_TEST_CATALOG},()=>{
    const recipes=loadManifests(process.env.WE_TEST_CATALOG);
    if(!['2.9.50','2.9.74'].includes(recipes[0].version))return;
    const result={};
    for(const f of recipes.slice(0,3)){
      const key=path.basename(f.filename).toLowerCase();
      result[key]={state:local.classify(f.original_sha256,f.original_size,local.catalog[key])};
    }
    assert.match(local.conclusion(result),/passen zum (Testinstaller|Installer)/);
    if(recipes[0].version==='2.9.74'){
      result['scripts.js']={state:'test'};
      assert.match(local.conclusion(result),/Button.*nicht geladen/);
    }
    result['scripts.js']={state:'observed'};
    assert.match(local.conclusion(result),/weicht/);
    for(const f of recipes){
      const key=path.basename(f.filename).toLowerCase();
      result[key]={state:local.classify(f.patched_sha256,f.patched_size,local.catalog[key])};
    }
    assert.match(local.conclusion(result),/Alle fünf Dateien passen/);
  });

test('example selection is private, Cancel reverts and empty or unsupported lists cannot be enabled',()=>{
  for(const [options,list] of [[{order:'random'},items],[{mode:'logon'},items],[{},[]]]){
    const scope={settings:{...settings,...options}};
    resumeDialog(scope,list,'de-de');
    const d=scope.resume;
    d.open();d.pick(4);d.move(1);d.apply(true);
    assert.deepEqual(scope.settings,{...settings,...options});
    d.cancel();d.open();assert.equal(d.mode,1);
    assert.equal(d.label.title,'Nach dem Neustart');
  }
});

test('generated preview recipes apply and restore byte-for-byte, and the settings modal saves the slider',
  {skip:!process.env.WE_TEST_CATALOG},async()=>{
    for(const recipe of loadManifests(process.env.WE_TEST_CATALOG)){
      const original=recipe.kind==='new'?null:fs.readFileSync(path.resolve(process.env.WE_ORIGINALS||'upload',path.basename(recipe.filename)));
      const output=transform(original,recipe,'apply');
      assert.deepEqual(transform(output,recipe,'restore'),original);
      if(recipe.kind!=='text')continue;
      const script=output.toString('utf8');
      new vm.Script(script);
      const html=modal.template(script,'views/modals/browseplaylistsettingsmodal.html');
      assert.ok(html.includes(read('../ui/startup-dialog.html')));
      assert.doesNotMatch(html,/inputRememberPosition/);
      const c=modal.controller(script,settings,items,'de-de');
      const d=c.scope.resume;
      assert.equal(d.label.title,'Nach dem Neustart');
      d.open();d.pick(-1);assert.equal(d.frames[0].thumb,'preview-9');
      d.move(1);d.cancel();assert.equal(c.scope.settings.rememberposition,false);
      d.open();d.pick(-1);d.apply(true);c.digest();c.scope.ok();await Promise.resolve();
      assert.equal(c.closed.rememberposition,true);
      assert.equal(c.closed.beginfirst,true);
      assert.equal(c.closed.playintro,false);
      assert.equal(c.closed.resumestart,-1);
      assert.equal(c.closed.resumenext,false);
      assert.equal('resumeposition' in c.closed,false);
      assert.equal('last' in c.closed,false);
      const reopened=modal.controller(script,c.closed,items);
      const panel=reopened.scope.resume;
      panel.open();assert.equal(panel.mode,-1);assert.equal(panel.frames[0].number,9);
      assert.equal(panel.label.title,recipe.version==='2.9.74'?'Nach dem Neustart':'After restarting');
      panel.pick(5);panel.follow(true);panel.apply(true);
      assert.equal(reopened.scope.settings.resumenext,true);
      panel.open();panel.apply(false);assert.equal(reopened.scope.settings.rememberposition,false);
    }
  });

test('installed button and dialog follow the installer language, independent of Wallpaper Engine',
  {skip:!process.env.WE_TEST_CATALOG},()=>{
    const bundle=JSON.parse(fs.readFileSync(path.join(process.env.WE_TEST_CATALOG,'patches.json'),'utf8'));
    if(bundle.engine_version!=='2.9.74')return;
    const locales=JSON.parse(read('../ui/locales.json'));
    const original=fs.readFileSync(path.join(process.env.WE_ORIGINALS,'scripts.js'));
    assert.deepEqual(Object.keys(bundle.ui_languages).sort(),['de','en','ja','pl','ru','zh']);
    for(const [language,recipe] of Object.entries(bundle.ui_languages)){
      const buffer=transform(original,recipe,'apply');
      assert.deepEqual(transform(buffer,recipe,'restore'),original);
      const script=buffer.toString('utf8');
      new vm.Script(script);
      assert.equal(local.classify(recipe.patched_sha256,buffer.length,local.catalog['scripts.js']),'test74');
      for(const host of ['de-de','en-us','ru-ru']){
        const c=modal.controller(script,settings,items,host);
        const d=c.scope.resume;
        assert.deepEqual({...d.label},locales[language]);
        d.open();d.pick(-1);assert.equal(d.frames[0].number,9);
        d.apply(true);assert.equal(c.scope.settings.resumestart,-1);
      }
    }
  });

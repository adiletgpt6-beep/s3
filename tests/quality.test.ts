import {test} from 'node:test';
import assert from 'node:assert/strict';
import {autoTier,deviceTier,linkMbps,networkCap,prefersNativeVideo,type Env} from '../app/quality.ts';

const strongAndroid:Env={reducedMotion:false,cores:8,memory:8,dpr:2.75};
const strongIphone:Env={reducedMotion:false,cores:6,ios:true,dpr:3,screenMin:393};
const midPhone:Env={reducedMotion:false,cores:8,memory:4,dpr:2};
const weakPhone:Env={reducedMotion:false,cores:4,memory:2,dpr:1.5};

test('device tiers follow S1',()=>{
 assert.equal(deviceTier(strongAndroid),'ultra');
 assert.equal(deviceTier(strongIphone),'ultra');
 assert.equal(deviceTier({...strongIphone,screenMin:375}),'medium');
 assert.equal(deviceTier(midPhone),'medium');
 assert.equal(deviceTier(weakPhone),'lite');
 assert.equal(deviceTier({reducedMotion:false,cores:2}),'lite');
 assert.equal(deviceTier({...strongAndroid,reducedMotion:true}),'lite');
});

test('network caps follow S2',()=>{
 assert.equal(networkCap({reducedMotion:false,effectiveType:'4g',downlink:10}),'ultra');
 assert.equal(networkCap({reducedMotion:false,effectiveType:'3g'}),'lite');
 assert.equal(networkCap({reducedMotion:false,effectiveType:'4g',downlink:1.2}),'lite');
 assert.equal(networkCap({reducedMotion:false,effectiveType:'2g'}),'lite');
 assert.equal(networkCap({reducedMotion:false,saveData:true}),'lite');
 assert.equal(networkCap({reducedMotion:false,measuredMbps:1.5}),'medium');
 assert.equal(networkCap({reducedMotion:false,measuredMbps:0.6}),'lite');
 assert.equal(networkCap({reducedMotion:false,measuredMbps:3}),'medium');
 assert.equal(networkCap({reducedMotion:false,measuredMbps:6}),'ultra');
});

test('final tier is the lower of phone and network',()=>{
 assert.equal(autoTier({...strongAndroid,effectiveType:'4g',downlink:10}),'ultra');
 assert.equal(autoTier({...strongAndroid,effectiveType:'3g'}),'lite');
 assert.equal(autoTier({...strongIphone,measuredMbps:1.6}),'medium');
 assert.equal(autoTier({...strongIphone,measuredMbps:0.5}),'lite');
 assert.equal(autoTier({...midPhone,effectiveType:'4g',downlink:20}),'medium');
 assert.equal(autoTier({...weakPhone,effectiveType:'4g',downlink:20}),'lite');
 assert.equal(autoTier({...midPhone,effectiveType:'2g'}),'lite');
});

test('WebKit detection for native video',()=>{
 assert.equal(prefersNativeVideo('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/131 Mobile/15E148 Safari/604.1'),true);
 assert.equal(prefersNativeVideo('Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Mobile Safari/537.36'),false);
});

test('link speed counts parallel downloads once and skips gaps',()=>{
 // 2 x 100 KB in parallel over 400 ms, then 100 KB over 200 ms after a 1 s gap → 300 KB in 600 ms = 4 Mbit/s.
 const mbps=linkMbps([{bytes:100000,start:0,end:400},{bytes:100000,start:100,end:400},{bytes:100000,start:1400,end:1600}]);
 assert.equal(mbps,4);
 assert.equal(linkMbps([{bytes:20000,start:0,end:100}]),undefined);
});

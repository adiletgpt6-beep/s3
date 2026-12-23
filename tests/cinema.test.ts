import {test} from 'node:test';
import assert from 'node:assert/strict';
import {untilBeat} from '../app/cinema.ts';

const song={first:2.1,bar:2.409},length=25.288;
/** How far the moment is from the nearest strong beat of the song, which plays in a loop. */
const miss=(at:number)=>{const t=at%length,k=Math.round((t-song.first)/song.bar);return Math.abs(t-song.first-Math.max(0,k)*song.bar)};

test('a cut of the film falls on a strong beat, never earlier than asked',()=>{
 for(let at=0;at<length;at+=.37)for(let least=0;least<9;least+=.41){
  const wait=untilBeat(song,at,length,least);
  assert.ok(wait>=least-1e-6,`${at} ${least} ${wait}`);
  assert.ok(wait-least<song.bar*1.55,`${at} ${least} waits ${wait-least}`);
  assert.ok(miss(at+wait)<.01,`${at} ${least} ${miss(at+wait)}`);
 }
});
test('half a bar shortens the wait; without a known song nothing waits',()=>{
 assert.ok(Math.abs(untilBeat(song,2.2,length,1,.5)-(song.bar/2-.1))<1e-6);
 assert.equal(untilBeat(null,5,length,1.7),1.7);
});

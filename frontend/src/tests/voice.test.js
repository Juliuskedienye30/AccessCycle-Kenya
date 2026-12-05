import {describe,it,expect} from 'vitest';
import {matchCommand} from '../hooks/voiceCommands.js';
describe('matchCommand',()=>{
 it.each([['open jobs','/app/work'],['take me to my lessons','/app/learn'],['go to profile','/app/profile'],['open my CV','/app/cv'],['interview practice','/app/interview'],['nyumbani','/app'],['fungua kazi','/app/work'],['jifunze','/app/learn'],['biashara','/app/grow']])('%s opens %s',(text,to)=>{expect(matchCommand(text)).toMatchObject({type:'go',to})});
 it('maps actions',()=>{
  expect(matchCommand('read this page')).toMatchObject({name:'read'});expect(matchCommand('please stop')).toMatchObject({name:'stop'});
  expect(matchCommand('make the text bigger')).toMatchObject({name:'larger'});expect(matchCommand('high contrast')).toMatchObject({name:'contrast'});
  expect(matchCommand('go back')).toMatchObject({type:'back'});
 });
 it('returns null for things it does not understand',()=>{expect(matchCommand('what is the weather')).toBeNull();expect(matchCommand('')).toBeNull()});
});

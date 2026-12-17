import React from 'react';
import {render,screen,fireEvent} from '@testing-library/react';
import {MemoryRouter,Routes,Route} from 'react-router-dom';
import {describe,it,expect,beforeEach} from 'vitest';
import {Ctx} from '../context/AuthContext.jsx';
import Landing from '../pages/public/Landing.jsx';
const show=(me=null)=>render(<MemoryRouter><Ctx.Provider value={{me}}><Routes><Route path="/" element={<Landing/>}/><Route path="/register" element={<p>register page</p>}/><Route path="/app" element={<p>app page</p>}/></Routes></Ctx.Provider></MemoryRouter>);
describe('Landing page',()=>{
 beforeEach(()=>sessionStorage.clear());
 it('has one h1 and a section for each promise',()=>{show();expect(screen.getAllByRole('heading',{level:1})).toHaveLength(1);['Works the way you do','How it works','You stay in control'].forEach(t=>expect(screen.getByText(t)).toBeTruthy())});
 it('does not show the screenshot showcase',()=>{show();expect(screen.queryByRole('heading',{name:'See it in action'})).toBeNull()});
 it('uses the original photos for the hero and all three outcomes',()=>{
  show();
  expect(screen.getByRole('img',{name:/teenage boy using sign language/}).getAttribute('src')).toBe('/images/landing-sign-language-learning.webp');
  expect(screen.getByRole('img',{name:/facilitator helps three learners/}).getAttribute('src')).toBe('/images/learn-workshop.webp');
  expect(screen.getByRole('img',{name:/wheelchair user working/}).getAttribute('src')).toBe('/images/work-disability-support.jpg');
  expect(screen.getByRole('img',{name:/woman planning work/}).getAttribute('src')).toBe('/images/grow-small-business.jpg');
 });
 it('example chips fill the goal box',()=>{show();fireEvent.click(screen.getByText('I need a remote job'));expect(screen.getByLabelText('What do you want to achieve?').value).toBe('I need a remote job')});
 it('carries the typed goal to registration',()=>{show();fireEvent.change(screen.getByLabelText('What do you want to achieve?'),{target:{value:'Help me start a business'}});fireEvent.click(screen.getByText('Start free'));expect(sessionStorage.getItem('inua_goal')).toBe('Help me start a business');expect(screen.getByText('register page')).toBeTruthy()});
 it('signed-in visitors continue to the app',()=>{show({role:'individual'});fireEvent.click(screen.getByText('Continue'));expect(screen.getByText('app page')).toBeTruthy()});
 it('is honest that sign language is not available',()=>{show();expect(screen.getByText(/does not translate sign language yet/)).toBeTruthy()});
});

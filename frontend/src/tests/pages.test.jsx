import React from 'react';
import {render,screen,fireEvent} from '@testing-library/react';
import {MemoryRouter} from 'react-router-dom';
import {describe,it,expect,vi,beforeEach} from 'vitest';
import {Ctx} from '../context/AuthContext.jsx';
import Frame from '../layouts/Frame.jsx';
import CandidateCard from '../components/employer/CandidateCard.jsx';
import Assist from '../components/Assist.jsx';
import Home from '../pages/individual/Home.jsx';
import * as client from '../api/client.js';
const applicant={application_id:1,job:'Shop Helper',candidate:'Amina',skills:['Data entry'],match:'1/2',gap:['Communication'],status:'submitted',note:null,contact:null};
describe('Frame',()=>{
 it('renders the same links in the sidebar and the mobile bottom navigation',()=>{
  render(<MemoryRouter><Ctx.Provider value={{logout:()=>{}}}><Frame links={[{to:'/app',label:'Home',end:true},{to:'/app/work',label:'Work'}]}><p>content</p></Frame></Ctx.Provider></MemoryRouter>);
  expect(screen.getAllByText('Work')).toHaveLength(2);expect(screen.getByLabelText('Main')).toBeTruthy();expect(screen.getByLabelText('Quick')).toBeTruthy();
 });
});
describe('CandidateCard',()=>{
 beforeEach(()=>vi.restoreAllMocks());
 it('does not decline without a reason and never calls the API',()=>{
  const spy=vi.spyOn(client,'api').mockResolvedValue({ok:true});
  render(<CandidateCard applicant={applicant}/>);
  fireEvent.change(screen.getByLabelText('Status'),{target:{value:'declined'}});
  fireEvent.click(screen.getByText('Save status'));
  expect(screen.getByText(/give a short reason/)).toBeTruthy();expect(spy).not.toHaveBeenCalled();
 });
 it('hides contact details until shortlisted',()=>{render(<CandidateCard applicant={applicant}/>);expect(screen.queryByText(/Contact:/)).toBeNull()});
});
describe('Assist',()=>{
 it('asks INUA to summarize the current study notes',async()=>{
  const spy=vi.spyOn(client,'api').mockResolvedValue({text:'- **Key idea**\n  - Supporting detail'});
  render(<Assist text="Study notes" />);
  fireEvent.click(screen.getByRole('button',{name:'Summarize'}));
  const heading=await screen.findByText('Key idea');
  expect(heading.tagName).toBe('STRONG');
  expect(screen.getByRole('list').querySelectorAll('li')).toHaveLength(2);
  expect(screen.queryByText(/\*\*/)).toBeNull();
  expect(spy).toHaveBeenCalledWith('/api/ai/assist',{method:'POST',body:{action:'summarize',text:'Study notes'}});
 });
});
describe('Home goal handoff',()=>{
 beforeEach(()=>{sessionStorage.clear();vi.restoreAllMocks()});
 it('loads the goal saved on the landing page and consumes it',async()=>{
  sessionStorage.setItem('inua_goal','Help me start a business');
  vi.spyOn(client,'api').mockResolvedValue({courses:[]});
  render(<MemoryRouter><Ctx.Provider value={{me:{prefs:{},skills:[]}}}><Home/></Ctx.Provider></MemoryRouter>);
  expect(screen.getByLabelText('Tell INUA what you need').value).toBe('Help me start a business');
  expect(sessionStorage.getItem('inua_goal')).toBeNull();
  await screen.findByText(/Nothing in progress yet/);
 });
});

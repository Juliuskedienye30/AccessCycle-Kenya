import React from 'react';import {render,screen,fireEvent,within} from '@testing-library/react';import {MemoryRouter} from 'react-router-dom';
import {describe,it,expect} from 'vitest';import Pub from '../layouts/PublicLayout.jsx';import {Ctx} from '../context/AuthContext.jsx';import {fmtDate} from '../api/client.js';
const wrap=(me)=>render(<MemoryRouter><Ctx.Provider value={{me}}><Pub><main>x</main></Pub></Ctx.Provider></MemoryRouter>);
describe('public layout',()=>{
 it('shows sign in and get started when signed out',()=>{wrap(null);expect(screen.getAllByText('Get started').length).toBeGreaterThan(0);expect(screen.getAllByText('Sign in').length).toBeGreaterThan(0)});
 it('shows Open INUA when signed in',()=>{wrap({role:'individual'});expect(screen.getByText('Open INUA')).toBeTruthy()});
 it('menu toggles aria-expanded',()=>{wrap(null);const b=screen.getByRole('button',{name:'Menu'});expect(b.getAttribute('aria-expanded')).toBe('false');fireEvent.click(b);expect(b.getAttribute('aria-expanded')).toBe('true')});
 it('closes the menu on Escape and restores focus',()=>{wrap(null);const b=screen.getByRole('button',{name:'Menu'});fireEvent.click(b);fireEvent.keyDown(window,{key:'Escape'});expect(b.getAttribute('aria-expanded')).toBe('false');expect(document.activeElement).toBe(b)});
 it('closes the menu after navigation',()=>{wrap(null);const b=screen.getByRole('button',{name:'Menu'});fireEvent.click(b);fireEvent.click(within(screen.getByRole('navigation',{name:'Main'})).getByRole('link',{name:'How it works'}));expect(b.getAttribute('aria-expanded')).toBe('false')});
 it('footer states sign language is unavailable',()=>{wrap(null);expect(screen.getByText(/Sign-language translation is not available/)).toBeTruthy()});
});
describe('dates',()=>{it('formats readable dates',()=>{expect(fmtDate('2027-01-31')).toMatch(/2027/);expect(fmtDate('2027-01-31')).not.toBe('2027-01-31')})});

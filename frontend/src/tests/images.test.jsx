import React from 'react';
import fs from 'node:fs';
import path from 'node:path';
import {render,screen,fireEvent} from '@testing-library/react';
import {describe,it,expect} from 'vitest';
import Picture from '../components/Picture.jsx';
import {IMAGES} from '../images.js';
const publicFile=(src)=>path.join(__dirname,'..','..','public',src);
describe('picture slots',()=>{
 it('every enabled slot and brand asset points at a file that exists',()=>{
  const missing=[...Object.values(IMAGES).filter(i=>i.enabled).map(i=>i.src),'/images/logo.svg','/images/favicon.svg','/images/og-image.png','/images/icon-192.png','/images/icon-512.png','/images/apple-touch-icon.png'].filter(src=>!fs.existsSync(publicFile(src)));
  expect(missing).toEqual([]);
 });
 it('photo slots stay hidden until switched on and given real alt text',()=>{
  expect(IMAGES.community.enabled).toBe(false);expect(IMAGES.welcome.enabled).toBe(false);
 });
});
describe('Picture',()=>{
 it('renders an enabled photo with informative alt text and lazy loading by default',()=>{const {container}=render(<Picture slot="learn"/>);const img=container.querySelector('img');expect(img.getAttribute('alt')).toMatch(/facilitator helps three learners/);expect(img.getAttribute('loading')).toBe('lazy')});
 it('allows the hero photo to load eagerly',()=>{const {container}=render(<Picture slot="hero" loading="eager"/>);expect(container.querySelector('img').getAttribute('loading')).toBe('eager')});
 it('renders nothing for a disabled slot',()=>{const {container}=render(<Picture slot="community"/>);expect(container.querySelector('img')).toBeNull()});
 it('disappears instead of showing a broken image when the file fails to load',()=>{const {container}=render(<Picture slot="work"/>);fireEvent.error(container.querySelector('img'));expect(container.querySelector('img')).toBeNull()});
});

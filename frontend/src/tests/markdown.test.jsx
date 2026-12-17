import React from 'react';
import {render,screen} from '@testing-library/react';
import {describe,it,expect} from 'vitest';
import Markdown from '../components/Markdown.jsx';
describe('Markdown',()=>{
 it('renders headings, lists and bold text',()=>{
  const {container}=render(<Markdown source={'## Part one\nSome **bold** words.\n\n- first\n- second\n\n1. one\n2. two'}/>);
  expect(screen.getByText('Part one').tagName).toBe('H2');expect(screen.getByText('bold').tagName).toBe('STRONG');
  expect(container.querySelectorAll('ul li')).toHaveLength(2);expect(container.querySelectorAll('ol li')).toHaveLength(2);
 });
 it('never renders raw HTML from notes',()=>{
  const {container}=render(<Markdown source={'<img src=x onerror=alert(1)> and <b>tags</b>'}/>);
  expect(container.querySelector('img')).toBeNull();expect(container.querySelector('b')).toBeNull();expect(container.textContent).toContain('<img src=x');
 });
});

import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { Ctx } from '../context/AuthContext.jsx';
import Landing from '../pages/public/Landing.jsx';
import Auth from '../pages/public/AuthPage.jsx';

function show(me = null) {
  return render(
    <MemoryRouter>
      <Ctx.Provider value={{ me }}>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/register" element={<p>register page</p>} />
          <Route path="/app" element={<p>app page</p>} />
        </Routes>
      </Ctx.Provider>
    </MemoryRouter>,
  );
}

describe('Landing page', () => {
  beforeEach(() => {
    sessionStorage.clear();
    window.history.replaceState({}, '', '/');
  });

  it('has a single main heading and sections describing the product', () => {
    show();
    expect(screen.getAllByRole('heading', { level: 1 })).toHaveLength(1);
    ['Works the way you do', 'How it works', 'You stay in control'].forEach((text) => {
      expect(screen.getByText(text)).toBeTruthy();
    });
  });

  it('shows the sign-language learning photo with descriptive alt text', () => {
    show();
    expect(screen.getByRole('img', { name: 'A teenage boy using sign language while learning online from home.' }).getAttribute('src'))
      .toBe('/images/landing-sign-language-learning.webp');
  });

  it('does not cover the hero photo with the mock conversation', () => {
    show();
    expect(screen.queryByText('I need a remote job.')).toBeNull();
    expect(screen.queryByText('Example of how INUA responds.')).toBeNull();
  });

  it('uses distinct local photos for the Learn, Work and Grow cards', () => {
    show();
    const images = screen.getAllByRole('img');
    expect(images.map((image) => image.getAttribute('src'))).toEqual([
      '/images/landing-sign-language-learning.webp',
      '/images/learn-workshop.webp',
      '/images/work-disability-support.jpg',
      '/images/grow-small-business.jpg',
    ]);
    images.slice(1).forEach((image) => expect(image.getAttribute('alt')).toBeTruthy());
  });

  it('example chips fill the goal input', () => {
    show();
    fireEvent.click(screen.getByText('I need a remote job'));
    expect(screen.getByLabelText('What do you want to achieve?').value).toBe('I need a remote job');
  });

  it('carries the typed goal to registration', () => {
    show();
    fireEvent.change(screen.getByLabelText('What do you want to achieve?'), { target: { value: 'Help me start a business' } });
    fireEvent.click(screen.getByText('Start free'));
    expect(sessionStorage.getItem('inua_goal')).toBe('Help me start a business');
    expect(screen.getByText('register page')).toBeTruthy();
  });

  it('sends signed-in visitors to the app', () => {
    show({ role: 'individual' });
    fireEvent.click(screen.getByText('Continue'));
    expect(screen.getByText('app page')).toBeTruthy();
  });

  it('is honest about sign-language translation being unavailable', () => {
    show();
    expect(screen.getByText(/does not translate sign language yet/)).toBeTruthy();
  });

  it('preselects employer registration from the hiring link', () => {
    window.history.replaceState({}, '', '/register?role=employer');
    render(
      <MemoryRouter initialEntries={['/register?role=employer']}>
        <Ctx.Provider value={{ me: null, reload: vi.fn() }}>
          <Auth mode="register" />
        </Ctx.Provider>
      </MemoryRouter>,
    );
    expect(screen.getByLabelText('I am').value).toBe('employer');
  });
});

import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import Certificate from '../pages/individual/Certificate.jsx';
import * as client from '../api/client.js';

const cert = {
  code: 'verify-code',
  name: 'Amina',
  module_number: 1,
  module: 'Computer Basics',
  course: 'Computer Basics',
  score: 90,
  date: '2026-12-16',
};

function renderCertificate() {
  vi.spyOn(client, 'api').mockResolvedValue(cert);
  return render(
    <MemoryRouter initialEntries={['/app/certificate/1']}>
      <Routes>
        <Route path="/app/certificate/:mid" element={<Certificate />} />
      </Routes>
    </MemoryRouter>,
  );
}

afterEach(() => {
  vi.restoreAllMocks();
  delete document.execCommand;
});

describe('certificate actions', () => {
  it('copies the verification link and confirms success when Clipboard API is unavailable', async () => {
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined });
    Object.defineProperty(document, 'execCommand', { configurable: true, value: vi.fn(() => true) });
    renderCertificate();

    fireEvent.click(await screen.findByRole('button', { name: 'Copy verification link' }));

    expect((await screen.findByRole('status')).textContent).toContain('Verification link copied.');
    expect(document.execCommand).toHaveBeenCalledWith('copy');
  });

  it('tells the user when copying is unavailable', async () => {
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined });
    Object.defineProperty(document, 'execCommand', { configurable: true, value: vi.fn(() => false) });
    renderCertificate();

    fireEvent.click(await screen.findByRole('button', { name: 'Copy verification link' }));

    expect((await screen.findByRole('status')).textContent).toContain('Could not copy the link.');
  });
});

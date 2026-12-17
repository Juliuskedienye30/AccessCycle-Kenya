import React from 'react';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import CV from '../pages/individual/CV.jsx';
import * as client from '../api/client.js';

afterEach(() => vi.restoreAllMocks());

describe('CV name', () => {
  it('uses the profile name without asking for it again', async () => {
    vi.spyOn(client, 'api').mockResolvedValue({
      sections: {
        name: 'Amina',
        role: null,
        experience: null,
        education: null,
        projects: null,
        certifications: null,
        skills: [],
      },
      missing: ['role', 'experience', 'education', 'skills'],
      note: 'Only information you provided is used.',
    });

    render(<MemoryRouter><CV /></MemoryRouter>);

    expect(await screen.findByRole('heading', { name: 'Amina' })).toBeTruthy();
    expect(screen.queryByText('What name should the CV show?')).toBeNull();
  });
});

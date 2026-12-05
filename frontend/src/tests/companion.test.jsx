import React from 'react';
import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { Ctx } from '../context/AuthContext.jsx';
import Companion from '../components/Companion.jsx';
import * as client from '../api/client.js';
import * as speech from '../hooks/useSpeech.js';

function renderCompanion() {
  return render(
    <MemoryRouter>
      <Ctx.Provider value={{ me: { email: 'person@example.org', prefs: {} } }}>
        <Companion />
      </Ctx.Provider>
    </MemoryRouter>,
  );
}

describe('Companion conversation history', () => {
  beforeEach(() => {
    vi.useRealTimers();
    window.localStorage.clear();
    vi.restoreAllMocks();
  });

  it('keeps conversations separate and groups saved chats by date', async () => {
    vi.spyOn(client, 'api').mockResolvedValue({
      message: 'Here are some remote jobs.',
      next: null,
      tools_used: [],
    });

    const firstRender = renderCompanion();
    fireEvent.click(screen.getByRole('button', { name: /Ask INUA/ }));
    fireEvent.click(screen.getByRole('button', { name: 'I need a remote job' }));
    await screen.findByText('Here are some remote jobs.');

    fireEvent.click(screen.getByRole('button', { name: '+ New chat' }));
    const messages = screen.getByLabelText('Chat messages');
    expect(within(messages).queryByText('I need a remote job')).toBeNull();
    expect(screen.getByRole('region', { name: 'Today' })).toBeTruthy();

    fireEvent.click(within(screen.getByRole('navigation', { name: 'Saved chats' }))
      .getByRole('button', { name: /I need a remote job/ }));
    expect(within(screen.getByLabelText('Chat messages')).getByText('Here are some remote jobs.')).toBeTruthy();

    firstRender.unmount();
    renderCompanion();
    fireEvent.click(screen.getByRole('button', { name: /Ask INUA/ }));
    fireEvent.click(screen.getByRole('button', { name: '+ New chat' }));
    await waitFor(() => {
      expect(within(screen.getByLabelText('Chat messages')).queryByText('Here are some remote jobs.')).toBeNull();
    });
  });

  it('renders assistant emphasis and numbered steps as formatted content', async () => {
    vi.spyOn(client, 'api').mockResolvedValue({
      message: '**Hatua za Kifupi**\n\n1. **Chagua kitendo** unachotaka kufanya.\n2. Chagua hatua inayofuata.',
      next: null,
      tools_used: [],
    });

    renderCompanion();
    fireEvent.click(screen.getByRole('button', { name: /Ask INUA/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Explain in Kiswahili' }));

    const messages = within(screen.getByLabelText('Chat messages'));
    const heading = await messages.findByText('Hatua za Kifupi');
    const emphasizedStep = messages.getByText('Chagua kitendo');
    expect(heading.tagName).toBe('STRONG');
    expect(emphasizedStep.tagName).toBe('STRONG');
    expect(emphasizedStep.closest('li')).not.toBeNull();
    expect(messages.getByRole('list').tagName).toBe('OL');
    expect(messages.getByText(/Hatua za Kifupi/).textContent).not.toContain('**');
  });

  it('reads replies after hovering or focusing, and cancels speech for a brief hover', async () => {
    vi.spyOn(client, 'api').mockResolvedValue({
      message: 'A helpful answer.',
      next: null,
      tools_used: [],
    });
    const speak = vi.spyOn(speech, 'speak').mockImplementation(() => {});

    renderCompanion();
    fireEvent.click(screen.getByRole('button', { name: /Ask INUA/ }));
    fireEvent.click(screen.getByRole('button', { name: 'I need a remote job' }));
    await screen.findByText('A helpful answer.');
    const reply = screen.getByText('A helpful answer.').closest('article');

    vi.useFakeTimers();
    fireEvent.mouseEnter(reply);
    act(() => vi.advanceTimersByTime(600));
    fireEvent.mouseLeave(reply);
    act(() => vi.advanceTimersByTime(200));
    expect(speak).not.toHaveBeenCalled();

    fireEvent.mouseEnter(reply);
    act(() => vi.advanceTimersByTime(700));
    expect(speak).toHaveBeenCalledWith('A helpful answer.', undefined);

    fireEvent.focus(reply);
    expect(speak).toHaveBeenCalledTimes(2);
  });
});

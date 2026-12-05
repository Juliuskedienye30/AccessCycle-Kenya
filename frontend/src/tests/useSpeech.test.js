import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { speak } from '../hooks/useSpeech.js';

class MockSpeechSynthesisUtterance {
  constructor(text) {
    this.text = text;
    this.lang = '';
    this.voice = null;
  }
}

describe('speech voice selection', () => {
  let synthesis;

  beforeEach(() => {
    synthesis = {
      cancel: vi.fn(),
      getVoices: vi.fn(),
      speak: vi.fn(),
    };
    vi.stubGlobal('SpeechSynthesisUtterance', MockSpeechSynthesisUtterance);
    vi.stubGlobal('speechSynthesis', synthesis);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('prefers a feminine-sounding voice that matches the selected language', () => {
    const voices = [
      { name: 'Microsoft David', lang: 'en-US' },
      { name: 'Microsoft Zira', lang: 'en-US' },
      { name: 'Google UK English Female', lang: 'en-GB' },
    ];
    synthesis.getVoices.mockReturnValue(voices);

    speak('Hello', 'en');

    const utterance = synthesis.speak.mock.calls[0][0];
    expect(utterance.voice.name).toBe('Microsoft Zira');
    expect(utterance.lang).toBe('en-KE');
  });

  it('keeps the selected language when no matching feminine voice is available', () => {
    const voices = [
      { name: 'Microsoft Zira', lang: 'en-US' },
      { name: 'Kiswahili Standard', lang: 'sw-KE' },
    ];
    synthesis.getVoices.mockReturnValue(voices);

    speak('Habari', 'sw');

    const utterance = synthesis.speak.mock.calls[0][0];
    expect(utterance.voice.name).toBe('Kiswahili Standard');
    expect(utterance.lang).toBe('sw-KE');
  });
});

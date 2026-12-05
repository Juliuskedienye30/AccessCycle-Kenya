# Accessibility status
## Preferences and what they actually change
| Preference | Effect today |
|---|---|
| simple_language | Lessons show the short version; AI answers and job explanations use very simple words |
| language (en / sw) | AI replies and job explanations are requested in Kiswahili (needs the AI provider); menus stay English |
| output_mode audio / audio_enabled | Answers on Home are read aloud automatically; read-aloud buttons are on lessons and companion |
| large_text, high_contrast | Applied to the whole app immediately |
| reduce_scrolling | Work shows the 3 best jobs first with a "Show all" button |
| step_by_step | Passed to the AI agent, which gives short numbered steps |
| image_description | Poster analysis also describes pictures, logos and layout (needs the AI provider) |
| sign_language_mode | Shows an honest note: no sign-language translation is available; text and read-aloud are offered |
| speech_to_text, input_mode | Stored; a Speak button is always available where the browser supports it. Does not yet reorder the UI |
| captions, keyboard_navigation, reduce_typing, voice_preference, text_to_speech | Stored only. No visible effect yet |

## Built in
Skip link, landmarks, labelled inputs, aria-live results, visible 3px focus ring, 48px targets, Escape closes the companion, reduced-motion and dark-mode support, no sideways scrolling at the widths tested (360 to 1440px on core pages), friendly error screen.

## Not done
Screen-reader testing (NVDA, VoiceOver, TalkBack), a measured colour-contrast audit, Kiswahili interface text, captions or transcripts (no audio or video content exists), sign-language support of any kind, testing with disabled users.

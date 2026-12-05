/** Hands-free control. matchCommand is plain logic (easy to test); listenOnce uses the browser's speech recognition where it exists. */
const RULES = [
  [/\b(stop|quiet|silence|simama|nyamaza)\b/, { type: 'action', name: 'stop', say: 'Stopped reading.' }],
  [/\b(read|soma)\b/, { type: 'action', name: 'read', say: 'Reading this page aloud.' }],
  [/(larger|bigger).*(text|words)|(text|words).*(larger|bigger)|maandishi makubwa/, { type: 'action', name: 'larger', say: 'Larger text is on.' }],
  [/contrast|rangi kali/, { type: 'action', name: 'contrast', say: 'High contrast changed.' }],
  [/\b(cv|resume)\b/, { type: 'go', to: '/app/cv', say: 'Opening your CV.' }],
  [/\b(interview|usaili)\b/, { type: 'go', to: '/app/interview', say: 'Opening interview practice.' }],
  [/\b(go back|back|rudi)\b/, { type: 'back', say: 'Going back.' }],
  [/\b(learn|learning|lesson|lessons|course|courses|jifunze|somo|masomo)\b/, { type: 'go', to: '/app/learn', say: 'Opening Learn.' }],
  [/\b(work|job|jobs|kazi|ajira)\b/, { type: 'go', to: '/app/work', say: 'Opening Work.' }],
  [/\b(grow|business|biashara)\b/, { type: 'go', to: '/app/grow', say: 'Opening Grow.' }],
  [/\b(profile|settings|preferences|mipangilio|wasifu)\b/, { type: 'go', to: '/app/profile', say: 'Opening your profile.' }],
  [/\b(home|start|nyumbani|mwanzo)\b/, { type: 'go', to: '/app', say: 'Going home.' }],
];

export function matchCommand(text) {
  const t = (text || '').toLowerCase();
  const hit = RULES.find(([pattern]) => pattern.test(t));
  return hit ? hit[1] : null;
}

export function voiceSupported() {
  return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
}

export function listenOnce(lang) {
  return new Promise((resolve, reject) => {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) return reject(new Error('Voice commands are not supported in this browser. You can use the menu instead.'));
    const r = new Recognition();
    r.lang = lang === 'sw' ? 'sw-KE' : 'en-KE';
    r.onresult = (e) => resolve(e.results[0][0].transcript);
    r.onerror = (e) => reject(new Error(e.error === 'not-allowed' ? 'Microphone permission was refused.' : 'I could not hear you. Please try again.'));
    r.onnomatch = () => reject(new Error('I could not hear you. Please try again.'));
    r.start();
  });
}

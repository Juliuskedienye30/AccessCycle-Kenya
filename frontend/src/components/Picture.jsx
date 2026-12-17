import React, { useState } from 'react';
import { IMAGES } from '../images.js';

/** Shows a picture slot from images.js. Renders nothing when the slot is switched off or the file is missing, so a missing file never shows a broken-image icon. */
export default function Picture({ slot, className = '', loading = 'lazy' }) {
  const [failed, setFailed] = useState(false);
  const img = IMAGES[slot];
  if (!img || !img.enabled || failed) return null;
  return <img className={`pic ${className}`} src={img.src} alt={img.alt || ''} width={img.width} height={img.height} loading={loading} decoding="async" onError={() => setFailed(true)} />;
}

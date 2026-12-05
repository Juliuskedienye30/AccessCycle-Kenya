import React from 'react';

/** Render common response Markdown as safe React elements; raw HTML is never interpreted. */
function inline(text) {
  return text.split(/(\*\*[^*]+\*\*|__[^_]+__|`[^`]+`|\*[^*\n]+\*|_[^_\n]+_)/).map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) return <strong key={i}>{part.slice(2, -2)}</strong>;
    if (part.startsWith('__') && part.endsWith('__')) return <strong key={i}>{part.slice(2, -2)}</strong>;
    if (part.startsWith('`') && part.endsWith('`')) return <code key={i}>{part.slice(1, -1)}</code>;
    if (part.startsWith('*') && part.endsWith('*')) return <em key={i}>{part.slice(1, -1)}</em>;
    if (part.startsWith('_') && part.endsWith('_')) return <em key={i}>{part.slice(1, -1)}</em>;
    return part;
  });
}

export default function Markdown({ source }) {
  const blocks = [];
  let list = null;
  const flush = () => { if (list) { blocks.push(list); list = null; } };
  (source || '').split('\n').forEach((raw, i) => {
    const line = raw.trimEnd();
    const heading = line.match(/^ {0,3}(#{1,6})\s+(.+)/);
    const bullet = line.match(/^\s*[-*+] (.*)/);
    const numbered = line.match(/^\s*\d+[.)] (.*)/);
    const quote = line.match(/^\s*>\s?(.*)/);
    if (bullet || numbered) {
      const kind = bullet ? 'ul' : 'ol';
      if (!list || list.kind !== kind) { flush(); list = { kind, items: [], key: i }; }
      list.items.push((bullet || numbered)[1]);
      return;
    }
    flush();
    if (/^\s*(?:-{3,}|\*{3,}|_{3,})\s*$/.test(line)) blocks.push({ kind: 'hr', key: i });
    else if (heading) blocks.push({ kind: heading[1].length <= 2 ? 'h2' : 'h3', text: heading[2], key: i });
    else if (quote) blocks.push({ kind: 'blockquote', text: quote[1], key: i });
    else if (line.trim()) blocks.push({ kind: 'p', text: line, key: i });
  });
  flush();
  return (
    <div className="notes">
      {blocks.map((b) => {
        if (b.kind === 'hr') return <hr key={b.key} />;
        if (b.kind === 'ul' || b.kind === 'ol') {
          const Tag = b.kind;
          return <Tag key={b.key}>{b.items.map((it, j) => <li key={j}>{inline(it)}</li>)}</Tag>;
        }
        const Tag = b.kind;
        return <Tag key={b.key}>{inline(b.text)}</Tag>;
      })}
    </div>
  );
}

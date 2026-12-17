import React from 'react';

/** Small safe Markdown renderer for course notes: ## headings, - and 1. lists, **bold**, `code`. It builds React elements, never raw HTML. */
function inline(text) {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/).map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) return <strong key={i}>{part.slice(2, -2)}</strong>;
    if (part.startsWith('`') && part.endsWith('`')) return <code key={i}>{part.slice(1, -1)}</code>;
    return part;
  });
}

export default function Markdown({ source }) {
  const blocks = [];
  let list = null;
  const flush = () => { if (list) { blocks.push(list); list = null; } };
  (source || '').split('\n').forEach((raw, i) => {
    const line = raw.trimEnd();
    const bullet = line.match(/^- (.*)/);
    const numbered = line.match(/^\d+\. (.*)/);
    if (bullet || numbered) {
      const kind = bullet ? 'ul' : 'ol';
      if (!list || list.kind !== kind) { flush(); list = { kind, items: [], key: i }; }
      list.items.push((bullet || numbered)[1]);
      return;
    }
    flush();
    if (line.startsWith('### ')) blocks.push({ kind: 'h3', text: line.slice(4), key: i });
    else if (line.startsWith('## ')) blocks.push({ kind: 'h2', text: line.slice(3), key: i });
    else if (line.trim()) blocks.push({ kind: 'p', text: line, key: i });
  });
  flush();
  return (
    <div className="notes">
      {blocks.map((b) => {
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

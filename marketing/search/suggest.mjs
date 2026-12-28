#!/usr/bin/env node
/**
 * What people type into Google: US-English autocomplete for each phrase.
 *
 *   node marketing/search/suggest.mjs "pack out estimate" "water damage claim"
 *   node marketing/search/suggest.mjs --file phrases.txt      (one per line)
 *   add --deep to also try "how", "what", "can" ... in front of each phrase
 *
 * It shows real wording, not how often a phrase is searched. An empty answer
 * means few people type it that way. Runs a few requests at a time on purpose.
 */
import { readFileSync } from 'node:fs';

const args = process.argv.slice(2);
const deep = args.includes('--deep');
const at = args.indexOf('--file');
const phrases = (at >= 0 ? readFileSync(args[at + 1], 'utf8').split('\n') : args.filter((a) => a !== '--deep'))
  .map((s) => s.trim())
  .filter((s) => s && !s.startsWith('#'));
if (!phrases.length) {
  console.error('Usage: node marketing/search/suggest.mjs [--deep] "phrase" ... | --file phrases.txt');
  process.exit(1);
}

async function suggest(q) {
  const url = `https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q=${encodeURIComponent(q)}`;
  const res = await fetch(url, { signal: AbortSignal.timeout(10_000) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  // The answer is Latin-1 unless a browser asks for UTF-8.
  return JSON.parse(new TextDecoder('latin1').decode(await res.arrayBuffer()))[1];
}

const PREFIXES = ['how', 'what', 'can', 'who', 'does'];
let failed = 0;
for (let i = 0; i < phrases.length; i += 4) {
  const rows = await Promise.all(
    phrases.slice(i, i + 4).map(async (p) => {
      const found = new Set();
      for (const q of deep ? [p, `${p} `, ...PREFIXES.map((w) => `${w} ${p}`)] : [p]) {
        try {
          for (const s of await suggest(q)) if (s !== p) found.add(s);
        } catch (err) {
          failed++;
          console.error(`${q}: ${err.message}`);
        }
      }
      return `${p}\n  ${[...found].join('\n  ') || '(nothing)'}`;
    }),
  );
  console.log(rows.join('\n'));
  await new Promise((r) => setTimeout(r, 300));
}
if (failed) process.exitCode = 1;

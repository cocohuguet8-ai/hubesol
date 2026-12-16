#!/usr/bin/env node
// Validador de podcasts de lliçó (frontmatter `podcast:` a src/content/lessons/**/<slug>.md).
// Complementa l'schema de src/content/config.ts: comprova que l'MP3 existeix a public/ i que el camí
// coincideix amb la lliçó (/podcasts/<hubSlug>/<slug>.mp3). Sense cap `podcast:` no fa res.
// Ús: npm run validate   (surt amb codi 1 si hi ha ERRORS)
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { join, basename } from 'node:path';

const ROOT = new URL('..', import.meta.url).pathname;
const LESSONS_DIR = join(ROOT, 'src/content/lessons');
const PUBLIC_DIR = join(ROOT, 'public');

let errors = 0, withPodcast = 0;
const err = (f, m) => { errors++; console.log(`  ✗ ERROR  ${f}: ${m}`); };

function files(dir, acc = []) {
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) files(p, acc);
    else if (e.name.endsWith('.md')) acc.push(p);
  }
  return acc;
}

for (const file of files(LESSONS_DIR)) {
  const fm = readFileSync(file, 'utf8').split('\n---\n')[0];
  const lines = fm.split('\n');
  const start = lines.findIndex((l) => /^podcast:\s*$/.test(l));
  const slug = basename(file, '.md');
  if (start === -1) {
    if (/^podcast:/m.test(fm)) err(slug, '`podcast:` must be a block with src, duration and transcript');
    continue;
  }
  withPodcast++;
  const block = [];
  for (let i = start + 1; i < lines.length && (/^\s/.test(lines[i]) || lines[i] === ''); i++) block.push(lines[i]);
  const field = (k) => (block.join('\n').match(new RegExp(`^  ${k}:[ \\t]*(.*)$`, 'm')) || [])[1];
  const hubSlug = (fm.match(/^hubSlug:\s*"?([^"\n]+)"?/m) || [])[1];
  const src = (field('src') || '').replace(/^"|"$/g, '');
  const expected = `/podcasts/${hubSlug}/${slug}.mp3`;
  if (src !== expected) err(slug, `podcast.src is "${src}", expected "${expected}"`);
  else {
    const audio = join(PUBLIC_DIR, src);
    if (!existsSync(audio) || statSync(audio).size === 0) err(slug, `audio file missing or empty: public${src}`);
  }
  if (!field('duration')) err(slug, 'podcast.duration is missing');
  if (!field('transcript')) err(slug, 'podcast.transcript is missing');
}

console.log(errors ? `validate-podcasts: ${errors} error(s)` : `validate-podcasts: ok (${withPodcast} lesson podcast${withPodcast === 1 ? '' : 's'})`);
process.exit(errors ? 1 : 0);

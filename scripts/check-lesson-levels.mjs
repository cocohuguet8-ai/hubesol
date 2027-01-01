// Fail the build if any lesson is missing a mapped CEFR level, or if the
// built HTML does not show the Cambridge exam label.
import fs from 'node:fs';
import path from 'node:path';
import { CEFR_EXAMS, examLabel } from '../src/data/cefr-exams.js';

const ROOT = path.resolve('.');
const LESSONS = path.join(ROOT, 'src/content/lessons');
const DIST = path.join(ROOT, 'dist');
const checkDist = process.argv.includes('--dist');

function walk(dir, acc = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, acc);
    else if (entry.name.endsWith('.md')) acc.push(full);
  }
  return acc;
}

function frontmatterLevel(file) {
  const text = fs.readFileSync(file, 'utf8');
  const match = text.match(/^level:\s*["']?([A-C][12])["']?\s*$/m);
  return match ? match[1] : null;
}

const missing = [];
const lessons = walk(LESSONS);
for (const file of lessons) {
  const rel = path.relative(ROOT, file);
  const level = frontmatterLevel(file);
  if (!level || !CEFR_EXAMS[level]) {
    missing.push(`${rel}: missing or unmapped level (${level ?? 'none'})`);
    continue;
  }
  if (!checkDist) continue;
  const slug = rel.replace(/^src\/content\/lessons\//, '').replace(/\.md$/, '');
  const htmlPath = path.join(DIST, 'grammar', slug, 'index.html');
  if (!fs.existsSync(htmlPath)) {
    missing.push(`${rel}: built page missing at dist/grammar/${slug}/index.html`);
    continue;
  }
  const html = fs.readFileSync(htmlPath, 'utf8');
  const label = examLabel(level);
  if (!html.includes(label)) {
    missing.push(`${rel}: built page does not show exam label "${label}"`);
  }
}

if (missing.length) {
  console.error(`check-lesson-levels: ${missing.length} lesson(s) missing a visible CEFR/Cambridge label:`);
  for (const line of missing) console.error(`  - ${line}`);
  process.exit(1);
}

console.log(
  checkDist
    ? `check-lesson-levels: ${lessons.length} lessons show a Cambridge exam label`
    : `check-lesson-levels: ${lessons.length} lessons have a mapped CEFR level`,
);

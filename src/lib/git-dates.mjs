import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const lastCommitCache = new Map();
const firstCommitCache = new Map();

function git(args) {
  try {
    return execFileSync('git', args, {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
      cwd: process.cwd(),
    }).trim();
  } catch {
    return '';
  }
}

function toPosix(filePath) {
  return filePath.split(path.sep).join('/');
}

function existingFile(filePath) {
  const abs = path.isAbsolute(filePath) ? filePath : path.resolve(process.cwd(), filePath);
  return fs.existsSync(abs) ? abs : null;
}

/** Last committer date for a source file (`git log -1 --format=%cI`). */
export function gitLastCommitDate(filePath) {
  const key = toPosix(filePath);
  if (lastCommitCache.has(key)) return lastCommitCache.get(key);
  const abs = existingFile(filePath);
  const date = abs ? git(['log', '-1', '--format=%cI', '--', abs]) : '';
  const value = date || null;
  lastCommitCache.set(key, value);
  return value;
}

/** First commit date that added the file, following renames. */
export function gitFirstCommitDate(filePath) {
  const key = toPosix(filePath);
  if (firstCommitCache.has(key)) return firstCommitCache.get(key);
  const abs = existingFile(filePath);
  let value = null;
  if (abs) {
    const out = git(['log', '--diff-filter=A', '--follow', '--format=%cI', '--', abs]);
    if (out) {
      const lines = out.split('\n').map((l) => l.trim()).filter(Boolean);
      value = lines[lines.length - 1] || null;
    }
  }
  firstCommitCache.set(key, value);
  return value;
}

export function buildDateIso() {
  return new Date().toISOString();
}

function normaliseFrontmatterDate(value) {
  if (!value) return null;
  if (value instanceof Date && !Number.isNaN(value.getTime())) return value.toISOString();
  const raw = String(value).trim();
  if (!raw) return null;
  if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) return `${raw}T00:00:00.000Z`;
  const parsed = new Date(raw);
  return Number.isNaN(parsed.getTime()) ? null : parsed.toISOString();
}

/**
 * Resolve the public "updated" date for a source file.
 * Order: optional frontmatter `updated` → git last commit → build date.
 */
export function resolveUpdatedDate(filePath, frontmatterUpdated) {
  return (
    normaliseFrontmatterDate(frontmatterUpdated) ||
    gitLastCommitDate(filePath) ||
    buildDateIso()
  );
}

export function resolvePublishedDate(filePath) {
  return gitFirstCommitDate(filePath);
}

/** British English display date, using the calendar day from the ISO stamp. */
export function formatDisplayDate(iso) {
  const day = String(iso).slice(0, 10);
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(day);
  if (!match) return day;
  const date = new Date(Date.UTC(Number(match[1]), Number(match[2]) - 1, Number(match[3])));
  return date.toLocaleDateString('en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  });
}

export function lessonSourcePath(lesson) {
  const id = String(lesson.id || lesson.slug || '');
  const file = id.endsWith('.md') ? id : `${id}.md`;
  return path.posix.join('src/content/lessons', file);
}

export function sourcePathForUrl(pageUrl) {
  let pathname;
  try {
    pathname = new URL(pageUrl).pathname;
  } catch {
    pathname = String(pageUrl);
  }
  if (!pathname.endsWith('/')) pathname += '/';

  const lessonMatch = pathname.match(/^\/grammar\/([^/]+)\/([^/]+)\/$/);
  if (lessonMatch && lessonMatch[1] !== 'level') {
    const lessonFile = `src/content/lessons/${lessonMatch[1]}/${lessonMatch[2]}.md`;
    if (existingFile(lessonFile)) return lessonFile;
  }

  if (pathname === '/') return 'src/pages/index.astro';
  if (pathname === '/about/') return 'src/pages/about/index.astro';

  const clean = pathname.replace(/\/$/, '');
  const candidates = [
    `src/pages${clean}.astro`,
    `src/pages${clean}/index.astro`,
    `src/pages${clean}.md`,
  ];
  if (/^\/grammar\/level\/[^/]+$/.test(clean)) {
    candidates.push('src/pages/grammar/level/[level].astro');
  }
  return candidates.find((candidate) => existingFile(candidate)) || null;
}

export function lastmodForUrl(pageUrl) {
  const source = sourcePathForUrl(pageUrl);
  if (!source) return null;
  return gitLastCommitDate(source);
}

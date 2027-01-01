// Cloudflare Pages and some CI checkouts are shallow. Lesson dates, JSON-LD
// dateModified and sitemap lastmod need the commit that last touched each file.
import { execFileSync } from 'node:child_process';

function git(args, opts = {}) {
  return execFileSync('git', args, {
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
    ...opts,
  }).trim();
}

function isGitRepo() {
  try {
    return git(['rev-parse', '--is-inside-work-tree']) === 'true';
  } catch {
    return false;
  }
}

if (!isGitRepo()) {
  console.log('ensure-git-history: no git repository; lesson dates will use fallbacks');
  process.exit(0);
}

let shallow = false;
try {
  shallow = git(['rev-parse', '--is-shallow-repository']) === 'true';
} catch {
  shallow = false;
}

if (!shallow) {
  console.log('ensure-git-history: full git history already available');
  process.exit(0);
}

console.log('ensure-git-history: shallow clone detected; fetching full history');
try {
  execFileSync('git', ['fetch', '--unshallow', '--tags'], { stdio: 'inherit' });
} catch (err) {
  console.warn('ensure-git-history: unshallow failed; trying a deep fetch');
  try {
    execFileSync('git', ['fetch', '--depth=10000', '--tags', 'origin'], { stdio: 'inherit' });
  } catch (deepErr) {
    console.warn('ensure-git-history: could not deepen git history; dates will fall back');
  }
}

try {
  const stillShallow = git(['rev-parse', '--is-shallow-repository']) === 'true';
  console.log(
    stillShallow
      ? 'ensure-git-history: repository is still shallow'
      : 'ensure-git-history: git history is now complete',
  );
} catch {
  // Ignore status failures; the Astro build still has date fallbacks.
}

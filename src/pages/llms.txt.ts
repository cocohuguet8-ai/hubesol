import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

export const prerender = true;

const SITE = 'https://hubesol.com';
const LEVEL_ORDER = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
const HUB_ORDER = [
  'verb-tenses',
  'conditionals',
  'modal-verbs',
  'reported-speech',
  'passive-voice',
  'articles',
  'prepositions',
  'nouns-determiners',
  'advanced-structures',
];

const abs = (path: string) => new URL(path, SITE).href;

const link = (title: string, path: string, note?: string) =>
  note ? `- [${title}](${abs(path)}): ${note}` : `- [${title}](${abs(path)})`;

export const GET: APIRoute = async () => {
  const lessons = (await getCollection('lessons', ({ data }) => !data.draft)).sort((a, b) =>
    a.data.title.localeCompare(b.data.title),
  );

  const hubs = new Map<string, string>();
  const levels = new Set<string>();
  const lessonsByHub = new Map<string, typeof lessons>();

  for (const lesson of lessons) {
    hubs.set(lesson.data.hubSlug, lesson.data.hub);
    levels.add(lesson.data.level);
    const group = lessonsByHub.get(lesson.data.hubSlug) ?? [];
    group.push(lesson);
    lessonsByHub.set(lesson.data.hubSlug, group);
  }

  const orderedHubs = [...hubs.keys()].sort((a, b) => {
    const ai = HUB_ORDER.indexOf(a);
    const bi = HUB_ORDER.indexOf(b);
    return (ai === -1 ? 99 : ai) - (bi === -1 ? 99 : bi) || a.localeCompare(b);
  });

  const orderedLevels = [...levels].sort((a, b) => {
    const ai = LEVEL_ORDER.indexOf(a);
    const bi = LEVEL_ORDER.indexOf(b);
    return (ai === -1 ? 99 : ai) - (bi === -1 ? 99 : bi) || a.localeCompare(b);
  });

  const lines = [
    '# HubESOL',
    '',
    '> English grammar reference for ESOL teachers and learners, CEFR levels A1–C2.',
    '',
    'Free English grammar lessons with explanations, interactive quizzes and printable resources, organised by topic and CEFR level.',
    '',
    '## Main pages',
    '',
    link('Home', '/', 'HubESOL homepage'),
    link('Grammar', '/grammar/', 'All grammar topics'),
    link('Downloads', '/downloads/', 'Printable cheat sheets and lesson packs'),
    link('Lesson packs for teachers', '/teachers/lesson-packs/', 'Free printable worksheets'),
    link('About', '/about/', 'About HubESOL and the lesson author'),
    '',
    '## Levels',
    '',
    ...orderedLevels.map((level) =>
      link(`${level} grammar`, `/grammar/level/${level.toLowerCase()}/`, `Lessons at CEFR ${level}`),
    ),
    '',
    '## Topic hubs',
    '',
    ...orderedHubs.map((slug) => link(hubs.get(slug) ?? slug, `/grammar/${slug}/`)),
    '',
  ];

  for (const slug of orderedHubs) {
    const hubLessons = lessonsByHub.get(slug) ?? [];
    if (!hubLessons.length) continue;
    lines.push(`## ${hubs.get(slug) ?? slug}`, '');
    for (const lesson of hubLessons) {
      lines.push(link(lesson.data.title, `/grammar/${lesson.slug}/`, lesson.data.description));
    }
    lines.push('');
  }

  lines.push('## Optional', '', link('Sitemap', '/sitemap-index.xml', 'XML sitemap of published pages'), '');

  return new Response(lines.join('\n'), {
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
    },
  });
};

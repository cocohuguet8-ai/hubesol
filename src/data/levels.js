export const LEVELS = [
  { code: 'A1', label: 'Beginner' },
  { code: 'A2', label: 'Elementary' },
  { code: 'B1', label: 'Intermediate' },
  { code: 'B2', label: 'Upper-Int.' },
  { code: 'C1', label: 'Advanced' },
  { code: 'C2', label: 'Proficiency' },
];

export const LEVEL_DESCRIPTIONS = {
  A1: 'Absolute beginner. The essential building blocks of English grammar.',
  A2: 'Elementary. Everyday grammar for simple, everyday communication.',
  B1: 'Intermediate. The core grammar most learners spend the longest on.',
  B2: 'Upper-intermediate. More nuanced structures and common contrasts.',
  C1: 'Advanced. Precision, style and the grammar native speakers rarely notice they use.',
  C2: 'Proficiency. The most precise structures, for nuance, emphasis and style.',
};

export function levelHref(code) {
  return `/grammar/level/${String(code).toLowerCase()}/`;
}

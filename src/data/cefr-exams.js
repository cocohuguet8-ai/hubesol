// CEFR → Cambridge English exam labels shown on lesson badges.
// A1 uses Cambridge Young Learners Movers as the site's current proposal.
export const CEFR_EXAMS = {
  A1: 'A1 Movers',
  A2: 'A2 Key',
  B1: 'B1 Preliminary',
  B2: 'B2 First',
  C1: 'C1 Advanced',
  C2: 'C2 Proficiency',
};

export function examName(level) {
  return CEFR_EXAMS[level] ?? null;
}

/** Visible lesson label, e.g. "B1 · Cambridge B1 Preliminary". */
export function examLabel(level) {
  const exam = examName(level);
  return exam ? `${level} · Cambridge ${exam}` : null;
}

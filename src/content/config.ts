import { defineCollection, z } from 'astro:content';

// Optional lesson podcast. Audio lives in public/podcasts/<hubSlug>/<lesson-slug>.mp3.
// scripts/validate-podcasts.mjs also checks that the file exists and the path matches the lesson.
const podcast = z.object({
  src: z.string().regex(/^\/podcasts\/[a-z0-9-]+\/[a-z0-9-]+\.mp3$/, 'podcast.src must look like /podcasts/<hubSlug>/<lesson-slug>.mp3'),
  duration: z.string().regex(/^\d{1,2}:[0-5]\d$/, 'podcast.duration must be m:ss or mm:ss, e.g. "4:32"'),
  transcript: z.string().min(1, 'podcast.transcript is required'),
});

const lessons = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    level: z.string(),
    hub: z.string(),
    hubSlug: z.string(),
    answerBox: z.string(),
    answerLead: z.string().optional(),
    answerPoints: z.array(z.string()).optional(),
    answerNote: z.string().optional(),
    quiz: z.string().optional(),
    podcast: podcast.optional(),
    next: z.object({ title: z.string(), href: z.string() }).optional(),
    faq: z.array(z.object({ q: z.string(), a: z.string() })).default([]),
    teacherObjectives: z.array(z.string()).default([]),
    related: z.array(z.object({ title: z.string(), href: z.string() })).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { lessons };

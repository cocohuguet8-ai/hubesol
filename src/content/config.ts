import { defineCollection, z } from 'astro:content';

const lessons = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    seoTitle: z.string().optional(),
    description: z.string(),
    seoDescription: z.string().optional(),
    level: z.string(),
    hub: z.string(),
    hubSlug: z.string(),
    answerBox: z.string(),
    answerLead: z.string().optional(),
    answerPoints: z.array(z.string()).optional(),
    answerNote: z.string().optional(),
    quiz: z.string().optional(),
    next: z.object({ title: z.string(), href: z.string() }).optional(),
    faq: z.array(z.object({ q: z.string(), a: z.string() })).default([]),
    teacherObjectives: z.array(z.string()).default([]),
    related: z.array(z.object({ title: z.string(), href: z.string() })).default([]),
    draft: z.boolean().default(false),
    updated: z.coerce.date().optional(),
  }),
});

const about = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    disclaimer: z.string(),
  }),
});

export const collections = { lessons, about };

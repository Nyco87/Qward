import { defineCollection } from 'astro:content';
import { file, glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Skill pages, synced from the authoring workspace: src/content/skills/<name>/page.<lang>.md
// Entry id: "<name>/<lang>". Further checks (headings, templates, activity…) in src/lib/skills.ts.
const skills = defineCollection({
  loader: glob({
    pattern: '*/page.{fr,en}.md',
    base: './src/content/skills',
    generateId: ({ entry }) => entry.replace(/\/page\.(fr|en)\.md$/, '/$1'),
  }),
  schema: z.object({
    activity: z.string(),
    type: z.enum(['skill', 'agent']),
    version: z.string(),
    audience: z.string(),
    platforms: z.array(z.string()).min(1),
    tagline: z.string().refine((t) => !t.trim().endsWith('.'), 'tagline must not end with a period'),
    templates: z
      .array(z.object({ file: z.string(), summary: z.string(), who: z.string() }))
      .default([]),
    // Optional icons for the lines of "What it does", in order (see src/lib/icons.ts).
    icons: z.array(z.string()).optional(),
  }),
});

const activities = defineCollection({
  loader: file('src/content/activities.yml'),
  schema: z.object({
    order: z.number(),
    label: z.object({ fr: z.string(), en: z.string() }),
    subtitle: z.object({ fr: z.string(), en: z.string() }),
  }),
});

const prompts = defineCollection({
  loader: file('src/content/terminal-prompts.yml'),
  schema: z.object({ order: z.number(), text: z.string() }),
});

// Hand-written pages of the site: src/content/pages/<page>.<lang>.md, entry id "<page>.<lang>".
// Plain Markdown, no frontmatter: the text is kept exactly as written.
const pages = defineCollection({
  loader: glob({
    pattern: '*.{fr,en}.md',
    base: './src/content/pages',
    generateId: ({ entry }) => entry.replace(/\.md$/, ''),
  }),
});

export const collections = { skills, activities, prompts, pages };

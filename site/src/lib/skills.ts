// Loads the skill pages and checks them. Any problem throws, which fails the build:
//   - a published skill (folder in ../skills) without its two pages, or a page without its skill
//   - an imposed heading missing or out of order, a heading ending with a period
//   - an unknown activity
//   - a declared template missing from skills/<name>/templates/ or from examples/,
//     or FR and EN pages declaring different templates
//   - a page citing an unpublished skill (link to a skill route, or a skill-like name in backticks)
//   - the skill list of the feedback form (.github/ISSUE_TEMPLATE/feedback.yml) differing from the published skills
//   - a missing or unknown metadata.status in SKILL.md, or a deprecated skill without a published replaced-by (src/lib/status.ts)
import fs from 'node:fs';
import path from 'node:path';
import { getCollection, type CollectionEntry } from 'astro:content';
import { marked } from 'marked';
import type { Lang } from '../i18n';
import { DEFAULT_ICON_ORDER } from './icons';
import { skillStatus, type SkillStatus } from './status';

const SITE_DIR = process.cwd();
const SKILLS_DIR = path.resolve(SITE_DIR, '..', 'skills');
const CONTENT_DIR = path.resolve(SITE_DIR, 'src', 'content', 'skills');
const FEEDBACK_FORM = path.resolve(SITE_DIR, '..', '.github', 'ISSUE_TEMPLATE', 'feedback.yml');

export const HEADINGS: Record<Lang, { problem: string; when: string; triggers: string; notFor: string; what: string; example: string }> = {
  fr: { problem: 'Le problème', when: "Quand l'utiliser", triggers: 'Il se déclenche sur', notFor: 'Pas pour', what: "Ce qu'il fait", example: 'Exemple' },
  en: { problem: 'The problem', when: 'When to use it', triggers: 'Triggers on', notFor: 'Not for', what: 'What it does', example: 'Example' },
};

// Backticked kebab-case words that are technical terms, not skill names.
const NOT_SKILLS = new Set(['data-testid', 'data-test', 'data-cy', 'resource-id', 'aria-label', 'kebab-case', 'snake-case', 'claude-md']);

export interface Template { file: string; summary: string; who: string; example: string; blankUrl: string }
export interface WhatItem { title: string; html: string; icon: string }
export interface SkillPage {
  name: string;
  lang: Lang;
  data: CollectionEntry<'skills'>['data'];
  /** From metadata.status (and replaced-by) of skills/<name>/SKILL.md. */
  status: SkillStatus;
  problemHtml: string;
  triggersHtml: string;
  notForHtml: string;
  what: WhatItem[];
  exampleHtml: string;
  templates: Template[];
}

type Section = { title: string; body: string; children: Section[] };

function sections(body: string): Section[] {
  const out: Section[] = [];
  let h2: Section | null = null;
  let h3: Section | null = null;
  for (const line of body.replace(/\r\n/g, '\n').split('\n')) {
    const m2 = /^## (.+?)\s*$/.exec(line);
    const m3 = /^### (.+?)\s*$/.exec(line);
    if (m2) { h2 = { title: m2[1], body: '', children: [] }; h3 = null; out.push(h2); continue; }
    if (m3 && h2) { h3 = { title: m3[1], body: '', children: [] }; h2.children.push(h3); continue; }
    if (h3) h3.body += line + '\n';
    else if (h2) h2.body += line + '\n';
  }
  return out;
}

const md = (s: string) => marked.parse(s.trim(), { async: false }) as string;

let cache: Promise<Map<string, SkillPage>> | null = null;

/** All skill pages, keyed "<name>/<lang>". Throws (build failure) on any problem. */
export function loadSkills(): Promise<Map<string, SkillPage>> {
  cache ??= build();
  return cache;
}

async function build(): Promise<Map<string, SkillPage>> {
  const errors: string[] = [];
  const entries = await getCollection('skills');
  const activities = new Set((await getCollection('activities')).map((a) => a.id));
  const published = fs.existsSync(SKILLS_DIR)
    ? fs.readdirSync(SKILLS_DIR).filter((d) => fs.existsSync(path.join(SKILLS_DIR, d, 'SKILL.md')))
    : [];
  const pageNames = new Set(entries.map((e) => e.id.split('/')[0]));
  const statuses = new Map<string, SkillStatus>(
    published.map((name) => [name, skillStatus(name, fs.readFileSync(path.join(SKILLS_DIR, name, 'SKILL.md'), 'utf-8'), published, errors)]),
  );

  for (const name of published) {
    for (const lang of ['fr', 'en'] as Lang[]) {
      if (!entries.some((e) => e.id === `${name}/${lang}`)) errors.push(`skill '${name}': page.${lang}.md is missing`);
    }
  }
  for (const name of pageNames) {
    if (!published.includes(name)) errors.push(`pages of '${name}' exist but skills/${name}/SKILL.md does not`);
  }

  if (fs.existsSync(FEEDBACK_FORM)) {
    const form = fs.readFileSync(FEEDBACK_FORM, 'utf-8').replace(/\r\n/g, '\n');
    const block = /# BEGIN published skills[^\n]*\n([\s\S]*?)\n\s*# END published skills/.exec(form);
    const listed = block ? [...block[1].matchAll(/^\s*-\s*(\S+)\s*$/gm)].map((m) => m[1]).sort() : null;
    if (!listed) errors.push('feedback form: published skills block (BEGIN / END markers) not found');
    else if (listed.join(',') !== [...published].sort().join(',')) {
      errors.push(`feedback form lists [${listed.join(', ')}] but the published skills are [${[...published].sort().join(', ')}]`);
    }
  }

  const pages = new Map<string, SkillPage>();
  for (const entry of entries) {
    const [name, lang] = entry.id.split('/') as [string, Lang];
    const where = `${name}/page.${lang}.md`;
    const h = HEADINGS[lang];
    const body = entry.body ?? '';
    const secs = sections(body);

    // imposed headings, in order
    const order = [h.problem, h.when, h.what, h.example];
    const titles = secs.map((s) => s.title);
    let last = -1;
    for (const t of order) {
      const i = titles.indexOf(t);
      if (i < 0) errors.push(`${where}: heading '## ${t}' is missing`);
      else if (i < last) errors.push(`${where}: heading '## ${t}' is out of order`);
      last = Math.max(last, i);
    }
    const when = secs.find((s) => s.title === h.when);
    for (const t of [h.triggers, h.notFor]) {
      if (when && !when.children.some((c) => c.title === t)) errors.push(`${where}: heading '### ${t}' is missing under '${h.when}'`);
    }
    for (const t of [...body.matchAll(/^#{1,6} (.+)$/gm)].map((m) => m[1].trim())) {
      if (t.endsWith('.')) errors.push(`${where}: heading ends with a period: '${t}'`);
    }

    if (!activities.has(entry.data.activity)) errors.push(`${where}: unknown activity '${entry.data.activity}'`);

    // unpublished skills
    for (const m of body.matchAll(/skills\/([a-z0-9-]+)\/?/g)) {
      if (!published.includes(m[1])) errors.push(`${where}: links to the unpublished skill '${m[1]}'`);
    }
    for (const m of body.matchAll(/`([a-z0-9]+(?:-[a-z0-9]+){1,2})`/g)) {
      if (!published.includes(m[1]) && !NOT_SKILLS.has(m[1])) {
        errors.push(`${where}: \`${m[1]}\` looks like an unpublished skill (add it to NOT_SKILLS in src/lib/skills.ts if it is not one)`);
      }
    }

    // templates
    const templates: Template[] = [];
    for (const t of entry.data.templates) {
      const tpl = path.join(SKILLS_DIR, name, 'templates', t.file);
      const ex = path.join(CONTENT_DIR, name, 'examples', t.file);
      if (!fs.existsSync(tpl)) errors.push(`${where}: template '${t.file}' not found in skills/${name}/templates/`);
      if (!fs.existsSync(ex)) errors.push(`${where}: no filled example for '${t.file}' in examples/`);
      templates.push({
        ...t,
        example: fs.existsSync(ex) ? fs.readFileSync(ex, 'utf-8').replace(/\r\n/g, '\n').trimEnd() : '',
        blankUrl: `https://github.com/Nyco87/Qward/blob/main/skills/${name}/templates/${t.file}`,
      });
    }

    // "What it does": one item per list line, "**Title**: text"
    const whatSec = secs.find((s) => s.title === h.what);
    const icons = entry.data.icons ?? DEFAULT_ICON_ORDER;
    const what = (whatSec?.body ?? '')
      .split('\n')
      .filter((l) => /^- /.test(l))
      .map((l, i) => {
        const m = /^- \*\*(.+?)\*\*\s*:?\s*(.*)$/.exec(l);
        return {
          title: m ? m[1].replace(/\s*:$/, '') : '',
          html: marked.parseInline(m ? m[2] : l.slice(2), { async: false }) as string,
          icon: icons[i % icons.length],
        };
      });

    const child = (t: string) => when?.children.find((c) => c.title === t)?.body ?? '';
    pages.set(entry.id, {
      name,
      lang,
      data: entry.data,
      status: statuses.get(name) ?? { status: 'stable' },
      problemHtml: md(secs.find((s) => s.title === h.problem)?.body ?? ''),
      triggersHtml: md(child(h.triggers)),
      notForHtml: md(child(h.notFor)),
      what,
      exampleHtml: md(secs.find((s) => s.title === h.example)?.body ?? ''),
      templates,
    });
  }

  for (const name of pageNames) {
    const fr = pages.get(`${name}/fr`)?.templates.map((t) => t.file).sort().join(',');
    const en = pages.get(`${name}/en`)?.templates.map((t) => t.file).sort().join(',');
    if (fr !== undefined && en !== undefined && fr !== en) errors.push(`${name}: page.fr.md and page.en.md declare different templates`);
  }

  if (errors.length) {
    throw new Error(`Skill pages check failed (${errors.length}):\n  - ${errors.join('\n  - ')}`);
  }
  return pages;
}

export async function skillsOf(lang: Lang): Promise<SkillPage[]> {
  return [...(await loadSkills()).values()].filter((p) => p.lang === lang).sort((a, b) => a.name.localeCompare(b.name));
}

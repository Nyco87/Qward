// Links of the site. Values in [BRACKETS] are placeholders still to be decided:
// they stay visible on purpose until the real value is known.
export const LINKS = {
  repo: 'https://github.com/Nyco87/Qward',
  githubProfile: 'https://github.com/Nyco87',
  linkedin: 'https://www.linkedin.com/in/nicolas-morellet/',
  templatesBase: 'https://github.com/Nyco87/Qward/blob/main/skills',
};

/**
 * New issue from the feedback form (.github/ISSUE_TEMPLATE/feedback.yml), prefilled through
 * URL parameters named after the form field ids.
 */
export function feedbackUrl(skill?: string): string {
  const q = new URLSearchParams({ template: 'feedback.yml' });
  if (skill) {
    q.set('skill', skill);
    q.set('title', `[Feedback] ${skill}: `);
  }
  return `${LINKS.repo}/issues/new?${q.toString()}`;
}

export const INSTALL = ['/plugin marketplace add Nyco87/Qward', '/plugin install qward@qward'];

/** Prefix a site path with the base path (GitHub Pages serves the site under /Qward/). */
export function href(path: string): string {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  return `${base}/${path.replace(/^\//, '')}`;
}

/** True when a link is still a placeholder. */
export const isPlaceholder = (url: string) => url.startsWith('[');

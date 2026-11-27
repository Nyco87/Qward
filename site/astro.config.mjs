// @ts-check
import { defineConfig } from 'astro/config';

// On GitHub Pages, deploy-site.yml passes the site origin and base path
// (https://nyco87.github.io and /Qward). Locally, the site is served at the root.
export default defineConfig({
  site: process.env.SITE_URL || 'https://nyco87.github.io',
  base: process.env.SITE_BASE || '/',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
});

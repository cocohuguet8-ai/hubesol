import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import rehypeProTip from './scripts/rehype-pro-tip.mjs';

export default defineConfig({
  site: 'https://hubesol.com',
  trailingSlash: 'always',
  integrations: [
    sitemap({
      filter: (page) => {
        const path = new URL(page).pathname;
        return !['/404', '/404/', '/404.html', '/llms.txt', '/llms.txt/'].includes(path);
      },
    }),
  ],
  markdown: { rehypePlugins: [rehypeProTip] },
});

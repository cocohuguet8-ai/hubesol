import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import rehypeProTip from './scripts/rehype-pro-tip.mjs';
import { lastmodForUrl } from './src/lib/git-dates.mjs';

export default defineConfig({
  site: 'https://hubesol.com',
  trailingSlash: 'always',
  integrations: [
    sitemap({
      filter: (page) => {
        const path = new URL(page).pathname;
        return !['/404', '/404/', '/404.html', '/llms.txt', '/llms.txt/'].includes(path);
      },
      serialize(item) {
        const lastmod = lastmodForUrl(item.url);
        if (lastmod) item.lastmod = lastmod;
        return item;
      },
    }),
  ],
  markdown: { rehypePlugins: [rehypeProTip] },
});

// @ts-check
import { defineConfig } from 'astro/config';

// Static build → Cloudflare Pages (0 $). Every WordPress URL ended with "/" — keep it.
export default defineConfig({
	site: 'https://kratkerecenze.cz',
	output: 'static',
	trailingSlash: 'always',
	build: { format: 'directory', inlineStylesheets: 'never', concurrency: 4 },
	compressHTML: true,
	devToolbar: { enabled: false },
	vite: { json: { stringify: true } }, // content is ~270 JSON files: JSON.parse instead of generated JS modules
});

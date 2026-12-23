// Favicon set + OG image from src/components/Logo.astro (run after every logo change).
import sharp from 'sharp'; import { readFileSync, writeFileSync } from 'node:fs';
const svg = readFileSync('src/components/Logo.astro', 'utf8').match(/<svg[^]*<\/svg>/)[0].replace(/width=\{velikost\} height=\{velikost\}/, 'xmlns="http://www.w3.org/2000/svg"');
writeFileSync('public/favicon.svg', svg);
const px = (n, pad = 0) => sharp(Buffer.from(svg), { density: 1200 }).resize(n - 2 * pad, n - 2 * pad).extend({ top: pad, bottom: pad, left: pad, right: pad, background: pad ? '#fff' : { r: 0, g: 0, b: 0, alpha: 0 } }).png();
await px(192).toFile('public/ikona-192.png'); await px(512).toFile('public/ikona-512.png');
await px(180, 18).flatten({ background: '#fff' }).toFile('public/apple-touch-icon.png');
const p = await px(32).toBuffer(), h = Buffer.alloc(22); h.writeUInt16LE(1, 2); h.writeUInt16LE(1, 4); h[6] = 32; h[7] = 32; h.writeUInt16LE(1, 10); h.writeUInt16LE(32, 12); h.writeUInt32LE(p.length, 14); h.writeUInt32LE(22, 18);
writeFileSync('public/favicon.ico', Buffer.concat([h, p]));
writeFileSync('public/site.webmanifest', JSON.stringify({ name: 'Krátké recenze', short_name: 'Krátké recenze', start_url: '/', display: 'browser', background_color: '#ffffff', theme_color: '#0f5c43', icons: [192, 512].map((s) => ({ src: `/ikona-${s}.png`, sizes: `${s}x${s}`, type: 'image/png' })) }));

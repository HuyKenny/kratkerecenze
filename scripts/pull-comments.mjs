// Approved comments from D1 → src/data/komentare.local.json (gitignored; no e-mails, no hashes). Baked into HTML at build. --local = local D1.
import { execFileSync } from 'node:child_process'; import { writeFileSync } from 'node:fs';
const o = execFileSync(process.env.WRANGLER || 'npx', [...(process.env.WRANGLER ? [] : ['wrangler']), 'd1', 'execute', 'slozpc-community', process.argv.includes('--local') ? '--local' : '--remote', '--json', '--command', "SELECT id, post, parent, jmeno, text, hvezdy, redakce, ano, ne, datum FROM kr_comments WHERE stav = 'ok' ORDER BY id"], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'] });
const r = JSON.parse(o.slice(o.indexOf('[')))[0].results; writeFileSync('src/data/komentare.local.json', JSON.stringify(r)); console.log('comments', r.length);

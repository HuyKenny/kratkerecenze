// Motion layer: reveals on scroll, score count-up, rotating hero bubbles, pause button. Nothing is hidden without JS; review text, tables and gambling pages stay still.
const H = document.documentElement, vyp = matchMedia('(prefers-reduced-motion: reduce)');
const klid = () => vyp.matches || H.classList.contains('klid');
const vse = (s: string, r: ParentNode = document) => [...r.querySelectorAll<HTMLElement>(s)];

if (!document.body.hasAttribute('data-klid')) {
	if (!klid()) {
		// Only elements below the fold wait hidden; IntersectionObserver lets them in, siblings one after another.
		const io = new IntersectionObserver((z) => {
			let i = 0;
			for (const x of z) if (x.isIntersecting) { const e = x.target as HTMLElement; e.style.setProperty('--i', String(i++ % 6)); e.classList.replace('ceka', 'prijel'); io.unobserve(e); }
			// Jumped over (End key, anchor link): show at once, so scrolling back up never meets a gap.
			vse('.ceka').forEach((e) => { if (e.getBoundingClientRect().bottom < 0) { e.classList.remove('ceka'); io.unobserve(e); } });
		}, { rootMargin: '0px 0px -6% 0px' });
		const cekat = vse('.karta,.obor__sloupce>div,.zebricek>li,.obor__hlava,.nazory li').filter((e) => e.getBoundingClientRect().top > innerHeight);
		cekat.forEach((e) => { e.classList.add('ceka'); io.observe(e); });

		// The real score is in the HTML; this only plays the way to it.
		const b = document.querySelector<HTMLElement>('.verdikt:not(.verdikt--klid) .skore--velke b'), cil = b && parseFloat(b.textContent!.replace(',', '.'));
		if (b && cil && b.getBoundingClientRect().top < innerHeight) {
			const text = b.textContent!, t0 = performance.now(); b.style.minWidth = b.offsetWidth + 'px';
			const krok = (t: number) => { const p = Math.min(1, (t - t0) / 750); b.textContent = p < 1 ? String(Math.floor(cil * (1 - (1 - p) ** 3))) : text; if (p < 1) requestAnimationFrame(krok); };
			requestAnimationFrame(krok);
		}
	}

	const ul = document.querySelector<HTMLElement>('.bubliny[data-dalsi]'), uvod = document.querySelector<HTMLElement>('.uvod'), tl = document.querySelector<HTMLButtonElement>('.zastavit');
	if (ul && uvod && tl) {
		const D = JSON.parse(ul.dataset.dalsi!) as [string, string, string][], li = vse('li', ul); let n = 0, videt = true;
		new IntersectionObserver((z) => { videt = z.at(-1)!.isIntersecting; uvod.classList.toggle('mimo', !videt); }).observe(uvod);
		setInterval(() => {
			const e = li[n % li.length], a = e.querySelector('a')!;
			if (klid() || !videt || document.hidden) return;
			n++;
			if (!e.offsetParent || e.matches(':hover,:focus-within')) return;
			e.classList.add('mizi');
			setTimeout(() => {
				const nove = D.shift()!; D.push([a.getAttribute('href')!, a.firstElementChild!.textContent!, a.lastChild!.textContent!]);
				a.href = nove[0]; a.firstElementChild!.textContent = nove[1]; a.lastChild!.textContent = nove[2];
				e.classList.remove('mizi');
			}, 260);
		}, 3200);
		const popis = () => { tl.textContent = H.classList.contains('klid') ? 'Spustit pohyb' : 'Zastavit pohyb'; };
		tl.hidden = vyp.matches; popis();
		tl.addEventListener('click', () => { const k = H.classList.toggle('klid'); try { localStorage.setItem('pohyb', k ? '0' : '1'); } catch {} vse('.ceka').forEach((e) => e.classList.remove('ceka')); popis(); });
	}
}

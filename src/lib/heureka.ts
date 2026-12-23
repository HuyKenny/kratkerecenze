// Heureka price chart / offers: load the partner script only when the reader gets near the first widget.
const W = [...document.querySelectorAll<HTMLElement>('.heureka')];
let hotovo = false;
const io = new IntersectionObserver((e) => {
	if (hotovo || !e.some((x) => x.isIntersecting)) return;
	hotovo = true; io.disconnect();
	for (const d of W) {
		const { typ, pozice, id } = d.dataset;
		const n = document.createElement('div');
		n.dataset.trixamPositionid = pozice!;
		if (typ === 'graf') {
			n.className = 'heureka-affiliate-product'; n.dataset.trixamProductid = id!;
			n.innerHTML = '<iframe title="Vývoj ceny na Heurece" style="width:100%;height:400px;border:0" data-trixam-databind="src: PriceChartUrl"></iframe><a target="_blank" rel="nofollow noopener" data-trixam-databind="target: LinkTarget,href: ClickUrl">Graf ceny produktu poskytuje server Heureka.cz</a>';
		} else {
			n.className = 'heureka-affiliate-productselection'; n.dataset.trixamCodetype = 'iframe'; n.dataset.trixamLinktarget = 'top'; n.dataset.trixamProductselection = id!;
		}
		d.append(n);
	}
	const s = document.createElement('script'); s.async = true; s.src = 'https://serve.affiliate.heureka.cz/js/trixam.min.js'; document.body.append(s);
	// A dead product ID renders nothing: hide the empty box together with its heading.
	setTimeout(() => W.forEach((d) => {
		const f = d.querySelector('iframe');
		if (f && f.getAttribute('src')) return;
		let p = d.previousElementSibling as HTMLElement | null;
		d.hidden = true;
		if (d.dataset.typ === 'graf') for (let i = 0; i < 2 && p; i++) { const t = p.textContent || ''; if (/v[ýy]voj|graf|ceny/i.test(t)) p.hidden = true; if (/^H\d$/.test(p.tagName)) break; p = p.previousElementSibling as HTMLElement; }
	}), 8000);
}, { rootMargin: '600px' });
W.forEach((d) => io.observe(d));

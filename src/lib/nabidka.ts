// "Sedí vám to?" box and the phone bar on review pages.
const box = document.querySelector<HTMLElement>('.sedi');
if (box) {
	const B = [...box.querySelectorAll<HTMLButtonElement>('.sedi__volby button')], h = box.querySelector<HTMLElement>('.sedi__ano h3')!, prah = +box.dataset.prah!;
	const ukaz = () => {
		const n = B.filter((b) => b.getAttribute('aria-pressed') === 'true').length;
		box.dataset.stav = n >= prah ? 'ne' : 'ano'; box.dataset.nalada = n >= prah ? 'zklamana' : n ? 'vahava' : 'spokojena';
		h.textContent = h.getAttribute(n ? 'data-1' : 'data-0');
	};
	B.forEach((b) => b.addEventListener('click', () => { b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true')); ukaz(); }));
	ukaz();
}
const lista = document.querySelector<HTMLElement>('.lista'), hore = document.querySelector<HTMLElement>('.verdikt .tlacitko');
let zavrena = false; try { zavrena = sessionStorage.lista === '0'; } catch {}
if (lista && hore && !zavrena) {
	let pryc = false; const kryje = new Set<Element>();
	const ukaz = () => { lista.hidden = zavrena || !pryc || kryje.size > 0; };
	new IntersectionObserver((z) => { const e = z.at(-1)!; pryc = !e.isIntersecting && e.boundingClientRect.top < 0; ukaz(); }).observe(hore);
	// The bar would cover the box, the comment form or the footer.
	const io = new IntersectionObserver((z) => { z.forEach((e) => (e.isIntersecting ? kryje.add(e.target) : kryje.delete(e.target))); ukaz(); });
	document.querySelectorAll('.sedi,#zkusenosti,.pata').forEach((e) => io.observe(e));
	lista.querySelector('.lista__zavrit')!.addEventListener('click', () => { zavrena = true; ukaz(); try { sessionStorage.lista = '0'; } catch {} });
}

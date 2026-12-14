// Inlines Lucide icons (1.75px stroke, per the design system) so they take currentColor.
window.iconsReady = Promise.all([...document.querySelectorAll('.icon[data-i]')].map(async el => {
  const t = await (await fetch('icons/' + el.dataset.i + '.svg')).text();
  el.innerHTML = t.replace(/<!--[\s\S]*?-->/, '').replace(/stroke-width="2"/, 'stroke-width="1.75"');
})).then(() => document.fonts.ready);

// Stamp each print into place once as it reaches the view.
(() => {
  const marks = document.querySelectorAll('.plate img, .entry img');
  if (!('IntersectionObserver' in window)) return;
  const seen = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      e.target.classList.add('is-inked');
      seen.unobserve(e.target);
    }
  }, { rootMargin: '0px 0px -12% 0px', threshold: 0.15 });
  for (const m of marks) {
    m.setAttribute('data-ink', '');
    seen.observe(m);
  }
})();

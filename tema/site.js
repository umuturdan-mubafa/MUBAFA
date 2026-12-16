const s = document.querySelector('.slider');
if (s && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  setInterval(() => {
    const next = s.scrollLeft + s.clientWidth;
    s.scrollTo({ left: next >= s.scrollWidth - 5 ? 0 : next, behavior: 'smooth' });
  }, 4000);
}
document.querySelectorAll('.kucukler button').forEach(b => b.addEventListener('click', () => {
  document.querySelector('.buyuk').src = b.querySelector('img').src;
}));

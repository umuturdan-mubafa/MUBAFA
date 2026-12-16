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

const kareler = document.querySelectorAll('.kare'), noktalar = document.querySelectorAll('.noktalar button');
if (kareler.length > 1) {
  let simdi = 0, sayac;
  const goster = n => {
    simdi = n;
    kareler.forEach((k, i) => k.classList.toggle('acik', i === n));
    noktalar.forEach((d, i) => d.classList.toggle('acik', i === n));
  };
  const basla = () => {
    clearInterval(sayac);
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches)
      sayac = setInterval(() => goster((simdi + 1) % kareler.length), 5000);
  };
  noktalar.forEach((d, i) => d.addEventListener('click', () => { goster(i); basla(); }));
  basla();
}

const dugme = document.querySelector('.menu-dugme');
if (dugme) dugme.addEventListener('click', () => {
  const acik = dugme.closest('header').classList.toggle('menu-acik');
  dugme.setAttribute('aria-expanded', acik);
});

// WhatsApp mesajina gelinen sayfanin adresini ekle
document.querySelectorAll('a.wa[data-sayfa]').forEach(a => {
  a.href += encodeURIComponent('\n' + new URL(a.dataset.sayfa, location.href).href);
});

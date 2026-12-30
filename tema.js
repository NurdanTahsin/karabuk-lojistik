// Tercihi ilk çizimden önce uygula. Harita ve grafik renkleri de CSS'ten gelir.
(() => {
  const key = 'karabuk-lojistik.tema';
  const system = window.matchMedia('(prefers-color-scheme: dark)');
  const root = document.documentElement;
  const bar = document.querySelector('meta[name="theme-color"]');
  let choice = 'auto';
  try {
    const saved = localStorage.getItem(key);
    if (saved === 'light' || saved === 'dark') choice = saved;
  } catch { /* Özel taramada tercih yalnızca bu sayfa için geçerli. */ }
  function apply() {
    const active = choice === 'auto' ? (system.matches ? 'dark' : 'light') : choice;
    root.dataset.theme = active;
    bar.content = active === 'dark' ? '#152237' : '#ffffff';
  }
  apply();
  system.addEventListener('change', apply);
  document.addEventListener('DOMContentLoaded', () => {
    const select = document.getElementById('theme');
    select.value = choice;
    select.addEventListener('change', () => {
      choice = select.value;
      apply();
      try { localStorage.setItem(key, choice); } catch {}
    });
  });
})();

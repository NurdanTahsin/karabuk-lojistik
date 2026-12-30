// Rehber, seçili senaryoyu ve harita ayarlarını değiştirmeden arayüzü tanıtır.
(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const dialog = get('guide');
  const card = get('guide-card');
  const light = get('guide-light');
  const next = get('guide-next');
  const prev = get('guide-prev');
  const launch = get('guide-open');
  const download = get('guide-download');
  const storageKey = 'karabuk-lojistik.rehber.v1';
  const welcome = {
    target: '.brand',
    title: 'Karabük Lojistik Atlası’na hoş geldiniz',
    text: 'En kısa yolun ne kadarı okul ve hastane çevresinde? Karabük’teki iki sanayi bağlantısı için alternatifleri 5 adımda keşfedin.'
  };
  const steps = [
    {
      target: 'label[for="origin"], #origin, .end',
      title: 'Başlangıç noktasını seçin',
      text: 'KARDEMİR çevresi veya Karabük OSB bağlantısından başlayın. Her iki senaryoda da varış noktası Bartın yönündeki D755 kavşağıdır.'
    },
    {
      target: '#routes',
      title: 'İki yolu karşılaştırın',
      text: 'Düz mavi çizgi seçili ağdaki en kısa yolu, kesikli kırmızı çizgi dengeli alternatifi gösterir. Bir yolun satırına dokunarak onu haritada öne çıkarabilirsiniz.'
    },
    {
      target: 'aside .between, #tabs, #bars, #result',
      title: 'Yakınlıkları inceleyin',
      text: 'Çubuklar, seçtiğiniz alanlara yakın yol uzunluğunu gösterir. Konut sekmesinde 100 ve 200 metreyi karşılaştırmayı deneyin.'
    },
    {
      target: '#map',
      title: 'Haritayı keşfedin',
      text: 'Katmanlar menüsünden yolları ve tesisleri açıp kapatın. Trafik kutusu seçili yılın günlük ortalamasını gösterir. Yol bilgileri için bir çizgiye dokunun.'
    },
    {
      target: '#analysis > .between, .views',
      title: 'Ayrıntılı sonuçlara bakın',
      text: 'Sekmelerden rota uzunluklarını, yükseklik profillerini ve trafik hacmini karşılaştırın. Akarsular sekmesinde suya yakın yol kesimlerini bulabilirsiniz.'
    }
  ];
  const report = {
    target: '#report-link',
    title: 'PDF raporu',
    text: 'İsterseniz yöntemleri, grafikleri ve sonuçları içeren dört sayfalık raporu buradan indirebilirsiniz.'
  };
  const pages = [welcome, ...steps, report];
  let index = 0;
  let frame;
  const clamp = (x, low, high) => Math.max(low, Math.min(high, x));
  const px = n => n + 'px';

  // Ölçümleri doğrudan ekrandan al. Böylece panel genişliği ve satır
  // sayısı değiştiğinde de ok ve aydınlık alan doğru öğeye bağlı kalır.
  function place() {
    if (!dialog.open) return;
    const page = pages[index];
    const bounds = [...document.querySelectorAll(page.target)].map(el => el.getBoundingClientRect());
    const width = dialog.clientWidth, height = dialog.clientHeight;
    const margin = 14, gap = 19, pad = 7;
    const left = Math.max(6, Math.min(...bounds.map(b => b.left)) - pad);
    const right = Math.min(width - 6, Math.max(...bounds.map(b => b.right)) + pad);
    let top = Math.min(...bounds.map(b => b.top)) - pad;
    let bottom = Math.max(...bounds.map(b => b.bottom)) + pad;
    const cw = card.offsetWidth;
    const roomRight = width - right >= cw + margin + gap;
    const roomLeft = left >= cw + margin + gap;
    const side = page !== welcome && page !== report && (roomRight || roomLeft);
    // Dar ekranda haritanın üstündeki katman ve trafik araçlarını açıkta tut.
    const maxLight = height - margin * 2 - (side ? 0 : gap + Math.min(264, height * .50));
    bottom = Math.min(bottom, top + Math.max(46, maxLight));
    const spotHeight = bottom - top;
    const body = get('guide-body');
    const fixed = card.offsetHeight - body.offsetHeight;
    const maxCard = height - margin * 2 - (side ? 0 : gap + spotHeight);
    body.style.maxHeight = px(Math.max(52, maxCard - fixed));
    const ch = card.offsetHeight;
    const need = side ? spotHeight : spotHeight + gap + ch;
    // Aşağıdaki analiz sekmelerine gelince açıklama sekmelerin üstüne yerleşir.
    const above = !side && page !== report && page !== welcome &&
      (index === steps.length || (bottom + gap + ch > height - margin && top >= ch + gap + margin));
    const start = top - (above ? gap + ch : 0);
    const old = window.scrollY;
    if (start < margin || start + need > height - margin) {
      const target = old + start - Math.max(margin, (height - need) / 2);
      window.scrollTo({top: target, behavior:'instant'});
      top += old - window.scrollY;
    }
    top = clamp(top, 6, height - spotHeight - 6);
    bottom = top + spotHeight;
    Object.assign(light.style, {left:px(left), top:px(top), width:px(right-left), height:px(spotHeight)});
    const midX = (left + right) / 2, midY = (top + bottom) / 2;
    let x, y, tipX, tipY;
    if (side) {
      x = roomRight ? right + gap : left - cw - gap;
      y = clamp(midY - ch / 2, margin, height - ch - margin);
      tipX = roomRight ? 0 : cw;
      tipY = clamp(midY - y, 22, ch - 22);
    } else {
      x = clamp(page === report ? right - cw : left, margin, width - cw - margin);
      y = above ? top - gap - ch : bottom + gap;
      tipX = clamp(midX - x, 24, cw - 24);
      tipY = above ? ch : 0;
    }
    card.style.left = px(x);
    card.style.top = px(y);
    card.style.setProperty('--tip-x', px(tipX));
    card.style.setProperty('--tip-y', px(tipY));
  }

  function show(i) {
    if (i < 0) return;
    if (i >= pages.length) { finish(); return; }
    index = i;
    const page = pages[i];
    const intro = page === welcome, last = page === report;
    get('guide-title').textContent = page.title;
    get('guide-copy').textContent = page.text;
    get('guide-status').textContent = intro ? 'KISA REHBER' : last ? 'İSTEĞE BAĞLI' : 'ADIM ' + i + ' / ' + steps.length;
    get('guide-dots').replaceChildren();
    if (!intro && !last) steps.forEach((_, k) => {
      const dot = document.createElement('i');
      dot.className = k + 1 === i ? 'active' : k + 1 < i ? 'past' : '';
      get('guide-dots').append(dot);
    });
    prev.hidden = intro;
    download.hidden = !last;
    next.textContent = intro ? 'Rehberi başlat' : last ? 'Tamamla' : 'Sonraki';
    get('guide-skip').hidden = last;
    card.classList.remove('appear');
    get('guide-body').scrollTop = 0;
    place();
    card.classList.add('appear');
    next.focus({preventScroll:true});
  }
  function start() {
    if (dialog.open || document.querySelector('dialog[open]')) return;
    get('layers').open = false;
    get('dismiss').click();
    dialog.showModal();
    show(0);
    try { localStorage.setItem(storageKey, 'seen'); } catch { /* Özel tarama */ }
  }
  function finish() {
    if (!dialog.open) return;
    cancelAnimationFrame(frame);
    dialog.close();
    launch.focus({preventScroll:true});
  }
  function refresh() {
    if (!dialog.open) return;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(place);
  }
  download.href = get('report-link').href;
  download.addEventListener('click', finish);
  launch.addEventListener('click', start);
  get('guide-skip').addEventListener('click', finish);
  next.addEventListener('click', () => show(index+1));
  prev.addEventListener('click', () => show(index-1));
  dialog.addEventListener('cancel', event => {event.preventDefault();finish()});
  dialog.addEventListener('keydown', event => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (!['Escape','ArrowLeft','ArrowRight'].includes(event.key)) return;
    event.preventDefault();
    event.stopPropagation();
    if (event.key === 'Escape') finish();
    else show(index + (event.key === 'ArrowRight' ? 1 : -1));
  });
  window.addEventListener('resize', refresh);
  window.addEventListener('scroll', refresh, {passive:true});
  let seen = false;
  try { seen = localStorage.getItem(storageKey) === 'seen'; } catch { /* Depolama kapalı */ }
  if (!seen) start();
})();

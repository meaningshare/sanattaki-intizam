/* Suyun donarken genleşmesi (kart: yasa.suyun-donarken-genlesmesi).
 * Sıvıda moleküller sıkışık ve düzensiz; 0 °C'nin altında hidrojen bağlarıyla açık, altıgen bir kafes
 * kurarlar ve aynı kütle ≈ %9 daha fazla yer kaplar (V_buz/V_su = ρ_su/ρ_buz ≈ 1,000/0,917 ≈ 1,09; kart).
 * Sağdaki grafik yoğunluğun sıcaklıkla değişimini gösterir; sıvıdaki en yoğun nokta ≈ 4 °C (kart). */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;

  var RHO_SU = 1.0, RHO_BUZ = 0.917, ORAN = RHO_SU / RHO_BUZ;   // kart değerleri
  var t = C.tuval(kap, 0.5, 300, 460);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var sicaklik = C.kaydirici(den, {
    etiket: "Sıcaklık", min: -10, max: 10, adim: 0.5, deger: 6,
    bicim: function (v) { return C.sayi(v, 1) + " °C"; }
  });
  C.not(kap, "Kafes, buzun (buz Ih) dört yüzlü bağ düzeninin iki boyutlu bir gösterimidir. Sıvı eğrisinin " +
    "biçimi şematiktir: yalnız en yüksek yoğunluğun ≈ 4 °C'de olduğunu gösterir (değerler kartta doğrulama bekliyor).");

  // Bal peteği kafesi (iki atomlu taban): komşular arası uzaklık a
  var molekuller = [], baglar = [], kurulduW = 0;
  function kur() {
    molekuller = []; baglar = [];
    var kw = t.W * 0.4, kh = t.H * 0.78;
    var a = Math.max(14, kw / 9), r = a * 0.4;
    var dx = a * Math.sqrt(3), ustSinir = kh * 0.66;
    var noktalar = [];
    for (var j = 0; j * 1.5 * a <= ustSinir; j++) {
      for (var i = -j; i * dx < kw + dx; i++) {
        var x = i * dx + j * dx / 2, y = j * 1.5 * a;
        [[x, y], [x, y + a]].forEach(function (q) {
          if (q[0] >= r && q[0] <= kw - r && q[1] <= ustSinir) noktalar.push(q);
        });
      }
    }
    noktalar.forEach(function (q) {
      molekuller.push({ kx: q[0], ky: q[1] + r, x: r + Math.random() * (kw - 2 * r), y: 0, vx: 0, vy: 0,
                        aci: Math.random() * 6.3 });
    });
    for (var m = 0; m < molekuller.length; m++)
      for (var n = m + 1; n < molekuller.length; n++) {
        var u = Math.hypot(molekuller[m].kx - molekuller[n].kx, molekuller[m].ky - molekuller[n].ky);
        if (u < a * 1.05) baglar.push([m, n]);
      }
    var enY = Math.max.apply(null, molekuller.map(function (q) { return q.ky; }));
    var buzH = enY + r, suH = buzH / ORAN;
    molekuller.forEach(function (q) { q.y = r + Math.random() * (suH - 2 * r); });
    t.kafes = { kw: kw, buzH: buzH, suH: suH, a: a, r: r,
                ara: 0.9 * Math.sqrt(kw * suH / molekuller.length) };
    kurulduW = t.W;
  }

  function ciz() {
    if (kurulduW !== t.W) kur();
    var ctx = t.ctx, K = t.kafes, T = sicaklik.deger(), donmus = T <= 0;
    C.temizle(t);
    var ox = 24, taban = t.H - 30;
    var seviye = donmus ? K.buzH : K.suH;
    // kap
    ctx.save();
    ctx.fillStyle = donmus ? "rgba(173,216,240,0.35)" : "rgba(80,150,220,0.18)";
    ctx.fillRect(ox, taban - seviye, K.kw, seviye);
    ctx.strokeStyle = R.metin;
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(ox, taban - K.buzH - 40); ctx.lineTo(ox, taban); ctx.lineTo(ox + K.kw, taban); ctx.lineTo(ox + K.kw, taban - K.buzH - 40); ctx.stroke();
    // su seviyesi işaretleri
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = R.soluk;
    ctx.lineWidth = 1;
    [[K.suH, "sıvı: %100"], [K.buzH, "buz: %" + Math.round(ORAN * 100)]].forEach(function (s) {
      ctx.beginPath(); ctx.moveTo(ox + K.kw, taban - s[0]); ctx.lineTo(ox + K.kw + 14, taban - s[0]); ctx.stroke();
      C.yazi(ctx, s[1], ox + K.kw + 16, taban - s[0] + 4, { boyut: 11, renk: R.soluk });
    });
    ctx.restore();
    // hidrojen bağları (buzda)
    if (donmus) {
      ctx.save();
      ctx.strokeStyle = "rgba(37,99,201,0.45)";
      ctx.setLineDash([2, 3]);
      baglar.forEach(function (b) {
        var m = molekuller[b[0]], n = molekuller[b[1]];
        ctx.beginPath(); ctx.moveTo(ox + m.x, taban - m.y); ctx.lineTo(ox + n.x, taban - n.y); ctx.stroke();
      });
      ctx.restore();
    }
    // moleküller: O kırmızı, iki H açık
    molekuller.forEach(function (m) {
      var x = ox + m.x, y = taban - m.y, r = K.a * 0.28;
      ctx.fillStyle = "#e4e7ec";
      for (var h = -1; h <= 1; h += 2) {
        var aa = m.aci + h * 0.91;
        ctx.beginPath(); ctx.arc(x + Math.cos(aa) * r * 1.2, y + Math.sin(aa) * r * 1.2, r * 0.55, 0, 2 * Math.PI); ctx.fill();
      }
      ctx.fillStyle = R.kirmizi;
      ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill();
    });

    // yoğunluk grafiği
    var gx = t.W * 0.56, gw = t.W * 0.41;
    var ust = 28, h1 = (t.H - 90) * 0.55;
    var d = C.eksen(ctx, { x: gx, y: ust, w: gw, h: h1 }, { x0: -10, x1: 10, y0: 0.9, y1: 1.01 },
      { baslik: "Yoğunluk (g/cm³)", xAd: "°C" });
    C.egri(ctx, d, [[-10, RHO_BUZ], [0, RHO_BUZ]], R.mavi, 2.5);
    C.egri(ctx, d, [[0, RHO_BUZ], [0, RHO_SU]], R.gri, 1, [3, 3]);
    var sivi = [];
    for (var i = 0; i <= 50; i++) { var tt = i / 5; sivi.push([tt, RHO_SU - 8e-6 * (tt - 4) * (tt - 4)]); }
    C.egri(ctx, d, sivi, R.kirmizi, 2.5);
    C.yazi(ctx, "buz ≈ 0,917", gx + 6, d(0, RHO_BUZ)[1] - 6, { boyut: 11, renk: R.mavi });
    C.yazi(ctx, "su ≈ 1,000", gx + gw - 6, d(0, RHO_SU)[1] + 16, { boyut: 11, renk: R.kirmizi, hiza: "right" });
    var nk = donmus ? d(T, RHO_BUZ) : d(T, RHO_SU - 8e-6 * (T - 4) * (T - 4));
    ctx.fillStyle = R.metin; ctx.beginPath(); ctx.arc(nk[0], nk[1], 5, 0, 2 * Math.PI); ctx.fill();
    // büyütülmüş sıvı eğrisi
    var y2 = ust + h1 + 44;
    var d2 = C.eksen(ctx, { x: gx, y: y2, w: gw, h: t.H - y2 - 26 }, { x0: 0, x1: 10, y0: 0.99965, y1: 1.00003 },
      { baslik: "Sıvı su, büyütülmüş (şematik)", xAd: "°C" });
    C.egri(ctx, d2, sivi, R.kirmizi, 2.2);
    var tepe = d2(4, RHO_SU);
    C.yazi(ctx, "en yoğun ≈ 4 °C", tepe[0], tepe[1] + 16, { hiza: "center", boyut: 11, renk: R.kirmizi });
    if (!donmus) { var n2 = d2(Math.min(T, 10), RHO_SU - 8e-6 * (T - 4) * (T - 4)); ctx.fillStyle = R.metin; ctx.beginPath(); ctx.arc(n2[0], n2[1], 4.5, 0, 2 * Math.PI); ctx.fill(); }

    okuma.innerHTML = donmus
      ? "<b>Buz: açık altıgen kafes.</b> Aynı kütle ≈ %" + Math.round((ORAN - 1) * 100) + " daha fazla yer kaplar; buz suda yüzer, kapalı kabı çatlatabilir."
      : "<b>Sıvı su: sıkışık ve düzensiz.</b> " + (T < 4 ? "4 °C'nin altında soğudukça hafifçe genleşmeye başlar." : "Soğudukça büzülür; en yoğun hâli ≈ 4 °C'dedir.");
  }

  function adim(dt) {
    if (kurulduW !== t.W) kur();
    var K = t.kafes, T = sicaklik.deger(), donmus = T <= 0;
    var hareket = donmus ? 0 : 18 + 4 * T;
    molekuller.forEach(function (m) {
      if (donmus) {
        m.x += (m.kx - m.x) * Math.min(1, dt * 3);
        m.y += (m.ky - m.y) * Math.min(1, dt * 3);
        m.aci += (Math.PI / 2 - m.aci) * Math.min(1, dt * 2);
      } else {
        m.vx += (Math.random() - 0.5) * hareket * 6 * dt;
        m.vy += (Math.random() - 0.5) * hareket * 6 * dt;
        m.vx *= 0.96; m.vy *= 0.96;
        m.x += m.vx * dt * 4; m.y += m.vy * dt * 4;
        m.aci += (Math.random() - 0.5) * dt * 6;
        var r = K.r;
        if (m.x < r) { m.x = r; m.vx = Math.abs(m.vx); }
        if (m.x > K.kw - r) { m.x = K.kw - r; m.vx = -Math.abs(m.vx); }
        if (m.y < r) { m.y = r; m.vy = Math.abs(m.vy) * 0.5; }
        if (m.y > K.suH - r) { m.y = K.suH - r; m.vy = -Math.abs(m.vy); }
      }
    });
    if (!donmus) {                               // basit itme: moleküller üst üste binmesin
      var en = K.ara;
      for (var i = 0; i < molekuller.length; i++)
        for (var j = i + 1; j < molekuller.length; j++) {
          var a = molekuller[i], b = molekuller[j], dx = b.x - a.x, dy = b.y - a.y, u = Math.hypot(dx, dy) || 0.01;
          if (u < en) { var f = (en - u) / 2; dx /= u; dy /= u; a.x -= dx * f; a.y -= dy * f; b.x += dx * f; b.y += dy * f; }
        }
    }
    ciz();
  }

  t.yenidenCiz = ciz;
  C.dongu(den, kap, adim);
})();

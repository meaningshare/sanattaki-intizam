/* Bloch denklemleri ve relaksasyon (kart: yasa.bloch-denklemleri).
 * 90° darbesinden sonra: M_z(t) = M₀(1 − e^(−t/T1)), |M_xy(t)| = M₀ e^(−t/T2) ve M_xy presesyon yapar.
 * Mıknatıslanmanın ucu, dengeye (B₀ yönü) dönen bir sarmal çizer. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;

  var GORSEL_TUR = 1.5;   // görsel presesyon: saniyede 1,2 tur (şematik)
  var t = C.tuval(kap, 0.5, 280, 460);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var zaman = 0, iz = [];
  function sifirla() { zaman = 0; iz = []; }
  var T1 = C.kaydirici(den, {
    etiket: "T1 (boyuna)", min: 0.3, max: 4, adim: 0.05, deger: 2,
    bicim: function (v) { return C.sayi(v, 2) + " s"; },
    degisti: function (v) { if (T2.deger() > 2 * v) T2.ayarla(2 * v); sifirla(); }
  });
  var T2 = C.kaydirici(den, {
    etiket: "T2 (enine)", min: 0.05, max: 3, adim: 0.05, deger: 0.9,
    bicim: function (v) { return C.sayi(v, 2) + " s"; },
    degisti: function (v) { if (v > 2 * T1.deger()) T2.ayarla(2 * T1.deger()); sifirla(); }
  });
  C.dugme(den, "90° darbe", sifirla);
  C.not(kap, "Süreler ve presesyon hızı şematiktir (gerçek presesyon MHz düzeyindedir). T2, T1'in iki katını " +
    "geçemez (kart: T2 ≤ 2T1); dokularda T2 çoğunlukla T1'den çok kısadır.");

  function m(tt) {
    var a = 2 * Math.PI * GORSEL_TUR * tt, e2 = Math.exp(-tt / T2.deger());
    return [e2 * Math.cos(a), e2 * Math.sin(a), 1 - Math.exp(-tt / T1.deger())];
  }

  function ciz() {
    var ctx = t.ctx;
    C.temizle(t);
    var olcek = Math.min(t.W * 0.21, t.H * 0.34);
    var p = C.izdusum(t.W * 0.25, t.H * 0.66, olcek, -0.6, 0.38);
    var o = p(0, 0, 0);
    // xy düzlemi
    ctx.save();
    ctx.strokeStyle = R.cizgi;
    ctx.beginPath();
    for (var k = 0; k <= 72; k++) {
      var a = k / 72 * 2 * Math.PI, q = p(Math.cos(a), Math.sin(a), 0);
      if (k === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]);
    }
    ctx.stroke();
    ctx.restore();
    var z = p(0, 0, 1.35);
    C.ok(ctx, o[0], o[1], z[0], z[1], R.mavi, 2);
    C.yazi(ctx, "B₀ (z)", z[0] + 6, z[1] + 4, { renk: R.mavi, kalin: true });
    var mz0 = p(0, 0, 1);
    C.yazi(ctx, "M₀", mz0[0] - 26, mz0[1] + 4, { renk: R.soluk, boyut: 12 });
    // sarmal iz
    ctx.save();
    ctx.strokeStyle = "rgba(192,57,43,0.45)";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    iz.forEach(function (v, i) { var q = p(v[0], v[1], v[2]); if (i === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]); });
    ctx.stroke();
    ctx.restore();
    var v = m(zaman), u = p(v[0], v[1], v[2]), g = p(v[0], v[1], 0), dz = p(0, 0, v[2]);
    // bileşenlerin izdüşümü
    ctx.save();
    ctx.setLineDash([3, 3]);
    ctx.strokeStyle = R.gri;
    ctx.beginPath(); ctx.moveTo(u[0], u[1]); ctx.lineTo(g[0], g[1]); ctx.moveTo(u[0], u[1]); ctx.lineTo(dz[0], dz[1]); ctx.stroke();
    ctx.restore();
    C.ok(ctx, o[0], o[1], g[0], g[1], R.turuncu, 2);
    C.ok(ctx, o[0], o[1], u[0], u[1], R.kirmizi, 3.5);
    C.yazi(ctx, "M", u[0] + 6, u[1] - 6, { renk: R.kirmizi, kalin: true, boyut: 14 });

    // grafik
    var son = Math.max(5 * T1.deger(), 4);
    var gx = t.W * 0.53, gw = t.W * 0.44;
    var d = C.eksen(ctx, { x: gx, y: 28, w: gw, h: t.H - 70 }, { x0: 0, x1: son, y0: 0, y1: 1.05 },
      { baslik: "Mıknatıslanmanın bileşenleri", xAd: "zaman (s)", yAd: "M₀" });
    var vz = [], vxy = [];
    for (var i = 0; i <= 240; i++) {
      var tt = i / 240 * son;
      vz.push([tt, 1 - Math.exp(-tt / T1.deger())]);
      vxy.push([tt, Math.exp(-tt / T2.deger())]);
    }
    C.egri(ctx, d, vz, R.yesil, 2.2);
    C.egri(ctx, d, vxy, R.turuncu, 2.2);
    var kz = d(Math.min(zaman, son), 1 - Math.exp(-zaman / T1.deger()));
    var kx = d(Math.min(zaman, son), Math.exp(-zaman / T2.deger()));
    ctx.fillStyle = R.yesil; ctx.beginPath(); ctx.arc(kz[0], kz[1], 4.5, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = R.turuncu; ctx.beginPath(); ctx.arc(kx[0], kx[1], 4.5, 0, 2 * Math.PI); ctx.fill();
    C.yazi(ctx, "M_z: T1 ile toparlanır", gx + gw - 8, 46, { hiza: "right", renk: R.yesil, kalin: true, boyut: 12 });
    C.yazi(ctx, "|M_xy|: T2 ile söner", gx + gw - 8, 64, { hiza: "right", renk: R.turuncu, kalin: true, boyut: 12 });

    okuma.innerHTML = "<b>t = " + C.sayi(zaman, 2) + " s · M_z = " + C.sayi(v[2], 2) + " M₀ · |M_xy| = " +
      C.sayi(Math.exp(-zaman / T2.deger()), 2) + " M₀</b> · Enine düzen önce dağılır (T2), boyuna denge sonra kurulur (T1).";
  }

  t.yenidenCiz = ciz;
  C.dongu(den, kap, function (dt) {
    zaman += dt;
    if (zaman > Math.max(5 * T1.deger(), 4) + 1) sifirla();
    iz.push(m(zaman));
    if (iz.length > 1500) iz.shift();
    ciz();
  });
})();

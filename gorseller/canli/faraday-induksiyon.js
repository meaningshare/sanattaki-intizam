/* Faraday indüksiyon yasası: ℰ = −dΦ/dt (kart: yasa.faraday-induksiyon).
 * Enine düzleme yatırılmış mıknatıslanma döner; bobinden geçen akı Φ ∝ M cos(ωt) e^(−t/T2) değişir
 * ve bobinde ℰ = −dΦ/dt gerilimi doğar: MR sinyali (serbest indüksiyon sönümü, FID). */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;

  var PENCERE = 6;
  var t = C.tuval(kap, 0.48, 280, 440);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var zaman = 0;
  var hiz = C.kaydirici(den, {
    etiket: "Dönme hızı", min: 0.3, max: 2.5, adim: 0.05, deger: 1,
    bicim: function (v) { return C.sayi(v, 2) + " tur/s"; }, degisti: function () { zaman = 0; }
  });
  var sonum = C.kaydirici(den, {
    etiket: "Sönüm süresi T2", min: 0.5, max: 12, adim: 0.1, deger: 2.5,
    bicim: function (v) { return C.sayi(v, 1) + " s"; }, degisti: function () { zaman = 0; }
  });
  C.dugme(den, "Yeniden uyar (90° darbe)", function () { zaman = 0; });
  C.not(kap, "Hızlar şematiktir; gerçekte mıknatıslanma Larmor frekansında (MHz) döner. Dönme hızlandıkça akı " +
    "daha hızlı değişir ve gerilim büyür; eksi işareti Lenz kuralıdır.");

  function aki(tt) { var w = 2 * Math.PI * hiz.deger(); return Math.cos(w * tt) * Math.exp(-tt / sonum.deger()); }
  function emk(tt) {
    var w = 2 * Math.PI * hiz.deger(), T2 = sonum.deger(), e = Math.exp(-tt / T2);
    return w * Math.sin(w * tt) * e + Math.cos(w * tt) * e / T2;   // −dΦ/dt
  }

  function ciz() {
    var ctx = t.ctx;
    C.temizle(t);
    var solW = t.W * 0.42;
    var cx = solW * 0.42, cy = t.H * 0.5, r = Math.min(solW * 0.3, t.H * 0.32);
    // mıknatıslanma (dönen ok)
    var w = 2 * Math.PI * hiz.deger(), gen = Math.exp(-zaman / sonum.deger());
    var a = w * zaman;
    ctx.save();
    ctx.strokeStyle = R.cizgi;
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, 2 * Math.PI); ctx.stroke();
    ctx.restore();
    var ux = cx + r * gen * Math.cos(a), uy = cy - r * gen * Math.sin(a);
    C.ok(ctx, cx, cy, ux, uy, R.kirmizi, 4);
    C.yazi(ctx, "M_xy", ux + 6, uy - 6, { renk: R.kirmizi, kalin: true });
    // akıya katkı veren bileşen (bobin ekseni yatay)
    C.ok(ctx, cx, cy + r + 18, cx + r * gen * Math.cos(a), cy + r + 18, R.turuncu, 2.5);
    C.yazi(ctx, "bobinden geçen akı Φ", cx - r, cy + r + 38, { renk: R.turuncu, boyut: 12 });
    // bobin (kenardan görünüş)
    var bx = solW * 0.86, e = emk(zaman) / (2 * Math.PI * 2.5);
    ctx.save();
    var parlak = Math.min(1, Math.abs(e));
    ctx.strokeStyle = e >= 0 ? "rgba(37,99,201," + (0.35 + 0.65 * parlak) + ")" : "rgba(192,57,43," + (0.35 + 0.65 * parlak) + ")";
    ctx.lineWidth = 3;
    for (var k = 0; k < 6; k++) {
      ctx.beginPath();
      ctx.ellipse(bx + (k - 2.5) * 7, cy, 9, r * 0.9, 0, 0, 2 * Math.PI);
      ctx.stroke();
    }
    ctx.restore();
    C.yazi(ctx, "alıcı bobin", bx, cy + r + 10, { hiza: "center", renk: R.soluk, boyut: 12 });
    C.yazi(ctx, e >= 0 ? "+" : "−", bx + 30, cy - r * 0.6, { kalin: true, boyut: 20, renk: e >= 0 ? R.mavi : R.kirmizi });

    // osiloskop
    var gx = solW + 20, gw = t.W - gx - 16;
    var d = C.eksen(ctx, { x: gx, y: 28, w: gw, h: t.H - 64 }, { x0: 0, x1: PENCERE, y0: -1.15, y1: 1.15 },
      { baslik: "Bobindeki gerilim ℰ = −dΦ/dt (MR sinyali)", xAd: "zaman (s)" });
    var olc = 1 / (2 * Math.PI * 2.5 + 1);    // en büyük hızda bile sığsın
    var vf = [], ve = [];
    var son = Math.min(zaman, PENCERE);
    for (var i = 0; i <= 400; i++) {
      var tt = i / 400 * son;
      vf.push([tt, aki(tt)]);
      ve.push([tt, emk(tt) * olc]);
    }
    var sifir = [d(0, 0), d(PENCERE, 0)];
    ctx.save(); ctx.strokeStyle = R.cizgi; ctx.beginPath(); ctx.moveTo(sifir[0][0], sifir[0][1]); ctx.lineTo(sifir[1][0], sifir[1][1]); ctx.stroke(); ctx.restore();
    C.egri(ctx, d, vf, "rgba(194,120,3,0.55)", 1.5, [5, 4]);
    C.egri(ctx, d, ve, R.mavi, 2.2);
    C.yazi(ctx, "ℰ (gerilim)", gx + gw - 8, 46, { hiza: "right", renk: R.mavi, kalin: true, boyut: 12 });
    C.yazi(ctx, "Φ (akı, kesik)", gx + gw - 8, 62, { hiza: "right", renk: R.turuncu, boyut: 12 });

    okuma.innerHTML = "<b>ℰ = −dΦ/dt</b> · Gerilimin genliği dönme hızıyla orantılı büyür ve mıknatıslanma " +
      "sönümlendikçe (T2) azalır: serbest indüksiyon sönümü (FID).";
  }

  t.yenidenCiz = ciz;
  C.dongu(den, kap, function (dt) {
    zaman += dt;
    if (zaman > PENCERE + 1) zaman = 0;
    ciz();
  });
})();

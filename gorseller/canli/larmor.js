/* Larmor presesyonu: ω₀ = γB₀ (kart: yasa.larmor; γ/2π ≈ 42,58 MHz/T kartın değeridir).
 * Beş proton aynı alanda aynı frekansla yalpalar; gradyan açılınca her konum farklı alan, dolayısıyla
 * farklı frekans görür (MR'da konum kodlaması). */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;

  var GAMMA_MHZ = 42.58;          // γ/2π, MHz/T (kart)
  var GORSEL_TUR_T = 0.25;        // görsel hız: 1 T için saniyede 0,25 tur
  var EGIM = 35 * Math.PI / 180;  // spinin alanla yaptığı açı (şematik)
  var N = 5;

  var t = C.tuval(kap, 0.42, 260, 400);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var faz = [0, 0, 0, 0, 0];
  var B0 = C.kaydirici(den, {
    etiket: "Alan B₀", min: 0.5, max: 7, adim: 0.1, deger: 3,
    bicim: function (v) { return C.sayi(v, 1) + " T"; }, degisti: function () { ciz(); }
  });
  var gradyan = C.kutucuk(den, "Gradyan (konuma göre artan alan)", false, function () { ciz(); });
  C.dugme(den, "Fazları eşitle", function () { faz = [0, 0, 0, 0, 0]; ciz(); });
  C.not(kap, "Görsel dönüş gerçeğinden yüz milyonlarca kat yavaşlatıldı; frekansların oranı korunur. " +
    "Gradyan, farkı görünür kılmak için abartıldı (şematik).");

  function alan(i) {
    var b = B0.deger();
    return gradyan.deger() ? b * (1 + 0.12 * (i - 2)) : b;
  }

  function ciz() {
    var ctx = t.ctx;
    C.temizle(t);
    var aralik = t.W / (N + 1.2);
    var olcek = Math.min(aralik * 0.62, t.H * 0.46);
    var tabanY = t.H * 0.72;

    // B₀ oku (sol)
    var bx = aralik * 0.45;
    C.ok(ctx, bx, t.H * 0.9, bx, t.H * 0.1, R.mavi, 3);
    C.yazi(ctx, "B₀", bx + 8, t.H * 0.14, { renk: R.mavi, kalin: true, boyut: 15 });

    for (var i = 0; i < N; i++) {
      var cx = aralik * (1.35 + i);
      var p = C.izdusum(cx, tabanY, olcek, -0.5, 0.32);
      // eksen
      ctx.save();
      ctx.strokeStyle = R.cizgi;
      ctx.setLineDash([4, 4]);
      var a0 = p(0, 0, -0.35), a1 = p(0, 0, 1.25);
      ctx.beginPath(); ctx.moveTo(a0[0], a0[1]); ctx.lineTo(a1[0], a1[1]); ctx.stroke();
      // uç noktasının yolu (koni tabanı)
      ctx.strokeStyle = "#c9b98f";
      ctx.beginPath();
      for (var k = 0; k <= 64; k++) {
        var a = k / 64 * 2 * Math.PI;
        var q = p(Math.sin(EGIM) * Math.cos(a), Math.sin(EGIM) * Math.sin(a), Math.cos(EGIM));
        if (k === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]);
      }
      ctx.stroke();
      ctx.restore();
      // proton
      var o = p(0, 0, 0);
      ctx.save();
      ctx.fillStyle = "#e8d9b5";
      ctx.strokeStyle = "#b89f63";
      ctx.beginPath(); ctx.arc(o[0], o[1], 7, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
      ctx.restore();
      // manyetik moment
      var uc = p(Math.sin(EGIM) * Math.cos(faz[i]), Math.sin(EGIM) * Math.sin(faz[i]), Math.cos(EGIM));
      C.ok(ctx, o[0], o[1], uc[0], uc[1], R.kirmizi, 3);
      // frekans
      var f = GAMMA_MHZ * alan(i);
      C.yazi(ctx, C.sayi(f, 1) + (t.W < 560 ? "" : " MHz"), cx, t.H - 10, { hiza: "center", boyut: 12, renk: R.soluk });
    }
    var b = B0.deger();
    okuma.innerHTML = "<b>f₀ = (γ/2π) · B₀ = 42,58 MHz/T × " + C.sayi(b, 1) + " T = " +
      C.sayi(GAMMA_MHZ * b, 1) + " MHz</b>" +
      (gradyan.deger() ? " · Gradyanla her konumun frekansı farklı: protonlar fazdan çıkar."
                       : " · Aynı alandaki her proton aynı frekansla döner: fazları hep birlikte kalır.");
  }

  t.yenidenCiz = ciz;
  C.dongu(den, kap, function (dt) {
    for (var i = 0; i < N; i++) faz[i] += 2 * Math.PI * GORSEL_TUR_T * alan(i) * dt;
    ciz();
  });
})();

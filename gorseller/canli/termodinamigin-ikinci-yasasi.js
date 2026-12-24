/* Termodinamiğin ikinci yasası (kart: yasa.termodinamigin-ikinci-yasasi). Bölme kalkınca kutunun bir
 * yarısındaki gaz bütün kutuya yayılır; kendiliğinden geri toplanmaz. */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.45, 240, 340);
  var den = C.denetim(kap);
  var N = 140, P = [], zaman = 0, BOLME = 1.6;
  C.dugme(den, "Yeniden başlat", basla);
  C.not(kap, "Moleküller birbirine çarpmadan duvarlardan yansır; hızlar ve sayı şematiktir. Entropi çubuğu, sol-sağ dağılımının düzenleme sayısının logaritmasıdır (en büyük değere oranla).");
  function basla() {
    P = []; zaman = 0;
    for (var i = 0; i < N; i++) {
      var a = Math.random() * 6.283, h = 0.12 + Math.random() * 0.1;
      P.push({ x: 0.02 + Math.random() * 0.46, y: 0.04 + Math.random() * 0.92, vx: h * Math.cos(a), vy: h * Math.sin(a) * 1.6 });
    }
  }
  basla();
  function lnC(n, k) { var s = 0; for (var i = 1; i <= k; i++) s += Math.log((n - k + i) / i); return s; }

  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var bx = 14, by = 34, bw = W * 0.68, bh = H - 56;
    ctx.strokeStyle = R.metin; ctx.lineWidth = 2; ctx.strokeRect(bx, by, bw, bh); ctx.lineWidth = 1;
    if (zaman < BOLME) {
      ctx.strokeStyle = R.kirmizi; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(bx + bw / 2, by); ctx.lineTo(bx + bw / 2, by + bh); ctx.stroke(); ctx.lineWidth = 1;
    }
    var sol = 0;
    P.forEach(function (p) {
      if (p.x < 0.5) sol++;
      ctx.fillStyle = p.x < 0.5 ? R.mavi : R.turuncu;
      ctx.beginPath(); ctx.arc(bx + p.x * bw, by + p.y * bh, 3.2, 0, 7); ctx.fill();
    });
    var S = lnC(N, sol) / lnC(N, N / 2);
    var gx = bx + bw + 30, gh = bh, gw = 30;
    ctx.fillStyle = R.yesil; ctx.globalAlpha = 0.85; ctx.fillRect(gx, by + gh * (1 - S), gw, gh * S); ctx.globalAlpha = 1;
    ctx.strokeStyle = R.cizgi; ctx.strokeRect(gx, by, gw, gh);
    C.yazi(ctx, "entropi", gx + gw / 2, by + gh + 14, { boyut: 12, renk: R.soluk, hiza: "center" });
    C.yazi(ctx, "sol " + sol + " · sağ " + (N - sol), bx, by + bh + 14, { boyut: 12, renk: R.soluk });
    C.yazi(ctx, zaman < BOLME ? "Gaz bir yarıda toplanmış (düşük entropi)" : "Bölme kalktı: gaz yayılıyor, geri toplanmıyor",
      bx, 22, { boyut: 15, kalin: true, en: gx + gw - bx });
  }
  C.dongu(den, kap, function (dt) {
    zaman += dt;
    var sinir = zaman < BOLME ? 0.5 : 1;
    P.forEach(function (p) {
      p.x += p.vx * dt; p.y += p.vy * dt;
      if (p.x < 0.01) { p.x = 0.01; p.vx = Math.abs(p.vx); }
      if (p.x > sinir - 0.01) { p.x = sinir - 0.01; p.vx = -Math.abs(p.vx); }
      if (p.y < 0.02) { p.y = 0.02; p.vy = Math.abs(p.vy); }
      if (p.y > 0.98) { p.y = 0.98; p.vy = -Math.abs(p.vy); }
    });
    ciz();
  });
  t.yenidenCiz = ciz;
})();

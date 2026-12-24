/* Snell yasası (kart: yasa.snell-yasasi). Işık havadan suya geçerken yavaşlar ve normale doğru kırılır.
 * n₁ = 1 (hava), n₂ = 1,33 (su, yaklaşık). Işık atımları suda daha sık aralıklıdır (daha yavaş). */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;
  var t = C.tuval(kap, 0.52, 260, 380);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var N1 = 1, N2 = 1.33, PER = 1 + N2, faz = 0;
  var gel = C.kaydirici(den, {
    etiket: "Geliş açısı θ₁", min: 0, max: 80, adim: 1, deger: 45,
    bicim: function (v) { return v + "°"; }, degisti: function () { ciz(); }
  });
  C.not(kap, "Sarı noktalar eşit zaman aralıklarıyla ilerleyen ışık atımlarıdır; suda ışık 1,33 kat yavaş olduğu için sıklaşırlar. n₂ = 1,33 suyun yaklaşık kırılma indisidir.");

  function ciz() {
    var ctx = t.ctx, W = t.W, H = t.H;
    C.temizle(t);
    var ox = W / 2, oy = H * 0.5, L = Math.min(W, H) * 0.62;
    ctx.fillStyle = "#d8ecf8"; ctx.fillRect(0, oy, W, H - oy);
    C.yazi(ctx, "hava (n = 1)", 12, oy - 10, { boyut: 13, renk: R.soluk });
    C.yazi(ctx, "su (n ≈ 1,33)", 12, H - 12, { boyut: 13, renk: R.soluk });
    ctx.strokeStyle = R.gri; ctx.setLineDash([5, 5]);
    ctx.beginPath(); ctx.moveTo(ox, oy - L * 0.8); ctx.lineTo(ox, oy + L * 0.8); ctx.stroke(); ctx.setLineDash([]);
    var t1 = gel.deger() * Math.PI / 180, t2 = Math.asin(N1 / N2 * Math.sin(t1));
    var ax = ox - L * Math.sin(t1), ay = oy - L * Math.cos(t1);
    var bx = ox + L * Math.sin(t2), by = oy + L * Math.cos(t2);
    ctx.strokeStyle = "#d4a017"; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(ox, oy); ctx.lineTo(bx, by); ctx.stroke(); ctx.lineWidth = 1;
    // atımlar: havada adım d, suda d/1.33
    for (var k = 0; k < 14; k++) {
      var s = ((faz + k * PER / 14) % PER) * L;   // havada L, suda 1,33·L sürelik yol
      var x, y;
      if (s < L) { x = ax + (ox - ax) * s / L; y = ay + (oy - ay) * s / L; }
      else { var u = (s - L) / N2; x = ox + (bx - ox) * u / L; y = oy + (by - oy) * u / L; }
      ctx.fillStyle = "#f4c430"; ctx.beginPath(); ctx.arc(x, y, 4.5, 0, 7); ctx.fill();
    }
    ctx.strokeStyle = R.mor;
    ctx.beginPath(); ctx.arc(ox, oy, 42, -Math.PI / 2 - t1, -Math.PI / 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(ox, oy, 42, Math.PI / 2 - t2, Math.PI / 2); ctx.stroke();
    C.yazi(ctx, "θ₁", ox - 54 * Math.sin(t1 / 2) - 8, oy - 54 * Math.cos(t1 / 2), { boyut: 13, renk: R.mor, kalin: true });
    C.yazi(ctx, "θ₂", ox + 54 * Math.sin(t2 / 2) + 2, oy + 54 * Math.cos(t2 / 2) + 6, { boyut: 13, renk: R.mor, kalin: true });
    C.yazi(ctx, "Yavaş ortama girerken ışık normale yaklaşır", W / 2, 22, { boyut: 15, kalin: true, hiza: "center" });
    okuma.textContent = "θ₁ = " + gel.deger() + "° → θ₂ = " + C.sayi(t2 * 180 / Math.PI, 1) + "°  (1 · sin θ₁ = 1,33 · sin θ₂)";
  }
  C.dongu(den, kap, function (dt) { faz = (faz + dt * 0.25) % PER; ciz(); });
  t.yenidenCiz = ciz;
})();

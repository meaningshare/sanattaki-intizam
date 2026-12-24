/* Boltzmann dağılımı: N₂/N₁ = e^(−ΔE/k_BT) (kart: yasa.boltzmann-dagilimi).
 * İki enerji düzeyi arasında ısıl çevreyle enerji alışverişi yapan parçacıklar. Her parçacık
 * rastgele sıçrar: yukarı sıçrama olasılığı e^(−ΔE/k_BT) ile çarpılmıştır. Sayılar zamanla
 * kuramın verdiği orana oturur (ayrıntılı denge). */
(function () {
  "use strict";
  var C = window.Canli, R = C.renk;
  var kap = document.getElementById("canli");
  if (!kap) return;

  var N = 240;
  var HIZ = 1.6;   // aşağı sıçrama hızı (1/s, şematik)
  var t = C.tuval(kap, 0.46, 260, 420);
  var den = C.denetim(kap);
  var okuma = C.okuma(kap);
  var kT = C.kaydirici(den, {
    etiket: "Sıcaklık  k_BT / ΔE", min: 0.15, max: 4, adim: 0.05, deger: 1,
    bicim: function (v) { return C.sayi(v, 2); }
  });
  C.dugme(den, "Hepsini alt düzeye koy", function () { for (var i = 0; i < N; i++) p[i].ust = false; });
  C.not(kap, "MR'da ΔE, k_BT'nin yanında çok küçüktür; karta göre 310 K'de alt düzeydeki fazlalık " +
    "1,5 T'da ≈ 4,9 × 10⁻⁶, 3 T'da ≈ 9,9 × 10⁻⁶ (milyonda yaklaşık 10). Bu fark 240 parçacıkta görünmez; " +
    "ama 1 mm³ sudaki ≈ 7 × 10¹⁹ protonda ölçülebilir bir mıknatıslanma doğurur. Sıçrama hızları şematiktir.");

  var p = [];
  for (var i = 0; i < N; i++) p.push({ ust: Math.random() < 0.5, x: Math.random(), y: 0, hedefY: 0, rx: Math.random() });
  var ortN2 = N / 2, ortN1 = N / 2;

  function ciz() {
    var ctx = t.ctx, x = 1 / kT.deger();
    C.temizle(t);
    var solW = t.W * 0.58;
    var yUst = t.H * 0.22, yAlt = t.H * 0.78;
    // düzeyler
    ctx.save();
    ctx.strokeStyle = R.metin;
    ctx.lineWidth = 2;
    [yUst, yAlt].forEach(function (y) { ctx.beginPath(); ctx.moveTo(40, y); ctx.lineTo(solW - 10, y); ctx.stroke(); });
    ctx.restore();
    C.yazi(ctx, "E₂", 14, yUst + 5, { kalin: true });
    C.yazi(ctx, "E₁", 14, yAlt + 5, { kalin: true });
    C.ok(ctx, solW - 4, yAlt - 4, solW - 4, yUst + 4, R.soluk, 1.5);
    C.yazi(ctx, "ΔE", solW - 10, (yUst + yAlt) / 2, { hiza: "right", renk: R.soluk });
    // parçacıklar
    var n2 = 0;
    for (var i = 0; i < p.length; i++) {
      var q = p[i];
      var yy = q.y;
      var xx = 48 + q.rx * (solW - 70);
      ctx.fillStyle = q.ust ? R.kirmizi : R.mavi;
      ctx.globalAlpha = 0.85;
      ctx.beginPath(); ctx.arc(xx, yy, 3.4, 0, 2 * Math.PI); ctx.fill();
      if (q.ust) n2++;
    }
    ctx.globalAlpha = 1;
    var n1 = N - n2;
    // çubuklar
    var bx = solW + 30, bw = (t.W - bx - 20) / 2 - 10, taban = t.H - 36, yuk = t.H * 0.62;
    var kuram = Math.exp(-x);
    var kN1 = N / (1 + kuram), kN2 = N - kN1;
    [[n1, kN1, R.mavi, "N₁"], [n2, kN2, R.kirmizi, "N₂"]].forEach(function (c, j) {
      var x0 = bx + j * (bw + 20);
      var h = c[0] / N * yuk;
      ctx.fillStyle = c[2];
      ctx.globalAlpha = 0.75;
      ctx.fillRect(x0, taban - h, bw, h);
      ctx.globalAlpha = 1;
      var hk = c[1] / N * yuk;
      ctx.save();
      ctx.strokeStyle = R.metin;
      ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(x0 - 4, taban - hk); ctx.lineTo(x0 + bw + 4, taban - hk); ctx.stroke();
      ctx.restore();
      C.yazi(ctx, c[3] + " = " + c[0], x0 + bw / 2, taban + 16, { hiza: "center", kalin: true });
    });
    C.yazi(ctx, "kesik çizgi: kuramın beklediği", bx, 18, { boyut: 11, renk: R.soluk });
    okuma.innerHTML = "<b>Kuram: N₂/N₁ = e^(−ΔE/k_BT) = " + C.sayi(kuram, 3) + "</b> · sayılan (zaman ortalaması): " +
      C.sayi(ortN2 / Math.max(ortN1, 1), 3) + " · Sıcaklık arttıkça üst düzey dolar; düştükçe parçacıklar alt düzeye toplanır.";
  }

  function adim(dt) {
    var x = 1 / kT.deger();
    var yUst = t.H * 0.22, yAlt = t.H * 0.78;
    var asagi = HIZ * dt, yukari = HIZ * Math.exp(-x) * dt;
    var n2 = 0;
    for (var i = 0; i < p.length; i++) {
      var q = p[i];
      if (q.ust) { if (Math.random() < asagi) q.ust = false; }
      else if (Math.random() < yukari) q.ust = true;
      if (q.ust) n2++;
      q.hedefY = (q.ust ? yUst : yAlt) - 5 - ((i * 7919) % 11);
      if (!q.y) q.y = q.hedefY;
      q.y += (q.hedefY - q.y) * Math.min(1, dt * 8);
    }
    var a = Math.min(1, dt * 0.8);
    ortN2 += (n2 - ortN2) * a;
    ortN1 += ((N - n2) - ortN1) * a;
    ciz();
  }

  t.yenidenCiz = ciz;
  C.dongu(den, kap, adim);
})();

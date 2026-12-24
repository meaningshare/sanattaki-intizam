/* Sanattaki İntizam — canlı görseller için ortak yardımcılar (K-030).
 *
 * Her yasa sayfası (maddi/<ad>.html) önce bu dosyayı, sonra kendi görselini yükler:
 * gorseller/canli/<kart dosyasının adı>.js (ör. larmor.js). Görsel, sayfadaki #canli kutusuna çizer.
 * Kurallar: sayısal değerler yalnız yasa kartından (kaynaklı) alınır; şematik olan her şey
 * görselin altında "şematik" diye belirtilir. Kütüphane yok; düz JavaScript ve <canvas>.
 */
(function () {
  "use strict";
  var C = (window.Canli = {});

  C.renk = {
    metin: "#25221c", soluk: "#6b7280", cizgi: "#d9cfb8", zemin: "#fffdf8",
    mavi: "#2563c9", kirmizi: "#c0392b", yesil: "#1e8449", turuncu: "#c27803",
    mor: "#6d28d9", gri: "#9a9a9a", acik: "#efe7d4"
  };

  /* Kabın genişliğine uyan, yüksek çözünürlüklü tuval. oran = yükseklik / genişlik. */
  C.tuval = function (kap, oran, enAz, enCok) {
    var cv = document.createElement("canvas");
    cv.className = "canli-tuval";
    kap.appendChild(cv);
    var ctx = cv.getContext("2d");
    var t = { cv: cv, ctx: ctx, W: 0, H: 0 };
    function boyut() {
      var w = Math.max(280, kap.clientWidth || 640);
      if (w === t.W) return;
      var h = Math.round(w * oran);
      if (enAz) h = Math.max(enAz, h);
      if (enCok) h = Math.min(enCok, h);
      var r = window.devicePixelRatio || 1;
      cv.width = Math.round(w * r);
      cv.height = Math.round(h * r);
      cv.style.width = w + "px";
      cv.style.height = h + "px";
      ctx.setTransform(r, 0, 0, r, 0, 0);
      t.W = w;
      t.H = h;
      if (t.yenidenCiz) t.yenidenCiz();
    }
    boyut();
    if (window.ResizeObserver) new ResizeObserver(boyut).observe(kap);
    return t;
  };

  C.denetim = function (kap) {
    var d = document.createElement("div");
    d.className = "canli-denetim";
    kap.appendChild(d);
    return d;
  };

  C.not = function (kap, metin) {
    var p = document.createElement("p");
    p.className = "canli-not";
    p.textContent = metin;
    kap.appendChild(p);
    return p;
  };

  C.okuma = function (kap) {
    var p = document.createElement("div");
    p.className = "canli-okuma";
    kap.appendChild(p);
    return p;
  };

  /* Kaydırıcı: { etiket, min, max, adim, deger, bicim(v), degisti(v) } */
  C.kaydirici = function (ana, o) {
    var l = document.createElement("label");
    l.className = "canli-kaydirici";
    var ad = document.createElement("span");
    ad.textContent = o.etiket;
    var g = document.createElement("input");
    g.type = "range";
    g.min = o.min;
    g.max = o.max;
    g.step = o.adim;
    g.value = o.deger;
    var c = document.createElement("output");
    function yaz() { c.textContent = o.bicim ? o.bicim(+g.value) : g.value; }
    g.addEventListener("input", function () { yaz(); if (o.degisti) o.degisti(+g.value); });
    yaz();
    l.appendChild(ad);
    l.appendChild(g);
    l.appendChild(c);
    ana.appendChild(l);
    return {
      deger: function () { return +g.value; },
      ayarla: function (v) { g.value = v; yaz(); }
    };
  };

  C.dugme = function (ana, yazi, fn) {
    var b = document.createElement("button");
    b.type = "button";
    b.textContent = yazi;
    b.addEventListener("click", fn);
    ana.appendChild(b);
    return b;
  };

  C.kutucuk = function (ana, yazi, deger, fn) {
    var l = document.createElement("label");
    l.className = "canli-kutucuk";
    var g = document.createElement("input");
    g.type = "checkbox";
    g.checked = !!deger;
    g.addEventListener("change", function () { if (fn) fn(g.checked); });
    l.appendChild(g);
    l.appendChild(document.createTextNode(" " + yazi));
    ana.appendChild(l);
    return { deger: function () { return g.checked; } };
  };

  /* Canlandırma döngüsü: adim(dt) her karede çağrılır (dt saniye). Görünmezken durur;
     "hareketi azalt" tercihinde duraklatılmış başlar. */
  C.dongu = function (ana, kap, adim) {
    var son = null, calisiyor = false, gorunur = true;
    var az = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var b = C.dugme(ana, "", function () { if (calisiyor) durdur(); else oynat(); });
    b.className = "canli-oynat";
    function kare(zaman) {
      if (!calisiyor) return;
      var dt = son === null ? 0 : Math.min(0.05, (zaman - son) / 1000);
      son = zaman;
      if (gorunur) adim(dt);
      window.requestAnimationFrame(kare);
    }
    function oynat() {
      if (calisiyor) return;
      calisiyor = true;
      son = null;
      b.textContent = "❚❚ Durdur";
      window.requestAnimationFrame(kare);
    }
    function durdur() {
      calisiyor = false;
      b.textContent = "▶ Oynat";
    }
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (g) { gorunur = g[0].isIntersecting; }).observe(kap);
    }
    adim(0);
    if (az) durdur(); else oynat();
    return { oynat: oynat, durdur: durdur, calisiyor: function () { return calisiyor; } };
  };

  /* Çizim yardımcıları */
  C.ok = function (ctx, x1, y1, x2, y2, renk, kalinlik) {
    var k = kalinlik || 2;
    ctx.save();
    ctx.strokeStyle = renk;
    ctx.fillStyle = renk;
    ctx.lineWidth = k;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
    var a = Math.atan2(y2 - y1, x2 - x1), u = 6 + 2.2 * k;
    if (Math.hypot(x2 - x1, y2 - y1) > u * 0.8) {
      ctx.beginPath();
      ctx.moveTo(x2, y2);
      ctx.lineTo(x2 - u * Math.cos(a - 0.38), y2 - u * Math.sin(a - 0.38));
      ctx.lineTo(x2 - u * Math.cos(a + 0.38), y2 - u * Math.sin(a + 0.38));
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  };

  C.yazi = function (ctx, s, x, y, o) {
    o = o || {};
    ctx.save();
    ctx.fillStyle = o.renk || C.renk.metin;
    var boyut = o.boyut || 13, hiza = o.hiza || "left";
    function yaz() { ctx.font = (o.kalin ? "600 " : "") + boyut + "px system-ui, -apple-system, 'Segoe UI', sans-serif"; }
    yaz();
    // Dar ekranda tuvale sığmayan yazı küçültülür (en az 9 px)
    var Wc = ctx.canvas.clientWidth || ctx.canvas.width / (window.devicePixelRatio || 1);
    var yer = hiza === "center" ? 2 * Math.min(x, Wc - x) - 8 : hiza === "right" ? x - 4 : Wc - x - 4;
    if (o.en) yer = Math.min(yer, o.en);           // çağıranın verdiği en büyük genişlik
    var en = ctx.measureText(s).width;
    if (yer > 40 && en > yer) { boyut = Math.max(9, Math.floor(boyut * yer / en)); yaz(); }
    ctx.textAlign = hiza;
    ctx.textBaseline = o.taban || "alphabetic";
    ctx.fillText(s, x, y);
    ctx.restore();
  };

  C.temizle = function (t) {
    t.ctx.clearRect(0, 0, t.W, t.H);
  };

  /* Eğik bakışlı 3B izdüşüm: z yukarı. aci: z ekseni çevresinde bakış açısı, yukseklik: kameranın
     yükselme açısı (radyan). Dönüş: f(x, y, z) → [ekranX, ekranY, derinlik]. */
  C.izdusum = function (cx, cy, olcek, aci, yukseklik) {
    var ca = Math.cos(aci), sa = Math.sin(aci), ce = Math.cos(yukseklik), se = Math.sin(yukseklik);
    return function (x, y, z) {
      var x1 = x * ca - y * sa;
      var y1 = x * sa + y * ca;
      return [cx + olcek * x1, cy - olcek * (z * ce + y1 * se), y1 * ce - z * se];
    };
  };

  /* Basit çizgi grafiği: veri [[x, y], ...]; alan {x, y, w, h}; aralık {x0, x1, y0, y1} */
  C.eksen = function (ctx, a, r, o) {
    o = o || {};
    ctx.save();
    ctx.strokeStyle = C.renk.cizgi;
    ctx.lineWidth = 1;
    ctx.strokeRect(a.x, a.y, a.w, a.h);
    if (o.baslik) C.yazi(ctx, o.baslik, a.x, a.y - 6, { boyut: 12, kalin: true });
    if (o.xAd) C.yazi(ctx, o.xAd, a.x + a.w, a.y + a.h + 14, { boyut: 11, renk: C.renk.soluk, hiza: "right" });
    if (o.yAd) C.yazi(ctx, o.yAd, a.x + 4, a.y + 13, { boyut: 11, renk: C.renk.soluk });
    ctx.restore();
    return function (x, y) {
      return [a.x + (x - r.x0) / (r.x1 - r.x0) * a.w, a.y + a.h - (y - r.y0) / (r.y1 - r.y0) * a.h];
    };
  };

  C.egri = function (ctx, d, veri, renk, kalinlik, kesik) {
    ctx.save();
    ctx.strokeStyle = renk;
    ctx.lineWidth = kalinlik || 2;
    if (kesik) ctx.setLineDash(kesik);
    ctx.beginPath();
    for (var i = 0; i < veri.length; i++) {
      var p = d(veri[i][0], veri[i][1]);
      if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
    }
    ctx.stroke();
    ctx.restore();
  };

  C.sayi = function (x, basamak) {
    return x.toFixed(basamak === undefined ? 2 : basamak).replace(".", ",");
  };
})();

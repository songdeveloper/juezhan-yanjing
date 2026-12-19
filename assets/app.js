/* 决战燕京城 · 阅读器脚本
   偏好键沿用锈墟站：xiuxu-theme / xiuxu-font-size
   字体另存 yj-face（song | hei | kai）           */

(function () {
  var HTML = document.documentElement;

  /* ---------- 主题 ---------- */
  function getTheme() {
    var t = null;
    try { t = localStorage.getItem('xiuxu-theme'); } catch (e) {}
    if (t !== 'dark' && t !== 'light') {
      t = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    return t;
  }
  function applyTheme(t) {
    HTML.setAttribute('data-theme', t);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', t === 'dark' ? '#161a17' : '#e3f1df');
    var btn = document.getElementById('themeToggle');
    if (btn) {
      btn.textContent = t === 'dark' ? '☀' : '☾';
      btn.title = t === 'dark' ? '切换到浅色模式' : '切换到深色模式';
      btn.setAttribute('aria-label', btn.title);
    }
  }
  applyTheme(getTheme());

  /* ---------- 字号 ---------- */
  var FS_MIN = 15, FS_MAX = 24, FS_DEF = 18;
  function getSize() {
    var v = parseInt(localStorage.getItem('xiuxu-font-size'), 10);
    if (!(v >= FS_MIN && v <= FS_MAX)) v = FS_DEF;
    return v;
  }
  function applySize(v) {
    v = Math.max(FS_MIN, Math.min(FS_MAX, Math.round(v)));
    HTML.style.setProperty('--reading-size', v + 'px');
    try { localStorage.setItem('xiuxu-font-size', String(v)); } catch (e) {}
    var dec = document.getElementById('fontDec'), inc = document.getElementById('fontInc');
    if (dec) dec.disabled = v <= FS_MIN;
    if (inc) inc.disabled = v >= FS_MAX;
    return v;
  }
  applySize(getSize());

  /* ---------- 字体 ---------- */
  var FACES = ['song', 'hei', 'kai'];
  var FACE_NAME = { song: '宋体', hei: '黑体', kai: '楷体' };
  function getFace() {
    var f = null;
    try { f = localStorage.getItem('yj-face'); } catch (e) {}
    return FACES.indexOf(f) >= 0 ? f : 'song';
  }
  function applyFace(f) {
    HTML.setAttribute('data-face', f);
    var b = document.getElementById('faceBtn');
    if (b) {
      b.textContent = FACE_NAME[f];
      b.title = '切换字体（当前：' + FACE_NAME[f] + '）';
    }
    try { localStorage.setItem('yj-face', f); } catch (e) {}
  }
  applyFace(getFace());

  /* ---------- 绑定 ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    applyTheme(getTheme());
    applySize(getSize());
    applyFace(getFace());

    var tg = document.getElementById('themeToggle');
    if (tg) tg.addEventListener('click', function () {
      var next = HTML.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem('xiuxu-theme', next); } catch (e) {}
      applyTheme(next);
    });

    var dec = document.getElementById('fontDec'), inc = document.getElementById('fontInc');
    if (dec) dec.addEventListener('click', function () { applySize(getSize() - 1); });
    if (inc) inc.addEventListener('click', function () { applySize(getSize() + 1); });

    var fb = document.getElementById('faceBtn');
    if (fb) fb.addEventListener('click', function () {
      var i = (FACES.indexOf(getFace()) + 1) % FACES.length;
      applyFace(FACES[i]);
    });

    /* 阅读进度 */
    var bar = document.getElementById('progress');
    if (bar) {
      var onScroll = function () {
        var h = document.documentElement.scrollHeight - window.innerHeight;
        var p = h > 0 ? (window.scrollY / h) * 100 : 0;
        bar.style.width = Math.min(100, Math.max(0, p)) + '%';
      };
      window.addEventListener('scroll', onScroll, { passive: true });
      window.addEventListener('resize', onScroll);
      onScroll();
    }

    /* 键盘左右翻章 */
    var prev = document.getElementById('prevLink');
    var next = document.getElementById('nextLink');
    document.addEventListener('keydown', function (e) {
      if (e.target && /INPUT|TEXTAREA/.test(e.target.tagName)) return;
      if (e.key === 'ArrowLeft' && prev) location.href = prev.getAttribute('href');
      if (e.key === 'ArrowRight' && next) location.href = next.getAttribute('href');
    });
  });
})();

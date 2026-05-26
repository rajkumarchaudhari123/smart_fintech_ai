/* SmartFund AI — Main JavaScript */

// ─── ANIMATED COUNTERS (used on home page) ────────────────────────────────────
document.querySelectorAll('[data-count]').forEach(el => {
  const target   = +el.dataset.count;
  const prefix   = el.dataset.prefix || '';
  const suffix   = el.dataset.suffix || '';
  const duration = 2200;
  let started = false;

  const obs = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting || started) return;
    started = true;
    obs.disconnect();
    let start = null;
    const step = ts => {
      if (!start) start = ts;
      const progress = Math.min((ts - start) / duration, 1);
      const ease = 1 - Math.pow(1 - progress, 3); // cubic ease-out
      el.textContent = prefix + Math.floor(ease * target).toLocaleString() + suffix;
      if (progress < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, { threshold: 0.3 });

  obs.observe(el);
});

// ─── PROGRESS BAR ANIMATION ───────────────────────────────────────────────────
const animateBars = () => {
  document.querySelectorAll('.progress-fill[data-width]').forEach(el => {
    const w = +el.dataset.width;
    el.style.width = '0%';
    setTimeout(() => { el.style.width = Math.min(w, 100) + '%'; }, 300);
  });
};
// Run on page load
window.addEventListener('DOMContentLoaded', animateBars);

// ─── FADE-IN ON SCROLL ────────────────────────────────────────────────────────
const fadeObs = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.style.opacity = '1';
      e.target.style.transform = 'translateY(0)';
    }
  });
}, { threshold: 0.1, rootMargin: '0px 0px -40px 0px' });

document.querySelectorAll('.fade-in').forEach(el => {
  el.style.opacity    = '0';
  el.style.transform  = 'translateY(20px)';
  el.style.transition = `opacity 0.6s ease ${el.classList.contains('fade-in-1') ? '0.1s' :
                          el.classList.contains('fade-in-2') ? '0.2s' :
                          el.classList.contains('fade-in-3') ? '0.3s' :
                          el.classList.contains('fade-in-4') ? '0.4s' :
                          el.classList.contains('fade-in-5') ? '0.5s' : '0s'}, transform 0.6s ease`;
  fadeObs.observe(el);
});

// ─── CHART.JS GLOBAL DEFAULTS ─────────────────────────────────────────────────
if (typeof Chart !== 'undefined') {
  Chart.defaults.color              = '#5A7A9A';
  Chart.defaults.font.family        = "'DM Sans', sans-serif";
  Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(10,31,53,0.95)';
  Chart.defaults.plugins.tooltip.borderColor      = 'rgba(0,212,255,0.2)';
  Chart.defaults.plugins.tooltip.borderWidth      = 1;
  Chart.defaults.plugins.tooltip.padding          = 12;
  Chart.defaults.plugins.tooltip.cornerRadius     = 10;
  Chart.defaults.plugins.tooltip.titleColor       = '#E8F4FF';
  Chart.defaults.plugins.tooltip.bodyColor        = '#5A7A9A';
}

// ─── LOADING BUTTON STATES ────────────────────────────────────────────────────
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', function() {
    const btn = this.querySelector('button[type="submit"]');
    if (btn && !btn.dataset.noload) {
      btn.disabled = true;
      const original = btn.innerHTML;
      btn.dataset.originalText = original;
      btn.innerHTML = '<span style="display:inline-flex;gap:8px;align-items:center"><span class="dot"></span><span class="dot"></span><span class="dot"></span> Processing...</span>';
    }
  });
});

// ─── ACTIVE NAV HIGHLIGHT ─────────────────────────────────────────────────────
const currentPath = window.location.pathname;
document.querySelectorAll('.nav-link').forEach(link => {
  if (link.getAttribute('href') === currentPath) {
    link.classList.add('active');
  }
});

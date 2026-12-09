(function () {
  var doc = document.documentElement;
  doc.classList.add('js');

  // Mobile menu
  var toggle = document.querySelector('[data-h-toggle]');
  var links = document.getElementById('h-nav-links');
  if (toggle && links) {
    toggle.addEventListener('click', function () {
      var open = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    links.addEventListener('click', function (e) {
      if (e.target.closest('a')) {
        links.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // Close the account menu on outside click or Escape
  var acct = document.querySelector('[data-h-acct]');
  if (acct) {
    document.addEventListener('click', function (e) {
      if (acct.open && !acct.contains(e.target)) acct.open = false;
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && acct.open) {
        acct.open = false;
        acct.querySelector('summary').focus();
      }
    });
  }

  // Show / hide password fields
  document.querySelectorAll('[data-pw-toggle]').forEach(function (btn) {
    var input = document.getElementById(btn.getAttribute('data-pw-toggle'));
    if (!input) return;
    btn.addEventListener('click', function () {
      var show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      btn.textContent = show ? 'Hide' : 'Show';
      btn.setAttribute('aria-pressed', show ? 'true' : 'false');
    });
  });

  // Two-step sign up (one form; step 2 hidden until step 1 is valid)
  var su = document.querySelector('[data-su-form]');
  if (su) {
    su.classList.add('su-js');
    var steps = su.querySelectorAll('[data-su-step]');
    var progress = document.querySelector('[data-su-progress]');
    var label = document.querySelector('[data-su-label]');
    var title = document.querySelector('[data-su-title]');
    var sub = document.querySelector('[data-su-sub]');
    var err = su.querySelector('[data-su-err]');
    var email = su.querySelector('#email');
    var pw = su.querySelector('#password');
    var pw2 = su.querySelector('#confirm_password');
    var picker = su.querySelector('#account-health-goal-picker');
    var need = Number((picker && picker.getAttribute('data-required-count')) || 6);
    var copy = {
      1: ['Create your account', 'Free to start. Save recipes and share them with a link.'],
      2: ['Pick ' + need + ' goals', 'These become your goal shortlist when you are logged in.']
    };
    if (progress) progress.hidden = false;
    var show = function (n) {
      steps.forEach(function (st) { st.classList.toggle('is-active', st.getAttribute('data-su-step') === String(n)); });
      document.body.classList.toggle('su-on-2', n === 2);
      if (label) label.textContent = 'Step ' + n + ' of 2';
      if (title) title.textContent = copy[n][0];
      if (sub) sub.textContent = copy[n][1];
      var first = su.querySelector('[data-su-step="' + n + '"] input:not([type=hidden])');
      if (first) first.focus({ preventScroll: true });
    };
    var fail = function (msg, field) {
      err.textContent = msg; err.hidden = false;
      if (field) field.focus();
    };
    su.querySelector('[data-su-next]').addEventListener('click', function () {
      err.hidden = true;
      if (!email.value.trim() || !email.checkValidity()) return fail('Enter a valid email address.', email);
      if (pw.value.length < 8) return fail('Use at least 8 characters for your password.', pw);
      if (pw.value !== pw2.value) return fail('Passwords do not match.', pw2);
      show(2);
    });
    su.querySelector('[data-su-back]').addEventListener('click', function () { show(1); });
    [email, pw, pw2].forEach(function (f) {
      f.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { e.preventDefault(); su.querySelector('[data-su-next]').click(); }
      });
    });
    su.addEventListener('submit', function (e) {
      var picked = su.querySelectorAll('input[name="health_goals"]:checked').length;
      if (picked !== need) {
        e.preventDefault();
        var st = document.getElementById('health-goal-selection-status');
        if (st) { st.classList.remove('is-shake'); void st.offsetWidth; st.classList.add('is-shake'); }
      }
    });
    show(1);
  }

  // Flash message toasts: dismiss on click, fade out after 5 seconds
  var toasts = document.querySelector('[data-h-toasts]');
  if (toasts) {
    toasts.addEventListener('click', function (e) {
      if (e.target.closest('[data-h-toast-x]')) e.target.closest('.h-toast').remove();
    });
    setTimeout(function () {
      toasts.classList.add('is-leaving');
      setTimeout(function () { if (toasts.parentNode) toasts.remove(); }, 400);
    }, 5000);
  }

  // Copy-link buttons (blog posts)
  document.querySelectorAll('[data-copy-link]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var url = btn.getAttribute('data-copy-link');
      var done = function () { btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = 'Copy link'; }, 1800); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(done, function () { window.prompt('Copy this link:', url); });
      } else {
        window.prompt('Copy this link:', url);
      }
    });
  });

  var hasTimeline = window.CSS && CSS.supports && CSS.supports('animation-timeline: scroll()');
  if (hasTimeline) return;

  // Header background for browsers without scroll timelines
  var hdr = document.querySelector('.h-hdr');
  if (hdr) {
    var onScroll = function () {
      hdr.classList.toggle('is-scrolled', window.scrollY > 40);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // Fade sections in once
  var items = document.querySelectorAll('.rev,.rev-l,.rev-r,.rev-clip,.rev-tilt,.rev-zoom,.h-step');
  if (!('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('is-in'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) {
        e.target.classList.add('is-in');
        io.unobserve(e.target);
      }
    });
  }, { rootMargin: '0px 0px -10% 0px' });
  items.forEach(function (el) { io.observe(el); });
})();

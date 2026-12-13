/*
 * /app builder redesign behaviour (branch redesign/app-builder)
 *
 * - "Now" label on the time slot that matches the visitor's clock
 * - hint under the Build button saying what is still missing
 * - Save smoothie on every result (window.pfSaveBaseRecipe):
 *     signed out  -> existing sign-up prompt, returning to this same recipe
 *     free plan   -> existing "Save it with Pro" dialog
 *     Pro         -> POST /api/recipes
 * - deep links for social posts: /app?goal=energy[&time=afternoon][&format=oats]
 *   pre-select the choices and build straight away (&save=1 then opens Save)
 * - serif accent word in the page title
 */
(function () {
  'use strict';

  var GOAL_ALIASES = {
    energy: 'energy-stamina', 'energy-stamina': 'energy-stamina', stamina: 'energy-stamina',
    gut: 'gut-health', 'gut-health': 'gut-health',
    focus: 'brain-focus', brain: 'brain-focus', 'brain-focus': 'brain-focus',
    skin: 'skin-glow', glow: 'skin-glow', 'skin-glow': 'skin-glow',
    heart: 'heart-support', 'heart-support': 'heart-support',
    muscle: 'muscle-health', 'muscle-health': 'muscle-health'
  };

  var TIME_ALIASES = {
    breakfast: 'breakfast',
    morning: 'morning-snack', 'morning-snack': 'morning-snack',
    lunch: 'lunch',
    afternoon: 'afternoon-snack', 'afternoon-snack': 'afternoon-snack', '3pm': 'afternoon-snack',
    dinner: 'dinner',
    bedtime: 'bedtime', night: 'bedtime'
  };

  var FORMAT_ALIASES = {
    smoothie: 'smoothie',
    oats: 'overnight-oats', 'overnight-oats': 'overnight-oats',
    bowl: 'breakfast-bowl', 'breakfast-bowl': 'breakfast-bowl',
    bites: 'energy-bites', 'energy-bites': 'energy-bites',
    chia: 'chia-pudding', 'chia-pudding': 'chia-pudding',
    'smoothie-bowl': 'smoothie-bowl', smoothiebowl: 'smoothie-bowl',
    salad: 'salad-jar', 'salad-jar': 'salad-jar', jar: 'salad-jar',
    wrap: 'wrap', wraps: 'wrap'
  };

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  function permissions() {
    try {
      // Declared with const in an inline script of index.html.
      // eslint-disable-next-line no-undef
      return PF_RESULT_PERMISSIONS;
    } catch (e) {
      return { isAuthenticated: false, canSaveRecipes: false, userPlan: 'guest' };
    }
  }

  function timeSlotForNow(date) {
    var minutes = date.getHours() * 60 + date.getMinutes();
    if (minutes >= 300 && minutes < 600) return 'breakfast';       // 5:00-9:59
    if (minutes >= 600 && minutes < 690) return 'morning-snack';   // 10:00-11:29
    if (minutes >= 690 && minutes < 840) return 'lunch';           // 11:30-13:59
    if (minutes >= 840 && minutes < 1020) return 'afternoon-snack'; // 14:00-16:59
    if (minutes >= 1020 && minutes < 1230) return 'dinner';        // 17:00-20:29
    return 'bedtime';
  }

  function formatClock(date) {
    try {
      return date.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    } catch (e) {
      return '';
    }
  }

  /* ---------- "Now" label ---------- */

  function markCurrentTimeSlot(entry) {
    var now = new Date();
    var slot = timeSlotForNow(now);
    var button = $('.pf-time-choice[data-time="' + slot + '"]', entry);
    if (!button || $('.pf-rd-now', button)) return;
    var label = document.createElement('span');
    label.className = 'pf-rd-now';
    var clock = formatClock(now);
    label.textContent = clock ? 'Now · ' + clock : 'Now';
    var check = $('.pf-time-check', button);
    button.insertBefore(label, check || null);
  }

  /* ---------- Build hint ---------- */

  function updateBuildHint(entry) {
    var hint = $('#pf-rd-build-hint', entry);
    var build = $('#pf-build-my-smoothie', entry);
    if (!hint || !build) return;
    var goalPicked = $all('#pf-goal-choice-grid .pf-goal-choice.is-selected', entry)
      .some(function (b) { return !b.hidden; });
    var timePicked = Boolean($('#pf-time-choice-grid .pf-time-choice.is-selected', entry));
    var text = '';
    if (!goalPicked) text = 'Pick a goal first';
    else if (!timePicked) text = 'Now pick a time';
    hint.textContent = text;
    hint.hidden = !text || !build.disabled;
  }

  /* ---------- Serif accent in the title ---------- */

  function accentTitle(entry) {
    var title = $('#pf-goal-time-title', entry);
    if (!title) return;
    var apply = function () {
      if ($('em', title)) return;
      var text = title.textContent.trim();
      var cut = text.lastIndexOf(' ');
      if (cut < 1) return;
      var lead = document.createTextNode(text.slice(0, cut + 1));
      var em = document.createElement('em');
      em.textContent = text.slice(cut + 1);
      title.textContent = '';
      title.appendChild(lead);
      title.appendChild(em);
    };
    apply();
    new MutationObserver(apply).observe(title, { childList: true });
  }

  /* ---------- Save on every result ---------- */

  function currentSelectionUrl(recipe) {
    var params = new URLSearchParams();
    var goal = (recipe && recipe.goal) ||
      ($('.pf-goal-choice.is-selected[data-goal]') || { getAttribute: function () { return ''; } }).getAttribute('data-goal');
    var time = (recipe && recipe.timing) ||
      ($('.pf-time-choice.is-selected') || { getAttribute: function () { return ''; } }).getAttribute('data-time');
    var format = (recipe && recipe.format) ||
      ($('.pf-format-choice.is-selected') || { getAttribute: function () { return ''; } }).getAttribute('data-format');
    if (goal) params.set('goal', goal);
    if (time) params.set('time', time);
    if (format && format !== 'smoothie') params.set('format', format);
    params.set('save', '1');
    return '/app?' + params.toString();
  }

  function openSignUpPrompt(recipe, button) {
    if (typeof pfOpenSaveAuthPrompt !== 'function') {
      window.location.href = '/register?next=' + encodeURIComponent(currentSelectionUrl(recipe));
      return;
    }
    // eslint-disable-next-line no-undef
    pfOpenSaveAuthPrompt(button);
    var back = encodeURIComponent(currentSelectionUrl(recipe));
    var register = document.getElementById('pf-save-auth-register');
    var login = document.getElementById('pf-save-auth-login');
    if (register) register.href = '/register?next=' + back;
    if (login) login.href = '/login?next=' + back;
  }

  function openUpgradeDialog() {
    var overlay = document.getElementById('pf-psave-overlay');
    var form = document.getElementById('pf-psave-form');
    var upgrade = document.getElementById('pf-psave-upgrade');
    if (!overlay || !upgrade) {
      window.location.href = '/pricing';
      return;
    }
    if (form) form.hidden = true;
    upgrade.hidden = false;
    overlay.classList.add('is-open');
    overlay.setAttribute('aria-hidden', 'false');
  }

  var toastTimer = null;
  function showSavedToast(text) {
    var toast = document.getElementById('pf-psave-toast');
    var label = document.getElementById('pf-psave-toast-text');
    if (!toast) return;
    if (label) label.textContent = text;
    toast.classList.add('is-open');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('is-open'); }, 5000);
  }

  function round1(value) {
    var n = Number(value);
    return Number.isFinite(n) ? Math.round(n * 10) / 10 : 0;
  }

  function recipeName(recipe) {
    var title = document.getElementById('pf-result-title');
    var text = title ? title.textContent.trim() : '';
    return text || (recipe && recipe.display_name) || 'My recipe';
  }

  function chipText(id) {
    var el = document.getElementById(id);
    return el ? el.textContent.trim() : '';
  }

  async function saveForPro(recipe, button) {
    var nutrition = (recipe.batch && recipe.batch.nutrition) || {};
    var payload = {
      name: recipeName(recipe),
      ingredients: (recipe.ingredients || []).map(function (item) {
        return {
          name: item.display_name || '',
          quantity: round1(item.amount),
          unit: item.unit || 'g'
        };
      }),
      nutrition_summary: {
        calories: round1(nutrition.calories),
        protein: round1(nutrition.protein),
        carbs: round1(nutrition.carbs),
        fat: round1(nutrition.fat),
        fiber: round1(nutrition.fiber),
        sugar: round1(nutrition.sugar)
      },
      health_goal: chipText('pf-result-goal-chip') || recipe.goal || '',
      timing: chipText('pf-result-time-chip') || recipe.timing || '',
      notes: 'Built with the PureFyul goal builder',
      format: recipe.format || 'smoothie',
      method: recipe.method || ''
    };

    var original = button.textContent;
    button.disabled = true;
    button.textContent = 'Saving...';

    var response;
    var body = {};
    try {
      var csrf = document.querySelector('meta[name="csrf-token"]');
      response = await fetch('/api/recipes', {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrf ? csrf.getAttribute('content') : ''
        },
        body: JSON.stringify(payload)
      });
      body = await response.json().catch(function () { return {}; });
    } catch (err) {
      button.disabled = false;
      button.textContent = original;
      showSavedToast('Network problem. Please try again.');
      return;
    }

    if (response.ok && body.success) {
      button.textContent = 'Saved ✓';
      showSavedToast('Saved to My Recipes.');
      return;
    }

    button.disabled = false;
    button.textContent = original;

    if (response.status === 409) {
      button.textContent = 'Already saved ✓';
      button.disabled = true;
      showSavedToast('This one is already in My Recipes.');
      return;
    }
    if (response.status === 401 || response.redirected) {
      openSignUpPrompt(recipe, button);
      return;
    }
    if (response.status === 403) {
      openUpgradeDialog();
      return;
    }
    showSavedToast(body.message || 'Could not save. Please try again.');
  }

  window.pfSaveBaseRecipe = function (recipe, button) {
    if (!recipe || !button) return;
    var perms = permissions();
    if (!perms.isAuthenticated) {
      openSignUpPrompt(recipe, button);
      return;
    }
    if (!perms.canSaveRecipes) {
      openUpgradeDialog();
      return;
    }
    saveForPro(recipe, button);
  };

  /* ---------- Deep links ---------- */

  function clickWhenReady(el) {
    if (el && !el.hidden && !el.disabled) {
      el.click();
      return true;
    }
    return false;
  }

  function runDeepLink(entry) {
    var params = new URLSearchParams(window.location.search);
    var goal = GOAL_ALIASES[(params.get('goal') || '').toLowerCase()];
    if (!goal) return;
    var format = FORMAT_ALIASES[(params.get('format') || '').toLowerCase()];
    var time = TIME_ALIASES[(params.get('time') || '').toLowerCase()] || timeSlotForNow(new Date());
    var wantsSave = params.get('save') === '1';
    var result = document.getElementById('pf-result-section');
    if (!result) return;

    var finished = false;
    var buildClicked = false;
    var tries = 0;

    function selected(sel) {
      var el = $(sel, entry);
      return Boolean(el && el.classList.contains('is-selected'));
    }

    function onResult() {
      if (finished) return;
      finished = true;
      if (window.innerWidth < 900) {
        result.scrollIntoView({ block: 'start' });
      }
      if (wantsSave) {
        var save = document.getElementById('pf-result-save');
        if (save && !save.hidden) save.click();
        // Remove save=1 so a refresh doesn't open the dialog again.
        if (window.history && window.history.replaceState) {
          params.delete('save');
          var qs = params.toString();
          window.history.replaceState(null, '', window.location.pathname + (qs ? '?' + qs : ''));
        }
      }
    }

    // The builder can still be starting up (or resetting its choices after
    // loading account data) when this runs, so keep re-applying the choices
    // until they stick, then build once.
    function attempt() {
      if (finished) return;
      if (!result.hidden && buildClicked) { onResult(); return; }
      tries += 1;
      if (tries > 40) return; // give up after ~10s

      var formatSel = '.pf-format-choice[data-format="' + format + '"]';
      var goalSel = '.pf-goal-choice[data-goal="' + goal + '"]';
      var timeSel = '.pf-time-choice[data-time="' + time + '"]';

      if (format && !selected(formatSel)) clickWhenReady($(formatSel, entry));
      if (!selected(goalSel)) clickWhenReady($(goalSel, entry));
      if (!selected(timeSel)) clickWhenReady($(timeSel, entry));

      var build = $('#pf-build-my-smoothie', entry);
      var ready = selected(goalSel) && selected(timeSel) && build && !build.disabled;
      if (ready && !buildClicked) {
        buildClicked = true;
        build.click();
      }
      setTimeout(attempt, 250);
    }

    new MutationObserver(function () {
      if (!result.hidden && buildClicked) onResult();
    }).observe(result, { attributes: true, attributeFilter: ['hidden'] });

    attempt();
  }

  /* ---------- Boot ---------- */

  function boot() {
    var entry = document.getElementById('pf-goal-time-entry');
    if (!entry) return;

    var perms = permissions();
    if (!perms.canSaveRecipes) {
      document.body.classList.add('pf-rd-save-locked');
    }

    markCurrentTimeSlot(entry);
    accentTitle(entry);

    var build = $('#pf-build-my-smoothie', entry);
    if (build) {
      new MutationObserver(function () { updateBuildHint(entry); })
        .observe(build, { attributes: true, attributeFilter: ['disabled'] });
    }
    entry.addEventListener('click', function (event) {
      if (event.target.closest('.pf-goal-choice, .pf-time-choice, .pf-format-choice')) {
        setTimeout(function () { updateBuildHint(entry); }, 0);
      }
    });
    updateBuildHint(entry);

    runDeepLink(entry);
  }

  if (document.readyState === 'loading') {
    // Run after the builder's own DOMContentLoaded handler has wired its buttons.
    document.addEventListener('DOMContentLoaded', function () { setTimeout(boot, 0); });
  } else {
    setTimeout(boot, 0);
  }
})();

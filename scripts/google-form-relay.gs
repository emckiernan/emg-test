/**
 * EMG book: translation suggestions from people without a GitHub account.
 *
 * Google Apps Script. Paste this whole file into a new project at https://script.google.com
 * (signed in as the account that should own the form), then follow info/README.md,
 * section "Suggestions from people without a GitHub account".
 *
 *   setup()     run once: creates the Google Form, connects it to this script and logs the
 *               two values to paste into _static/suggest.js
 *   onSubmit()  runs on every form submission: opens a GitHub issue in the same format as the
 *               "Sugerir corrección" button, so the bot checks it and /aceptar works as usual
 *
 * The GitHub token is stored under Project Settings > Script properties as GITHUB_TOKEN.
 * It is never written in this file or in the website.
 */

const REPO = 'emckiernan/emg-test';  // owner/repository that receives the suggestions
const MAX_PER_HOUR = 20;             // ignore submissions beyond this (simple spam brake)

const FIELDS = {
  page: 'Página',
  original: 'Texto original (inglés)',
  fixed: 'Traducción corregida',
  comment: 'Comentario',
};

function setup() {
  const form = FormApp.create('EMG book: sugerir una corrección de la traducción');
  form.setDescription('Propón una mejor traducción al español de un párrafo del libro. ' +
    'Normalmente este formulario se abre ya rellenado desde el botón "Sugerir corrección" del sitio. ' +
    'Una persona del equipo revisará la propuesta antes de publicarla.');
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);   // "limit to 1 response" would force a Google sign-in
  form.setAllowResponseEdits(false);        // editing responses would force a Google sign-in
  try { form.setRequireLogin(false); } catch (err) { /* only exists on Workspace accounts */ }
  form.setConfirmationMessage('Gracias. Tu sugerencia se revisará antes de publicarse.');

  form.addTextItem().setTitle(FIELDS.page).setRequired(true);
  form.addParagraphTextItem().setTitle(FIELDS.original)
    .setHelpText('No lo modifiques; sirve para encontrar el párrafo.').setRequired(true);
  form.addParagraphTextItem().setTitle(FIELDS.fixed).setRequired(true);
  form.addParagraphTextItem().setTitle(FIELDS.comment);

  ScriptApp.newTrigger('onSubmit').forForm(form).onFormSubmit().create();

  // Build a pre-filled link with placeholders, so the site can fill in the real values.
  const items = form.getItems();
  const placeholder = { [FIELDS.page]: 'PAGE', [FIELDS.original]: 'ORIGINAL',
                        [FIELDS.fixed]: 'FIXED', [FIELDS.comment]: 'COMMENT' };
  let resp = form.createResponse();
  items.forEach(function (it) {
    const t = it.getTitle();
    const typed = it.getType() === FormApp.ItemType.TEXT ? it.asTextItem() : it.asParagraphTextItem();
    resp = resp.withItemResponse(typed.createResponse('__' + placeholder[t] + '__'));
  });
  Logger.log('Form for respondents: ' + form.getPublishedUrl());
  Logger.log('Form editor: ' + form.getEditUrl());
  Logger.log('FORM_PREFILL (send this line to whoever updates the site): ' + resp.toPrefilledUrl());
}

function onSubmit(e) {
  const answers = {};
  e.response.getItemResponses().forEach(function (r) {
    answers[r.getItem().getTitle()] = String(r.getResponse() || '').trim();
  });
  const issue = buildIssue(answers);
  if (!issue) return;
  if (tooMany()) return;

  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('GITHUB_TOKEN is missing in Script properties');
  const res = UrlFetchApp.fetch('https://api.github.com/repos/' + REPO + '/issues', {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' },
    payload: JSON.stringify(issue),
    muteHttpExceptions: true,
  });
  if (res.getResponseCode() >= 300) {
    throw new Error('GitHub refused the issue: ' + res.getResponseCode() + ' ' + res.getContentText());
  }
}

/** Same title and body format as the site's GitHub issue form, so the bot can read it. */
function buildIssue(a) {
  const page = (a[FIELDS.page] || '').trim();
  const original = (a[FIELDS.original] || '').trim();
  const fixed = (a[FIELDS.fixed] || '').trim();
  const comment = (a[FIELDS.comment] || '').trim();
  if (!/^[A-Za-z0-9_-]+$/.test(page) || !original || !fixed) return null;
  if (original.length > 8000 || fixed.length > 6000 || comment.length > 2000) return null;
  const short = fixed.length > 60 ? fixed.slice(0, 60) + '…' : fixed;
  return {
    title: '[Traducción] ' + page + ': ' + short,
    body: '### ' + FIELDS.page + '\n\n' + page +
          '\n\n### ' + FIELDS.original + '\n\n' + original +
          '\n\n### ' + FIELDS.fixed + '\n\n' + fixed +
          '\n\n### ' + FIELDS.comment + '\n\n' + (comment || '_No response_') +
          '\n\n_Enviada mediante el formulario, sin cuenta de GitHub._',
  };
}

function tooMany() {
  const cache = CacheService.getScriptCache();
  const n = Number(cache.get('count') || 0) + 1;
  cache.put('count', String(n), 3600);
  return n > MAX_PER_HOUR;
}

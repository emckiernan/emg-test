# How to run the EMG book

*Guide for the book's owner. Last updated 14 December 2026.*

This guide explains how to run the website of the EMG book, *An interactive open-source course in muscle physiology and electromyography for undergraduates*. The book is published in English and Spanish: you write it in English, the Spanish version is produced automatically by machine translation, and readers can suggest better translations that you approve with one comment.

The sections follow this order: how the setup works and what to know beforehand, how to update the English text, where the files are, how to fix the Spanish with suggestions, and troubleshooting if the site does not update.

- [Before you start: One-time setup](#before-you-start-one-time-setup)
- [Access the book](#access-the-book)
- [How does the book work?](#how-does-the-book-work)
    - [Relevant information](#relevant-information)
- [Updating the English text](#updating-the-english-text)
    - [Where the files are](#where-the-files-are)
- [Fixing errors or suggesting improvements to the translation](#fixing-errors-or-suggesting-improvements-to-the-translation)
    - [Accepting or rejecting a suggestion](#accepting-or-rejecting-a-suggestion)
    - [Optional: the non-GitHub pathway](#optional-the-non-github-pathway)
    - [Troubleshooting: The site does not show accepted suggestions](#troubleshooting-the-site-does-not-show-accepted-suggestions)

## Before you start: One-time setup

> **Try it before merging.** A complete working copy runs at https://thessaly.github.io/emg-test/ : both languages, the language menu, the **Sugerir corrección** button and this guide (at https://thessaly.github.io/emg-test/info/). Look around there first; nothing you do on it affects your repository. Suggestions sent from that copy go to Juli's repository, not yours, so you won't be able to accept them or see what happens when one is accepted. The form button for readers without a GitHub account works there too, and its suggestions also go to Juli's repository.

Once you're done testing, you need to merge these changes to bring these functions into your own repository. Take the following steps to do so, once and in order, at https://github.com/emckiernan/emg-test.

1. Merge the pull request that adds the translation setup.

All the settings are under the Settings tab at the top of the repository:

2. **Settings → Pages:** under "Source", choose **GitHub Actions**.
3. **Settings → General → Features:** tick **Issues**. Suggestions arrive as issues.

Generate a DeepL key and add it to the repository:

4. Create a free DeepL account at https://www.deepl.com/en/pro#developer (choose the free API plan) and copy the key from the "API Keys & Limits" page. It ends in `:fx`.
5. **Settings → Secrets and variables → Actions → New repository secret:** name it `DEEPL_API_KEY` and paste the key.
6. Open the **Actions** tab, choose **Deploy to GitHub Pages (Production)**, then **Run workflow**. After about 5 minutes the site is online.
7. To get an email for each new suggestion: click **Watch** at the top of the repository, then **Custom** and tick **Issues**.

> **From here on, this guide assumes you have merged the changes and completed the steps above, and that you are working in your own repository.** The instructions below won't work until you do.

## Access the book

> The book has an English site, a Spanish site and one set of files behind both:
>
> - **English site:** https://emckiernan.github.io/emg-test/en/intro.html
> - **Spanish site:** https://emckiernan.github.io/emg-test/es/intro.html
> - **The book's files:** https://github.com/emckiernan/emg-test
>
> Every page has a language menu at the top that switches between **English** and **Español** on the same page. The main address, https://emckiernan.github.io/emg-test/, opens the Spanish site for readers whose browser is set to Spanish, and the English site for everyone else.

## How does the book work?

The English files are the starting point of the book: you only write and edit English, and both sites are built from those files.

Every time the English text changes, the site rebuilds itself in about 5 minutes. Any new or changed English paragraph is machine-translated into Spanish (with DeepL) and published. You do not need to run anything.

Machine translations are a first draft. The way to improve them is the **Sugerir corrección** button described next.

### Relevant information

- **Readers without a GitHub account** can send suggestions through a Google Form once it is set up (see [Optional: the non-GitHub pathway](#optional-the-non-github-pathway)). Until then, they need a free GitHub account.
- **You need your own DeepL key** (step 4 of the setup). The free plan is enough for this book and its everyday edits.
- **Without the DeepL key, new text stays in English** on the Spanish site. The backup translator (Google) refuses requests from GitHub.
- **Code, charts, figure labels and program output stay in English** on the Spanish site. Only the text of the chapters is translated.
- **The machine translation is Spain Spanish**, for example "ordenador" rather than "computadora". Suggestions are the way to adjust wording for Latin American readers.
- **The licence text on the intro page is machine-translated.** The English version is the official one.

## Updating the English text

Edit the English chapters by opening the chapter file on GitHub (for example `chapter-4.md`), clicking the pencil icon, making the change and clicking **Commit changes**. The English and Spanish sites rebuild by themselves.

What happens to the Spanish of a paragraph you changed:

| The Spanish of that paragraph was… | After your change |
| --- | --- |
| Machine-translated | Translated again automatically |
| Corrected through a suggestion | Kept as it was, even if it no longer matches the new English |

So after rewriting a paragraph whose Spanish someone corrected, look at it on the Spanish site and use **Sugerir corrección** if it needs updating.

> **⚠️ Important**
>
> Only change the English files. Do not edit the files in the `locale` folder by hand; they hold the Spanish and are managed by the bot.

### Where the files are

Everything lives in the repository at https://github.com/emckiernan/emg-test.

The files marked **✏️** are the ones you edit. These are the source markdown files in English.

Don't modify the other files, as they keep the site and the translations running.

```text
emg-test/
├── intro.md               ✏️ Home page of the book
├── chapter-1.md           ✏️ Chapters, in English
├── chapter-2.ipynb        ✏️ (chapters 2, 3, 5 and 8 are Jupyter notebooks)
├── chapter-3.ipynb … chapter-10.md  ✏️ The other chapters
├── images/                ✏️ Figures used in the chapters
├── references.bib         ✏️ Bibliography (citations)
├── _toc.yml               ✏️ Order of chapters in the menu
│
├── locale/es/LC_MESSAGES/    Spanish translations, one file per page (managed by the bot)
│
├── .github/
│   ├── workflows/            Automatic jobs: build and publish the site, handle suggestions
│   └── ISSUE_TEMPLATE/       The form readers fill in to suggest a correction
├── scripts/                  Machine translation and the suggestion bot
├── _static/                  Site style and the Sugerir corrección button
├── _addons/, decorate.bash   The EN/ES language switcher
├── _config.yml, conf.py      Book settings
├── requirements.txt          Software the build installs
├── logo.png                  Logo in the menu
├── info/                     This guide (also online at https://emckiernan.github.io/emg-test/info/)
└── README.md                 Notes for developers
```

The notebooks (chapters 2, 3, 5 and 8) keep their results, including the plots, inside the file. The site shows those saved results and does not run the code. To update a result, run the notebook on your computer with its recordings (in [emckiernan/electrophys](https://github.com/emckiernan/electrophys) and [emckiernan/emg-book](https://github.com/emckiernan/emg-book)), save it with its outputs, and upload the new file.

To add a new chapter, create its file next to the others and add its name to `_toc.yml` in the place it should appear.

## Fixing errors or suggesting improvements to the translation

Anyone reading the Spanish site, including you, can suggest a better translation. Whoever suggests a correction must be signed in to GitHub.

1. Open any page of the Spanish site.
2. Click **✎ Sugerir corrección** in the bottom-right corner.
3. Click the paragraph or heading that is wrong. A box opens with the English original and the current Spanish.
4. Correct the Spanish in the box. Add a comment if you want to explain why.
5. Click **Continuar en GitHub**. A form opens with everything already filled in.
6. Click **Create** (or **Submit new issue**) at the bottom of that form.

Within a minute a bot replies under the suggestion, showing the current and proposed Spanish side by side.

> **⚠️ Important**
>
> **Leave the following items exactly as they are** when you correct a sentence. They are links, citations, code and formulas:
>
> - text between backticks
> - text in curly brackets, such as `{cite:p}`
> - formulas between dollar signs, such as `$x$`
> - link addresses in round brackets after a link, such as `(chapter-1.md)`
>
> If one is changed or missing, the bot does not accept the suggestion and says what to fix. Edit the suggestion to fix it and the bot checks it again.

Code, program output and reference titles stay in English on purpose and cannot be selected.

### Accepting or rejecting a suggestion

Nothing on the site changes until you accept a suggestion. GitHub emails you when one arrives, if notifications are on for the repository.

1. Open the suggestion: the link in the email, or the **Issues** tab at https://github.com/emckiernan/emg-test/issues. Suggestions start with **\[Traducción\]**.
2. Read the bot's reply. It shows the current Spanish and the proposed Spanish.

    ![The bot's reply to a new suggestion: current Spanish, proposed Spanish, and how to accept or reject](bot-check-reply.png)

    *Example: the bot's reply to a real suggestion (illustration recreated from its text).*

3. In the comment box at the bottom, type one word and click **Comment**:

    - `/aceptar` to accept it. The bot saves the change, rebuilds the site, replies and closes the suggestion. The new text is online in about 5 minutes.
    - `/rechazar` to turn it down. The bot thanks the person and closes the suggestion. Nothing changes.

    ![You comment /aceptar and the bot confirms the change](bot-accept-reply.png)

    *Example: accepting with /aceptar and the bot's confirmation (illustration recreated from its text).*

Only you and people you have added to the repository can accept or reject. If someone else types `/aceptar`, the bot refuses.

To fix a suggestion before accepting it, click the **···** menu on the suggestion, choose **Edit**, change the text under "Traducción corregida" and save. The bot checks it again.

An accepted correction is marked as reviewed. The machine translation never replaces it later.

### Optional: the non-GitHub pathway

Readers who don't have a GitHub account can still suggest a correction, through a Google Form that needs no sign-in.

#### How it works for the reader

1. On a Spanish page, they click **✎ Sugerir corrección**, click the paragraph and correct the Spanish, as usual.
2. Instead of **Continuar en GitHub**, they click **Sin cuenta de GitHub: enviar por formulario**.
3. A Google Form opens with the page, the English original and their correction already filled in. They click **Submit**. No Google or GitHub account is needed.

#### What you see

Within a minute, the suggestion appears in your repository's **Issues** tab like any other, posted under your GitHub account and marked "Enviada mediante el formulario, sin cuenta de GitHub". The bot checks it as usual, and you accept or reject it with `/aceptar` or `/rechazar`. The person who sent it gets no reply, because there's no account to notify.

#### Configure the non-GitHub pathway

> **This is a separate, optional setup**, not part of the one-time setup at the start of this guide. Do it once, at a computer, whenever you want to offer the form (about 20 minutes). Until then, the form button doesn't appear and everything else works as described above.

The form belongs to erin@orcaopen.org, with julieta@orcaopen.org as an editor.

1. **GitHub token.** Signed in to GitHub as yourself, open https://github.com/settings/personal-access-tokens/new. Give the token a name and an expiry date. Under **Repository access**, choose **Only select repositories** and pick `emg-test`. Under **Permissions → Repository permissions**, set **Issues** to **Read and write** and leave everything else at "No access". Click **Generate token** and copy it; GitHub shows it only once. This token can only open and comment on issues in this one repository, so it can't change the book.
2. **Script.** Signed in to Google as erin@orcaopen.org, open https://script.google.com → **New project**. Replace the contents of `Code.gs` with the whole file [scripts/google-form-relay.gs](https://github.com/emckiernan/emg-test/blob/main/scripts/google-form-relay.gs), rename the project and save.
3. **Token.** Click the gear icon (**Project Settings**), then **Script properties** → **Add script property**. Name: `GITHUB_TOKEN`. Value: the token. Save.
4. **Create the form.** Back in the editor (**< >** icon), select `setup` and click **▶ Run**. Approve the permissions. Google warns that the app isn't verified; click **Advanced** → **Go to … (unsafe)** → **Allow**. The log then shows three lines.
5. **Check access.** Open the form editor link. Under **Publish**, set responders to anyone with the link. Under **Settings**, check that email collection, "limit to 1 response" and response editing are all off. Then open the public link in a private window: it must not ask you to sign in.
6. **Share.** Add julieta@orcaopen.org as an editor of the form.
7. **Turn the button on.** Send the log line that starts with `FORM_PREFILL` to Juli, who adds it to the site.
8. **Test.** From a private window, send a suggestion through the form and check it appears in **Issues** within a minute.

> If the token expires or is deleted, the form keeps accepting answers, but no suggestions reach GitHub. Create a new token (step 1) and replace it in **Script properties** (step 3).

### Troubleshooting: The site does not show accepted suggestions

If a suggested and accepted change is not online 15 minutes after you accepted it or committed it, the publishing step probably failed. This sometimes happens because of a temporary GitHub problem.

1. Open https://github.com/emckiernan/emg-test/actions/workflows/deploy-production.yml
2. Click **Run workflow** on the right, then the green **Run workflow** button.
3. Wait about 5 minutes and reload the page on the site.

> **⚠️ Important**
>
> Do not use **Re-run failed jobs** on a failed run. In this setup it fails again every time.

If the new run also fails, the run's page shows a red cross next to the step that failed. Send a screenshot of that to whoever set up the book.

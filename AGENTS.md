# AGENTS.md

## Cursor Cloud specific instructions

### What this repo is
Static marketing/landing pages for **CháBaby** (`chababy.com.br`), a pt-BR digital baby-shower gift registry. There is **no backend, database, or build step** in this repo. PHP is used only for template includes (`<?php include 'sections.php'; ?>` in `index.php` and `charifa.php`). The real product/backend lives on the external domain `https://www.chababy.com.br`; forms/CTAs post/redirect there and cannot be tested from this repo.

Entry points: `index.php` (main), `charifa.php` (raffle variant), `home.html` (standalone static). Frontend libs (Bootstrap 4.6, jQuery 3.6, Font Awesome, blockUI) are vendored under `vendors/` — there is **no package manager**, no `package.json`/`composer.json`, and no lockfiles.

### Running the site (dev)
Requires the PHP CLI (already installed in the VM snapshot: `php` 8.3). Start the built-in dev server from the repo root:

```bash
php -S 0.0.0.0:8000
```

Then open `http://localhost:8000/index.php`, `http://localhost:8000/charifa.php`, or `http://localhost:8000/home.html`.

Note: the `.php` pages MUST be served through PHP (not opened as static files), otherwise the `sections.php` include (FAQ + footer) won't render.

### Lint
There is no configured linter. To syntax-check the PHP files: `php -l index.php` (and `charifa.php`, `sections.php`).

### Tests
There is no automated test suite. "Testing" means serving the pages and verifying they render in a browser.

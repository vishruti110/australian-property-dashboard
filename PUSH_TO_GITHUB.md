# Pushing this project to GitHub

This repo is fully prepped — `.gitignore`, `LICENSE`, and a clean tree are
ready. Pick one of the two paths below.

> **Why does this need to run on your machine?** Cowork's sandbox can't reach
> GitHub or modify the `.git/` folder under macOS app-data protections. Both
> paths below run in your local Terminal, where you have full permissions
> and your network access.

---

## Path A — One-line script (uses GitHub CLI)

If you don't already have it: `brew install gh && gh auth login`

```bash
cd "~/Documents/Property_Project/Australian Property Market Dashboard"
bash setup_github.sh
```

The script will:

1. Initialize the git repo (idempotent — safe to re-run)
2. Make the initial commit
3. Create a public repo `australian-property-dashboard` on your GitHub account
4. Push `main` and set up tracking

When it finishes you'll see the repo URL.

---

## Path B — Manual (no extra tools)

1. **Create the empty repo on GitHub.com** —
   [https://github.com/new](https://github.com/new) → name
   `australian-property-dashboard` → **Public** → **Create repository**
   (do **not** add a README/.gitignore/license — we already have them).

2. **In your Terminal:**

   ```bash
   cd "~/Documents/Property_Project/Australian Property Market Dashboard"

   # If a partial .git folder already exists from the sandbox prep:
   rm -rf .git

   git init -b main
   git add .
   git commit -m "Initial commit: Australian Property Market dashboard"
   git remote add origin https://github.com/<YOUR-USERNAME>/australian-property-dashboard.git
   git push -u origin main
   ```

   Replace `<YOUR-USERNAME>` with your GitHub handle.

---

## After the first push (recommended polish)

* **Add topics** for discoverability:

  ```bash
  gh repo edit --add-topic powerbi --add-topic data-visualization \
               --add-topic australia --add-topic property --add-topic dax
  ```

* **Enable GitHub Pages** so the interactive HTML dashboard is hostable:
  Repo *Settings → Pages → Source = main / (root) → Save*. After a minute,
  the live dashboard is available at:

  ```
  https://<YOUR-USERNAME>.github.io/australian-property-dashboard/dashboard/
  ```

  Drop that URL into your CV / LinkedIn — it's the single most clickable
  asset in the project.

* **Pin the repo** on your GitHub profile (profile page → *Customize your
  pins*).

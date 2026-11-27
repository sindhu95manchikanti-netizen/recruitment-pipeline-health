# Publish the project to GitHub

1. Create or sign in to your GitHub account. Enter your password and verification codes yourself. Choose an available username.
2. Create a repository named `recruitment-pipeline-health`. A public repository makes the synthetic project accessible to recruiters. Do not add your private CV or account documents.
3. Extract the ZIP. Open its inner project folder. Upload the project contents, including README, folders and workflow; do not upload just the ZIP.
4. Alternatively, use Git from the project root after GitHub authentication:

```bash
git init
git add .
git commit -m "Add synthetic recruitment analytics portfolio"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/recruitment-pipeline-health.git
git push -u origin main
```

Replace YOUR_USERNAME with the actual account username. No remote or public repository is created by this package.

5. Confirm the Actions validation workflow passes. If uploading via browser, some browsers may omit dotfolders; check that `.github/workflows/validate.yml` is present.
6. Set the repository description to: `Synthetic recruitment analytics using Python, SQL, data-quality controls and Power BI source definitions.`
7. Pin the repository on your profile. Add real Power BI screenshots only after Desktop verification. The browser dashboard can optionally be hosted using GitHub Pages from a dedicated deployed folder; no deployment is configured here.
8. Copy the actual repository URL into LinkedIn and your CV. Do not invent a URL or claim it is live before verifying it.

No passwords, tokens, emails or LinkedIn session data are included in the project.

# GitHub setup

Recommended repository name:

```text
guarded-text-to-sql
```

Create an empty repository, then run inside this project folder:

```powershell
git init
git branch -M main
git add .
git commit -m "feat: launch Guarded Text-to-SQL"
git remote add origin https://github.com/abdullahijaz5961/guarded-text-to-sql.git
git push -u origin main
```

After editing directly on GitHub, synchronise the local copy before the next push:

```powershell
git pull origin main
```

Never commit `.env`, private documents, credentials, model weights, or customer production data.

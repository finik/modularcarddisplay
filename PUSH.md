# Pushing this to GitHub

```bash
cd modularcarddisplay
git init
git add .
git commit -m "Modular card display: parametric generator, parts, docs"
git branch -M main
git remote add origin https://github.com/finik/modularcarddisplay.git
git push -u origin main
```

If the repo was created with a README, either `git pull --rebase origin main`
first, or `git push -f` to replace it.

Then confirm a clean-room rebuild:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
make clean && make
git status          # should be clean -- output is reproducible
```

# RecipeKeeper

A web app for storing recipes and scaling them to any number of servings. Unit conversions are handled automatically: double a recipe that calls for 6 tbsp of butter and RecipeKeeper shows **3/4 cup**.

Started as a CSE 370 team project (command-line recipe scaler) by Fernando Ferraez-Rincon, Ruby Larson and team. For ITM 350 it was rebuilt as a Flask web app with automated testing, Docker, CI/CD and Infrastructure as Code.

## Features

- Browse and search recipes by name, ingredient or category
- Scale any recipe to 1–100 servings, with readable fractions (1 1/2 cups) and automatic unit changes (tbsp → cups → quarts)
- Add new recipes through a form
- JSON API: `GET /api/recipes`, `GET /api/recipes/<slug>?servings=12`
- Health check: `GET /health`

## Project structure

```
recipekeeper/          Flask app
  __init__.py          routes and app factory
  units.py             unit names, conversions, fraction formatting
  scaling.py           scaling recipes to a new number of servings
  storage.py           loading/saving recipe JSON files, form validation
  templates/           Jinja templates
  static/style.css
recipes/               recipe data (one JSON file per recipe)
tests/unit/            unit tests
tests/integration/     integration tests (Flask test client + live server)
terraform/             AWS infrastructure (EC2, security group, Elastic IP)
.github/workflows/     build.yml (CI) and release.yml (CD)
Dockerfile
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python wsgi.py                                       # http://localhost:5000
pytest                                               # run all tests
```

With Docker:

```bash
docker build -t recipekeeper .
docker run -p 8080:8000 recipekeeper                 # http://localhost:8080
BASE_URL=http://localhost:8080 pytest tests/integration/test_live_server.py
```

## DevOps

```
Pull request ──► Build pipeline (build.yml)
                  ├─ unit tests + integration tests (pytest)
                  ├─ docker build
                  └─ integration tests against the running container

Merge to main ─► Build pipeline
                  └─ ...same as above, then push image to Docker Hub
                     tagged <commit-sha> and latest
               ─► Release pipeline (release.yml)
                  ├─ create S3 state bucket if missing
                  ├─ terraform init / validate / apply (EC2 + security group + Elastic IP)
                  └─ integration tests against the live EC2 URL
```

Nobody logs into AWS or Docker Hub to release. The release pipeline can also be run by hand (**Actions → Release → Run workflow**) with any image tag, which makes rollbacks a one-click task.

### Infrastructure as Code (`terraform/`)

- **Amazon Linux 2023** EC2 instance (AMI looked up automatically)
- **Security group** allowing HTTP on port 80
- **Elastic IP** so the URL stays the same across redeploys and AWS Academy session restarts
- **user_data** installs Docker and runs the image from Docker Hub
- **Remote state in S3** (`recipekeeper-tfstate-<account-id>`), so each run updates the existing infrastructure instead of creating duplicates

### Required repository settings

**Secrets** (Settings → Secrets and variables → Actions → Secrets)

| Name | Value |
|------|-------|
| `DOCKERHUB_TOKEN` | Docker Hub access token (Read & Write) |
| `AWS_ACCESS_KEY_ID` | From AWS Academy → AWS Details → AWS CLI |
| `AWS_SECRET_ACCESS_KEY` | From AWS Academy |
| `AWS_SESSION_TOKEN` | From AWS Academy |

**Variables** (same page → Variables tab)

| Name | Value |
|------|-------|
| `DOCKERHUB_USERNAME` | Your Docker Hub username |

AWS Academy credentials expire when the lab session ends. Update the three AWS secrets at the start of each new session before running a release.

### Source control

`main` is protected: changes go in only through pull requests, and the Build pipeline must pass before merging.

## Known limitations

- Recipes added through the form are saved inside the container, so they are lost on the next deploy. The recipes in `recipes/` are part of the image and always present.
- The app is served over HTTP only.

## License

MIT, see [LICENSE](LICENSE).

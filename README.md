<div align="center">

# CHITTHI

### A place for good conversations to find their people.

**Write a thought. Find a voice. Keep the conversation moving.**

[Open CHITTHI](https://fast-api-2-0.onrender.com) · [API documentation](https://fast-api-lxcx.onrender.com/docs)

</div>

---

CHITTHI is a community conversation app built around people, posts, and the connections between them. A post can travel beyond its author: people can discover profiles, follow one another, respond with text or images, and shape a personal space that feels like theirs.

The product is built with a deliberately lightweight frontend—plain HTML, CSS, and JavaScript—backed by a FastAPI service and PostgreSQL. It is a full-stack project with a real account system, relational data, migrations, and separate local and hosted environments.

## What you can do

- **Create an account and sign in** with email and password. Protected API actions use expiring JWT bearer tokens.
- **Publish posts** with text, a picture, or both. Browse a paginated feed with automatic loading as you scroll.
- **Reply to posts** with text and images, and remove your own replies.
- **Like and unlike posts** with likes stored by the backend. Dislikes and saved-post lists are currently stored in the browser for that account.
- **Find people by username** and open their profiles.
- **Follow and unfollow accounts**, then switch between the general feed and posts from followed people.
- **Build a personal profile** with a username, an About section, a profile picture, and a profile background. Profile media is stored with the account so it can be seen by other users and devices.
- **Personalize your view** with light or dark mode and a custom app wallpaper. These appearance preferences are local to the browser.
- **Manage content with ownership checks.** Members can delete their own posts and accounts. The configured admin can remove any post or another account.
- **Move through profile sections** for posts, saved posts, liked posts, followers, and following.

## A quick look at the architecture

```mermaid
flowchart LR
    Browser[Browser<br/>HTML · CSS · JavaScript] -->|HTTP + JSON| API[FastAPI<br/>JWT authentication · REST API]
    API --> DB[(PostgreSQL<br/>users · posts · replies · follows · likes)]
    API --> Media[Profile and post media<br/>stored with application data]
    Static[Render Static Site] --> Browser
    API --> Neon[Neon PostgreSQL in hosted deployment]
```

### Technology

| Layer | Technology |
| --- | --- |
| Frontend | HTML, CSS, vanilla JavaScript; no frontend framework or build step |
| API | Python 3.12, FastAPI, Uvicorn |
| Persistence | PostgreSQL, SQLAlchemy, Alembic migrations |
| Authentication | OAuth2 password flow and JWT bearer tokens; hashed passwords |
| Local development | Docker Compose, PostgreSQL 18, Python HTTP server for the frontend |
| Hosted deployment | Render Static Site + Render Web Service + Neon PostgreSQL |

## Repository layout

```text
.
├── app/
│   ├── routers/              # Auth, users, posts, follows, votes, replies
│   ├── config.py             # Environment-based settings
│   ├── database.py           # SQLAlchemy engine, session, and base
│   ├── main.py               # FastAPI app, CORS, router registration
│   ├── models.py             # PostgreSQL tables and relationships
│   ├── oauth2.py             # JWT creation, user lookup, admin checks
│   ├── schemas.py            # Request and response models
│   └── utils.py              # Password hashing and verification
├── alembic/
│   └── versions/             # Versioned database changes
├── frontend/
│   ├── js/                   # Ordered JavaScript modules
│   ├── config.js             # Local-versus-hosted API address
│   ├── index.html
│   └── styles.css
├── Dockerfile
├── docker-compose-dev.yml
├── docker-compose-prod.yml
├── alembic.ini
└── requirements.txt
```

## Run it locally

### Prerequisites

- Docker Desktop with Docker Compose
- Python 3 for serving the static frontend (or the VS Code Live Server extension)
- A local `.env` file, which is ignored by Git

From the repository root, create a `.env` file with local values:

```dotenv
DATABASE_PASSWORD=choose-a-local-postgres-password
SECRET_KEY=paste-a-long-random-secret-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ADMIN_USER_ID=
```

Generate a strong secret locally with:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into `SECRET_KEY`. Do not commit `.env`, `.env.production`, database credentials, or real secret keys.

Build the API image, start PostgreSQL, apply migrations, and start the API:

```powershell
docker compose -p fastapi_2 --env-file .env -f docker-compose-dev.yml build api
docker compose -p fastapi_2 --env-file .env -f docker-compose-dev.yml up -d postgres
docker compose -p fastapi_2 --env-file .env -f docker-compose-dev.yml run --rm api alembic upgrade head
docker compose -p fastapi_2 --env-file .env -f docker-compose-dev.yml up -d api
```

In a **second PowerShell window**, from the repository root, serve the frontend:

```powershell
python -m http.server 5500 --directory frontend
```

Open the app at **http://localhost:5500**. The frontend detects localhost and uses **http://localhost:8000** for its API. The API's interactive docs are at **http://localhost:8000/docs**.

To stop the development services while keeping the PostgreSQL volume and its data:

```powershell
docker compose -p fastapi_2 --env-file .env -f docker-compose-dev.yml down
```

### Local ports and data

| Address | Purpose |
| --- | --- |
| `localhost:5500` | Static frontend during development |
| `localhost:8000` | Development API and Swagger docs |
| `localhost:5432` | PostgreSQL inside the Compose network; it is not published to the host by the dev file |
| `localhost:8080` | Port used by the separate production-style Compose configuration |

The development Compose project uses a named PostgreSQL volume so data survives ordinary container restarts and `docker compose down`. Avoid `down -v` unless you intend to delete that local database volume.

`docker-compose-prod.yml` is a local production-style Compose setup that uses the `souvik73/fastapi` image and its own database volume. It is separate from the Render deployment, which builds from GitHub and connects to Neon.

## Accounts and admin access

Admin access uses the account's database ID from an environment setting; it is not a separate username/password or a public promotion endpoint.

- For local development, set `ADMIN_USER_ID` in `.env` to the ID of your local account. Use `GET /users/me` in the local API docs to find it.
- For Render, set `ADMIN_USER_ID` in the backend Web Service's Environment settings to the ID of your account in the **production Neon database**. That ID can differ from the local one.
- After the setting changes, Render restarts the API. Log out and sign in again so the frontend reloads your profile permissions.
- Regular users may delete their own posts and account. Only the configured admin can delete another user's post or account. The API enforces these permissions even if a client manually sends a request.

Keep `.env` and `.env.production` out of GitHub. Add environment values through Render's Environment settings instead of hardcoding them in the repository.

## API overview

Every `/users/me`, `/posts`, `/posts/{id}`, `/posts/{id}/like`, `/posts/{id}/replies`, follow, and delete action that changes data requires a bearer token unless noted by the endpoint.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/users/` | Register an account |
| `POST` | `/login` | Exchange email and password for a JWT access token |
| `GET`, `PATCH`, `DELETE` | `/users/me` | Read, edit, or delete the signed-in account |
| `GET` | `/users/search?username=...` | Search accounts by username |
| `GET` | `/users/{username}` | Read a public profile |
| `POST`, `DELETE` | `/users/{username}/follow` | Follow or unfollow an account |
| `GET` | `/users/{username}/followers` | List followers |
| `GET` | `/users/{username}/following` | List followed accounts |
| `GET`, `POST` | `/posts/` | Browse a page of posts or publish a post |
| `GET`, `PUT`, `DELETE` | `/posts/{id}` | Read, edit, or delete a post (delete by owner or admin) |
| `GET`, `POST`, `DELETE` | `/posts/{post_id}/like` | Read like status, like, or unlike a post |
| `GET`, `POST` | `/posts/{post_id}/replies` | List or add replies |
| `DELETE` | `/replies/{reply_id}` | Delete your own reply |
| `DELETE` | `/users/{user_id}` | Admin-only account removal |

FastAPI generates interactive request and response documentation at `/docs` for both local and deployed APIs.

## Deploy on Render

This repository is configured for separate frontend and backend services:

1. Push commits to the connected GitHub branch.
2. Render deploys the Static Site from `frontend/` and the Python Web Service from the repository.
3. The backend Start Command runs the schema migration before starting Uvicorn:

   ```text
   alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

4. Set the backend environment variables in Render. The application reads the database connection, JWT configuration, allowed frontend origin, and optional admin account ID from the environment.
5. Connect the backend to the production PostgreSQL database (Neon in the current deployment). The frontend `config.js` uses localhost for local hosts and the hosted API URL otherwise.

The current hosted links are [CHITTHI](https://fast-api-2-0.onrender.com) and [API docs](https://fast-api-lxcx.onrender.com/docs).

## Data and media notes

- Passwords are hashed; the API never returns the password field.
- Profile pictures and profile backgrounds are saved to the account in PostgreSQL so they can appear on other users' profiles.
- The frontend can migrate profile media previously saved in the same browser to the backend after that account signs in.
- Post and reply images are compressed in the browser and stored with their content in PostgreSQL. This keeps the project self-contained; a larger media workload would be better served by object storage.
- Saved posts, dislikes, theme choice, and the app wallpaper are currently browser-local. They do not synchronize to other browsers or devices.
- `FRONTEND_ORIGINS` accepts comma-separated origins. Include the exact deployed frontend origin (without a trailing slash) and keep local development origins available.

## Project status

CHITTHI is an actively evolving full-stack project. Its current focus is the core social loop—profiles, discovery, following, posts, and replies—on a small, understandable stack. The frontend is split into ordered JavaScript modules so the app can grow without introducing a framework build pipeline.

# Calculator Final Project

A FastAPI web application where users register, log in, and save calculations (BREAD: browse, read, edit, add, delete). This is the final project for the course. It is built on the instructor's Module 14 project, [kaw393939/module14_is601](https://github.com/kaw393939/module14_is601), which provided the starting application (user authentication, the BREAD calculation endpoints and the test setup).

- **GitHub:** https://github.com/rh480/CalculatorFinalProject
- **Docker Hub:** https://hub.docker.com/r/rh48/601_finalproject

## Features

**Base application (from the starter project)**
- User registration and login with JWT authentication and bcrypt password hashing
- Calculations per user: addition, subtraction, multiplication, division (any number of inputs)
- Dashboard to add, view, edit and delete calculations

**New feature 1: Additional calculation types (power and modulus)**
- `power` (`2, 3, 2` gives `(2^3)^2 = 64`) and `modulus` (`17, 5, 3` gives `(17 % 5) % 3 = 2`), evaluated left to right
- Rules: the exponent must be between -1000 and 1000, `0 ^ 0 = 1`, zero cannot be raised to a negative power, results must be real and must not overflow, and modulus by zero is rejected
- Invalid input returns a 400 or 422 with a clear message instead of a server error

**New feature 2: User profile and password change**
- `/profile` page: edit first name, last name, username, and email
- Change password (requires the current password, a strong new password with all criteria met and a confirmation)
- After a password change the user is logged out and must sign in again with the new password

**Dashboard improvements**
- Greeting by time of day, color-coded badges for each calculation type, and a usage summary (total calculations, most used type, count per type)
- Refreshed with a purple theme, and Login/Register links in the header for logged-out visitors

## Tech stack

FastAPI, SQLAlchemy 2, PostgreSQL, Pydantic v2, Jinja2 + Tailwind (CDN) + vanilla JavaScript, python-jose (JWT), passlib/bcrypt, pytest + pytest-cov, Playwright, Docker, GitHub Actions.

## Project structure

```
CalculatorFinalProject/
├── app/
│   ├── auth/
│   │   ├── dependencies.py     # get_current_user, get_current_active_user, get_current_db_user
│   │   ├── jwt.py              # token creation/verification, password hashing
│   │   └── redis.py            # optional token blacklist
│   ├── core/
│   │   └── config.py           # settings from environment variables
│   ├── models/
│   │   ├── calculation.py      # Addition, Subtraction, Multiplication, Division, Power, Modulus
│   │   └── user.py             # User (register, authenticate, change_password, update_profile)
│   ├── operations/
│   │   └── __init__.py         # add, subtract, multiply, divide, power, modulus
│   ├── schemas/
│   │   ├── base.py             # shared user schema pieces
│   │   ├── calculation.py      # calculation request/response schemas
│   │   ├── token.py            # token response schema
│   │   └── user.py             # user, password-strength and password-update schemas
│   ├── database.py             # engine, session, get_db
│   ├── database_init.py        # creates tables on container start
│   └── main.py                 # web page routes + API routes
├── templates/
│   ├── layout.html             # shared navigation bar
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html          # list + create calculations
│   ├── view_calculation.html
│   ├── edit_calculation.html
│   └── profile.html            # edit profile + change password
├── static/
│   ├── css/style.css
│   └── js/script.js
├── tests/
│   ├── conftest.py             # fixtures: test database, db_session, live server, browser
│   ├── unit/
│   │   └── test_calculator.py
│   ├── integration/
│   │   ├── test_calculation.py
│   │   ├── test_calculation_schema.py
│   │   ├── test_database.py
│   │   ├── test_dependencies.py
│   │   ├── test_schema_base.py
│   │   ├── test_user.py
│   │   └── test_user_auth.py
│   └── e2e/
│       └── test_fastapi_calculator.py
├── .github/workflows/test.yml  # CI/CD: test, security scan, deploy
├── Dockerfile
├── docker-compose.yml
├── init-db.sh                  # creates the test database
├── pytest.ini
└── requirements.txt
```

## How to run the app

### Option 1: Docker (recommended)

```bash
git clone https://github.com/rh480/CalculatorFinalProject.git
cd CalculatorFinalProject
docker compose up --build
```

Open http://localhost:8000 (API docs at http://localhost:8000/docs). The database tables are created on startup.

Stop with `Ctrl+C`, then run `docker compose down` to remove the containers (add `-v` to also delete the database data).

### Option 2: Locally with a virtual environment

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
docker compose up -d db           # PostgreSQL only
uvicorn app.main:app --reload
```

### Configuration

The defaults work for local development (see `app/core/config.py`). To override them, create a `.env` file (it is git-ignored):

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/fastapi_db` | Database connection |
| `JWT_SECRET_KEY` / `JWT_REFRESH_SECRET_KEY` | placeholder | **Change in production** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 30 | Token lifetime |
| `BCRYPT_ROUNDS` | 12 | Password hashing cost |

No secrets are stored in the repository.

## Using the app

1. Go to `/register` and create an account. The password needs 8 or more characters, with an uppercase letter, a lowercase letter, a digit and a special character.
2. Log in with the account you registered. 
3. On the dashboard choose a type (add, subtract, multiply, divide, power, or modulus), enter the numbers and submit.
4. View, edit, or delete a calculation from the list.
5. Click **My Profile** in the navigation bar to change your name, username or email, or to change your password.

### Screenshots

**Github Actions**

![Github Actions](screenshots/FinalGithubActions.png)

**DockerHub**

![DockerHub](screenshots/FinalDockerHub.png)

**Homepage**

![Homepage](screenshots/FinalHomePage.png)

**Register**

![Register page](screenshots/FinalRegister.png)

**Login**

![Login page](screenshots/FinalLogin.png)

**Dashboard**

![Dashboard with calculations](screenshots/FinalDashboard.png)

**Profile**

![Profile page](screenshots/FinalProfilePage.png)

## API overview

Interactive docs are available at `/docs`.

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Log in (JSON), returns a token |
| POST | `/auth/token` | Log in (form, used by Swagger) |
| GET | `/users/me` | Current user's profile |
| PATCH | `/users/me` | Update name, username and/or email (409 if taken) |
| POST | `/users/me/password` | Change password (204; 400 if the current password is wrong; 422 if the new one is weak) |
| GET / POST | `/calculations` | List / create calculations |
| GET / PUT / DELETE | `/calculations/{id}` | Read / edit / delete one calculation |
| GET | `/health` | Health check |

## How to run the tests

The tests need PostgreSQL. The test setup drops and recreates the tables in `DATABASE_URL`, so use a throwaway database (the Docker one is fine).

```bash
docker compose up -d db
source venv/bin/activate
playwright install chromium       # one time, for the browser tests
pytest                            # everything, with a coverage report
```

Run one group at a time:

```bash
pytest tests/unit/
pytest tests/integration/
pytest tests/e2e/
```

For a clean database first: `docker compose down -v && docker compose up -d db`.

**What is tested (positive and negative cases)**
- **Unit:** each calculator operation, including edge cases (`0^0`, zero to a negative power, modulus by zero, exponent limits)
- **Integration:** the User model (hashing, registration, authentication, `change_password`, `update_profile`), schemas (password strength, `PasswordUpdate`, calculation types), dependencies (`get_current_db_user`), and the API routes run in-process with `TestClient` (profile, password, calculations)
- **End-to-end (Playwright):** register, log in, create, edit and delete calculations, and the full profile flow: update the profile, change the password, check the old password is rejected, and log in with the new one. It also covers the error cases: mismatched, weak or unchanged password, wrong current password, username or email already taken, invalid email, and the logged-out redirect.

## Docker Hub

The image is published at https://hub.docker.com/r/rh48/601_finalproject (tags `latest` and the commit SHA).

```bash
docker pull rh48/601_finalproject:latest
```

The image needs a database. The easiest way to run everything is `docker compose up` from this repository.

## CI/CD

`.github/workflows/test.yml` runs on every push and pull request to `main`:

1. **test:** starts PostgreSQL, installs dependencies and Playwright, then runs the unit, integration and E2E tests with coverage.
2. **security:** builds the image and scans it with Trivy (fails on fixable CRITICAL or HIGH vulnerabilities).
3. **deploy** (only on `main`): builds the image and pushes it to Docker Hub using the `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` repository secrets.

## Security notes

- Passwords are hashed with bcrypt and are never returned by the API.
- Profile updates use an allow-list of fields (name, username, email), so a request cannot change the password, `is_active` or `is_verified` this way.
- `/users/me` always means the logged-in user, so one user cannot edit another.
- Changing a password requires the current one and a strong new one (checked on both the front end and the server).
- Duplicate usernames and emails return 409, and wrong credentials return a generic error.
- User-supplied text is written to the page with `textContent`, not `innerHTML`.
- The container runs as a non-root user and the image is scanned in CI.

## Reflection
I have learned so much in this course about Python, object-oriented programming, databases, APIs, testing, and how everything works together in the calculator application. I am proud of my understanding of the different concepts in this course and of being able to apply them in the final calculator project. I have a better understanding of the importance of every part of developing an application, such as making sure each part is organized, tested, and structured in a way that's easy to maintain. In this final project, I used the factory and inheritance structure to add power and modulus as small subclasses, which showed me how much the earlier modules helped. I also added a user profile page with password change, which brought in almost everything I learned in this course, including SQLAlchemy models, Pydantic validation, bcrypt hashing, JWT authentication, FastAPI routes, front-end JavaScript, and unit, integration, and Playwright tests. This course has changed how I approach programming and made it less intimidating. I now think about structure, testing, and security while I write code instead of afterward.

Implementing the new features in this final project was definitely a challenge, and I learned a lot from the parts that broke. I tried to add tests for everything I implemented. For example, an invalid edit such as 2 to the power of 5000 returned a 500 error, so I changed the update route to return a clear 400 and added a test for it. A Playwright test for a power chain failed because the dashboard had a rule that the server didn't have, which showed me that the front-end and back-end checks have to agree. Some other tests failed for smaller reasons, such as generated usernames that were longer than the allowed limit, and I also had trouble getting Playwright and Chromium installed and found by my environment. For the profile feature, I noticed that the login dependency only decodes the token and doesn't read the database, so I wrote a new dependency to load the real user. I fixed most problems by reading error messages carefully, reproducing the problem with a small test, and fixing one thing at a time. Working slowly helped me understand how each part interacts, and splitting the work into smaller pieces made it easier to see what caused something to break. I would still like more practice with Docker and CI. There is also one limitation in my project that I would like to fix where the old login tokens stay valid until they expire even after the password changes. I think I could fix this with the Redis token blacklist, which would let me revoke them.

A lot of the course was helpful, such as reading my classmates' discussion posts, using the provided resources, following the lecture videos, and reading the comments on my modules. The discussion posts especially gave me examples of how these topics are used in a professional setting and helped my understanding of different topics. The weekly assignments did a good job of building on each other to create the final product. I really valued learning how Trivy finds vulnerabilities, but I think the course could be improved by making sure the starter project passes the scan at the start of each module, or by letting it pass with small adjustments. There were some weeks where I spent more time fixing scan failures than working on that week's topic. If the scan passed by default, the focus would stay on each week's new concept, and the security scan would be a check we add on top of it. Overall, I feel more comfortable with the skills and habits I learned during this course, and even though I don't plan to become a programmer, I will use them throughout my career in technology.


Known limitation and next steps: after a password change, existing tokens stay valid until they expire. The Redis token blacklist could be used to revoke them. I could also add delete-account and filtering the history by calculation type.

## Credits

Starter project by the instructor: https://github.com/kaw393939/module14_is601.

Everything beyond that starter is my own work:
- the power and modulus calculation types
- the user profile and password change feature
- the refactors and additional unit, integration and end-to-end tests described above
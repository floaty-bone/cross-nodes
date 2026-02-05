from invoke import task
import os

@task
def install(c):
    c.run("uv sync --install")  # Install dependencies using uv sync
@task
def backend_local(c):
    """Start the backend with uvicorn locally"""
    c.run("uvicorn src.main:app --reload")

@task
def migrate_local(c, message="Auto migration"):
    """Create a new migration"""
    c.run(f'alembic revision --autogenerate -m "{message}"')

@task
def upgrade(c):
    """Apply all pending migrations"""
    c.run("alembic upgrade head")

@task
def downgrade(c, revision="-1"):
    """Rollback migrations"""
    c.run(f"alembic downgrade {revision}")

@task
def migration_history(c):
    """Show migration history"""
    c.run("alembic history --verbose")
@task
def migrate(c):
    """Create new migration based on model changes in the docker"""
    c.run("docker exec -i syntra_backend uv run alembic upgrade head")
@task
def makeMigration(c, message="Auto migration in docker"):
    """Create a new migration in the docker"""
    c.run(f'docker exec -i syntra_backend uv run alembic revision --autogenerate -m "{message}"')
"""
@task
def frontend(c):
    with c.cd("../web"):  # go to frontend folder
        c.run("npm run dev")

@task
def dev(c):
    # Start frontend in a new terminal (Windows only)
    c.run("start cmd /k invoke frontend", asynchronous=True)
    # Start backend in the current terminal
    c.run("invoke backend")
"""
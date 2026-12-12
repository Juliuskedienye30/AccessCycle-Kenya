"""Application factory: configuration, security headers, logging, health check, error handling, CLI."""
import logging
import json
import os
import time
import uuid

import click
from flask import Flask, g, jsonify, request
from flask_cors import CORS
from flask_migrate import Migrate
from sqlalchemy import text
from werkzeug.exceptions import HTTPException

from .extensions import db
from .models import User
from .seed import seed

migrate = Migrate()


def create_app(cfg=None):
    app = Flask(__name__)
    production = os.getenv("APP_ENV") == "production"
    db_url = os.getenv("DATABASE_URL", "sqlite:///inua.db")
    if db_url.startswith("postgres://"):  # some hosts still hand out the old scheme
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config.update({
        "SQLALCHEMY_DATABASE_URI": db_url,
        "SECRET_KEY": os.getenv("SECRET_KEY", "dev-only"),
        "MAX_CONTENT_LENGTH": 5 * 1024 * 1024,
        "TOKEN_TTL_SECONDS": int(os.getenv("TOKEN_TTL_SECONDS", str(7 * 86400))),
        "AUTO_CREATE_DB": os.getenv("AUTO_CREATE_DB", "0" if production else "1") == "1",
        **(cfg or {}),
    })
    if production and (app.config["SECRET_KEY"] in ("dev-only", "change-me") or len(app.config["SECRET_KEY"]) < 32):
        raise RuntimeError("Set SECRET_KEY to a random value of at least 32 characters in production")

    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
    if os.getenv("TRUST_PROXY") == "1":  # behind nginx or a load balancer: use the real client IP
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    CORS(app, origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","))
    db.init_app(app)
    migrate.init_app(app, db)
    from . import ratelimit
    ratelimit.reset()

    @app.before_request
    def start_timer():
        g.t0 = time.time()
        g.request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]

    @app.after_request
    def finish(resp):
        resp.headers.update({
            "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
            "Content-Security-Policy": "default-src 'none'; connect-src 'self'; frame-ancestors 'none'", "Cache-Control": "no-store",
            "X-Request-ID": getattr(g, "request_id", "-"),
        })
        if production:
            resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        if request.path != "/api/health":  # path only: never log query strings, headers or bodies
            app.logger.info("%s %s %s %dms rid=%s", request.method, request.path, resp.status_code, (time.time() - getattr(g, "t0", time.time())) * 1000, getattr(g, "request_id", "-"))
        return resp

    @app.get("/api/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify(status="ok")
        except Exception:
            return jsonify(status="database unavailable"), 503

    @app.errorhandler(Exception)
    def handle_error(e):
        if isinstance(e, HTTPException):
            return jsonify(error=e.description), e.code
        db.session.rollback()
        app.logger.exception("unhandled error rid=%s", getattr(g, "request_id", "-"))
        return jsonify(error="Something went wrong"), 500  # never expose stack traces

    from .routes import register
    register(app)

    @app.cli.command("grant-admin")
    @click.argument("email")
    def grant_admin(email):
        """Promote an existing account to administrator."""
        user = User.query.filter_by(email=email.lower()).first()
        if not user:
            raise click.ClickException("No account with that email")
        user.role = "admin"
        db.session.commit()
        click.echo("Done")

    @app.cli.command("seed")
    def seed_command():
        """Insert sample jobs and courses if the database is empty."""
        seed()
        click.echo("Seeded")

    @app.cli.command("seed-demo")
    @click.option("--force", is_flag=True, help="Allow in production (do not use on a real system).")
    def seed_demo_command(force):
        """Create demo learner, employer and admin accounts for presentations."""
        if production and not force:
            raise click.ClickException("Refusing to create well-known demo accounts in production. Use a staging server, or pass --force if you are sure.")
        from .demo import seed_demo
        for line in seed_demo():
            click.echo(line)

    @app.cli.command("load-content")
    def load_content_command():
        """Load or refresh the course curriculum from backend/content/*.json (keeps learner progress)."""
        from .routes.curriculum import load_content
        for line in load_content(os.path.join(os.path.dirname(app.root_path), "content")):
            click.echo(line)

    @app.cli.command("import-partner-jobs")
    @click.argument("path", type=click.Path(exists=True, dir_okay=False, readable=True))
    def import_partner_jobs_command(path):
        """Import an authorized partner feed JSON export; imported jobs need admin approval."""
        try:
            with open(path, encoding="utf-8") as feed_file:
                data = json.load(feed_file)
        except json.JSONDecodeError as exc:
            raise click.ClickException(f"Invalid feed JSON: {exc.msg}") from exc
        from .services.job_feed import import_partner_feed
        try:
            report = import_partner_feed(data)
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
        click.echo(f"Created {report['created']}, updated {report['updated']}, unchanged {report['unchanged']} partner jobs.")

    if app.config["AUTO_CREATE_DB"]:
        with app.app_context():
            db.create_all()
            seed()
            content = os.path.join(os.path.dirname(app.root_path), "content")
            if os.path.isdir(content) and not app.config.get("TESTING"):
                from .routes.curriculum import load_content
                load_content(content)
    return app

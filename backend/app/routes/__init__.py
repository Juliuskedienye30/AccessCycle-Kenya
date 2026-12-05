from . import accessibility, admin, ai, auth, business, career, curriculum, employer, jobs, learning, profile


def register(app):
    for module in (accessibility, admin, ai, auth, business, career, curriculum, employer, jobs, learning, profile):
        app.register_blueprint(module.bp)

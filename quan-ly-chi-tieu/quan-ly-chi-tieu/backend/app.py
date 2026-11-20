from contextlib import closing
from importlib import import_module
from pathlib import Path

from flask import Blueprint, Flask, jsonify, redirect, request, url_for

from db import DATABASE, close_db, connect_db, init_db
import demo


FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
MODULES = {
    "transactions": "Giao dịch",
    "budgets": "Ngân sách",
    "stats": "Thống kê",
    "search": "Tìm kiếm",
}
DEMO_ROUTES = (
    ("/api/transactions", demo.transactions),
    ("/api/alerts", demo.alerts),
    ("/api/stats/summary", demo.summary),
    ("/api/stats/by-category", demo.by_category),
)


def register_modules(app):
    active = set()
    for name in MODULES:
        module = import_module(f"modules.{name}")
        blueprints = {value for value in vars(module).values()
                      if isinstance(value, Blueprint) and value.import_name == module.__name__}
        for blueprint in sorted(blueprints, key=lambda item: item.name):
            app.register_blueprint(blueprint)
        if blueprints:
            active.add(name)
    return active


def create_app(database=DATABASE):
    app = Flask(__name__, static_folder=str(FRONTEND), static_url_path="")
    app.config["DATABASE"] = database
    app.teardown_appcontext(close_db)
    with closing(connect_db(database)) as db:
        init_db(db)

    active = register_modules(app)
    get_paths = {rule.rule for rule in app.url_map.iter_rules() if "GET" in rule.methods}
    for path, view in DEMO_ROUTES:
        if path not in get_paths:
            app.add_url_rule(path, view_func=view)

    @app.get("/")
    def dashboard():
        return app.send_static_file("index.html")

    @app.get("/<any(transactions,budgets,stats,search):page>.html")
    def module_page(page):
        if page in active:
            return app.send_static_file(f"{page}.html")
        return redirect(url_for("dashboard", pending=page))

    @app.errorhandler(404)
    def missing_page(error):
        if request.path.startswith("/api/"):
            return jsonify(error="Không tìm thấy API."), 404
        return error

    return app


if __name__ == "__main__":
    create_app().run(port=5000)


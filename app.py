from flask import Flask
from datetime import datetime

from config import Config
from extensions import init_extensions
from auth.routes import auth_bp
from home.routes import home_bp
from analyzer.routes import analyzer_bp
from search.routes import search_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions (db, migrate, login_manager, csrf)
    init_extensions(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(analyzer_bp)
    app.register_blueprint(search_bp)
    

    # Template 全域變數
    @app.context_processor
    def inject_year():
        return {"current_year": datetime.utcnow().year}

    return app


if __name__ == "__main__":
    app = create_app()
    app.debug = True  # 強制開啟 debug
    app.run()

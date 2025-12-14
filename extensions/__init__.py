from .database import db
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from database.models import User
# 於模組層級建立各個實體（先建立，後面交給 init_extensions 初始化，方便整個專案共用同一個實例。

migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 將所有 extension 與 Flask app 綁定。這樣 app.py 只要呼叫一次 init_extensions(app) 即可初始化所有東西
def init_extensions(app):   
    # 初始化資料庫（SQLAlchemy），與 Flask app 綁定，之後在 blueprint 裡就能 import db 並建立 models。
    db.init_app(app)

    # 初始化資料庫遷移支援（flask-migrate）
    # 將 migrate 綁上 app 與 db，使 flask db 系列指令可用
    migrate.init_app(app, db)

    # 初始化登入管理（flask-login），啟用登入管理器（必須在 app 初始化時註冊）。
    login_manager.init_app(app)
    
    # 若未登入時，redirect 到哪個 endpoint（設定為 auth 中的 login）
    login_manager.login_view = "auth.login"
    
    # 登入攔截時 flash 的訊息
    login_manager.login_message = "請先登入以使用該功能"

    # 初始化 CSRF 保護（Flask-WTF 擴充）、啟用 CSRF 全站保護（Flask-WTF 的 CSRF token 驗證）。
    csrf.init_app(app)

    # 可在此加入其他全域設定，例如 session cookie 設定
    # app.config.setdefault('SESSION_COOKIE_SECURE', True)

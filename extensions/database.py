#SQLAlchemy 類別。這是用來在 Flask 裡面建立 ORM（物件關聯對應）的核心物件。

from flask_sqlalchemy import SQLAlchemy

# 建立 SQLAlchemy 的實例，這個物件在整個專案中共享，不在這裡綁定 app（延後用 db.init_app(app) 初始化），以便支援工廠模式（create_app()）。

db = SQLAlchemy()





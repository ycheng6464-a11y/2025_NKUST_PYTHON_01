from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from .forms import LoginForm, RegisterForm
from extensions import db, login_manager
from database.models import User

auth_bp = Blueprint("auth", __name__, template_folder="templates")



# -------------------------------
# Flask-Login user loader
# -------------------------------
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("analyzer.upload_image"))

    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        password = form.password.data

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("帳號已存在，請選擇其他帳號", "danger")
            return render_template("auth/register.html", form=form)

        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password_hash=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        flash("註冊成功，請登入", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


# ------------------------
# 登入
# ------------------------
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("analyzer.upload_image"))

    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data.strip()
        password = form.password.data

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()

            flash("登入成功", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("home.index"))
        else:
            flash("帳號或密碼錯誤", "danger")

    return render_template("auth/login.html", form=form)



# -------------------------------
# Logout
# -------------------------------
@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("您已登出", "info")
    return redirect(url_for("home.landing"))

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length

class LoginForm(FlaskForm):
    username = StringField(
        "帳號",
        validators=[DataRequired(message="請輸入帳號")]
    )
    password = PasswordField(
        "密碼",
        validators=[DataRequired(message="請輸入密碼")]
    )
    submit = SubmitField("登入")


class RegisterForm(FlaskForm):
    username = StringField(
        "帳號",
        validators=[
            DataRequired(message="請輸入帳號"),
            Length(min=3, max=50, message="帳號長度需介於 3~50 字")
        ]
    )
    password = PasswordField(
        "密碼",
        validators=[
            DataRequired(message="請輸入密碼"),
            Length(min=6, message="密碼至少 6 個字元")
        ]
    )
    confirm = PasswordField(
        "確認密碼",
        validators=[
            DataRequired(message="請再次輸入密碼"),
            EqualTo("password", message="密碼輸入不一致")
        ]
    )
    submit = SubmitField("註冊")

from os import getenv

class DevConfig:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///mydatabase.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECRET_KEY = "secret-key-sdsfs"
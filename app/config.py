import os

SCIEZKA_DANYCH = "dane/zamowienia.csv"
SECRET_KEY = os.environ.get("SECRET_KEY", "tajny-klucz-rozwojowy")
WTF_I18N_ENABLED = False
MAX_CONTENT_LENGTH = 1024 * 1024
SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///panel.db")
SQLALCHEMY_ECHO = False
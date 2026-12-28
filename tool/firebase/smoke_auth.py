"""From tool/firebase run:
firebase emulators:exec --only auth --project demo-moteros "python3 smoke_auth.py"
"""
import json
import secrets
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = "http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/accounts:"


def call(action, **data):
    req = Request(BASE + action + "?key=demo-moteros",
                  data=json.dumps(data).encode(),
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=5) as response:
        return json.load(response)


def main():
    email = secrets.token_hex(12) + "@example.invalid"
    password = secrets.token_urlsafe(24)
    creds = dict(email=email, password=password, returnSecureToken=True)
    user = call("signUp", **creds)
    try:
        session = call("signInWithPassword", **creds)
        if session["localId"] != user["localId"] or not session["idToken"]:
            raise RuntimeError("Unexpected session")
        try:
            call("signInWithPassword", **{**creds, "password": "incorrect"})
        except HTTPError as error:
            if error.code != 400 or json.load(error)["error"]["message"] not in (
                "INVALID_PASSWORD", "INVALID_LOGIN_CREDENTIALS"
            ):
                raise
        else:
            raise RuntimeError("Wrong password accepted")
    finally:
        call("delete", idToken=user["idToken"])
    print("Auth emulator OK")


if __name__ == "__main__":
    main()

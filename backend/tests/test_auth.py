from services import security


def test_signup_returns_token_and_user(client):
    res = client.post(
        "/auth/signup", json={"email": "A@Example.com", "password": "password123"}
    )
    assert res.status_code == 201
    body = res.json()
    assert body["token"]
    assert body["user"]["email"] == "a@example.com"  # normalised to lower case


def test_password_is_hashed_not_stored(client):
    from services import users

    client.post(
        "/auth/signup", json={"email": "a@example.com", "password": "password123"}
    )
    stored = users.get_user_by_email("a@example.com")
    assert "password123" not in stored["password_hash"]
    assert security.verify_password("password123", stored["password_hash"])


def test_duplicate_email_rejected(client):
    creds = {"email": "a@example.com", "password": "password123"}
    assert client.post("/auth/signup", json=creds).status_code == 201
    assert client.post("/auth/signup", json=creds).status_code == 409


def test_weak_password_and_bad_email_rejected(client):
    short = client.post(
        "/auth/signup", json={"email": "a@example.com", "password": "short"}
    )
    bad_email = client.post(
        "/auth/signup", json={"email": "not-an-email", "password": "password123"}
    )
    assert short.status_code == 422
    assert bad_email.status_code == 422


def test_login_success_and_me(client):
    creds = {"email": "a@example.com", "password": "password123"}
    client.post("/auth/signup", json=creds)

    res = client.post("/auth/login", json=creds)
    assert res.status_code == 200

    me = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {res.json()['token']}"}
    )
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "a@example.com"


def test_wrong_password_and_unknown_email_look_identical(client):
    client.post(
        "/auth/signup", json={"email": "a@example.com", "password": "password123"}
    )
    wrong = client.post(
        "/auth/login", json={"email": "a@example.com", "password": "wrong-password"}
    )
    unknown = client.post(
        "/auth/login", json={"email": "nobody@example.com", "password": "password123"}
    )
    assert wrong.status_code == unknown.status_code == 401
    # Same message, so an attacker cannot learn which emails have accounts.
    assert wrong.json() == unknown.json()


def test_lockout_after_repeated_failures(client):
    client.post(
        "/auth/signup", json={"email": "a@example.com", "password": "password123"}
    )
    bad = {"email": "a@example.com", "password": "wrong-password"}
    for _ in range(8):
        assert client.post("/auth/login", json=bad).status_code == 401

    assert client.post("/auth/login", json=bad).status_code == 429
    # Even the correct password is refused while locked out.
    good = {"email": "a@example.com", "password": "password123"}
    assert client.post("/auth/login", json=good).status_code == 429


def test_protected_routes_need_a_valid_token(client):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/documents").status_code == 401
    assert client.post("/chat", json={"question": "hi"}).status_code == 401
    assert client.get(
        "/documents", headers={"Authorization": "Bearer not-a-real-token"}
    ).status_code == 401


def test_tampered_token_rejected(client, signup):
    headers = signup("a@example.com")
    token = headers["Authorization"].split(" ")[1]
    tampered = token[:-3] + ("aaa" if not token.endswith("aaa") else "bbb")
    res = client.get("/auth/me", headers={"Authorization": f"Bearer {tampered}"})
    assert res.status_code == 401
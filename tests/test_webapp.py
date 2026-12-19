from webapp import create_app

def test_accounts():
    app = create_app({"TESTING": True, "SECRET_KEY": "test-only", "SQLALCHEMY_DATABASE_URI": "sqlite://", "SESSION_COOKIE_SECURE": False, "RATELIMIT_ENABLED": False})
    a, b = app.test_client(), app.test_client()
    assert a.get("/api/profile").status_code == 401
    def post(client, path, data):
        token = client.get("/api/csrf").json["token"]
        return client.post(path, json=data, headers={"X-CSRFToken": token})
    for client, name in [(a,"alice"),(b,"bob")]:
        data = {"username":name,"password":"test-password"}
        assert post(client,"/api/register",data).status_code == 201
        assert post(client,"/api/login",data).status_code == 200
    assert a.put("/api/profile",json={"skills":["Python"]}).status_code == 400
    token = a.get("/api/csrf").json["token"]
    assert a.put("/api/profile",json={"skills":["Python"]},headers={"X-CSRFToken":token}).status_code == 200
    assert b.get("/api/profile").json["skills"] == []
    assert post(a,"/api/logout",{}).status_code == 200
    assert a.get("/api/profile").status_code == 401

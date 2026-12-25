def test_cors_frontend_local(api):
    headers = {
        "Origin": "http://localhost:5174",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type",
    }
    response = api.options("/chatbot/messages", headers=headers)
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == headers["Origin"]
    headers["Origin"] = "https://untrusted.example.org"
    response = api.options("/chatbot/messages", headers=headers)
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers

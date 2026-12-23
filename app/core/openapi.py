from fastapi import FastAPI


def simplify_login_docs(app: FastAPI):
    original_openapi = app.openapi

    def openapi():
        schema = original_openapi()
        # On simplifie Swagger seulement : le formulaire OAuth2 reste intact.
        body = schema["paths"]["/auth/login"]["post"]["requestBody"]["content"]
        reference = body["application/x-www-form-urlencoded"]["schema"]["$ref"]
        name = reference.rsplit("/", 1)[-1]
        properties = schema["components"]["schemas"][name]["properties"]

        for field in ("grant_type", "scope", "client_id", "client_secret"):
            properties.pop(field, None)
        return schema

    app.openapi = openapi
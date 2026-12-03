def load_public(path="data/stage.yaml"):
    import yaml

    with open(path, "r", encoding="utf-8") as f:
        public = yaml.safe_load(f)

    docs = []
    for path, methods in public.get("paths", {}).items():
        for method, operation in methods.items():
            summary = operation.get("summary", "")
            description = operation.get("description", "")

            # Vérifie si l'endpoint nécessite une authentification
            auth_required = operation.get("security") is not None
            tag = "[SECURED] " if auth_required else ""

            # Ajoute la ligne formatée dans les docs
            docs.append(f"{tag}{method.upper()} {path}: {summary}\n{description}")

    return "\n".join(docs), public

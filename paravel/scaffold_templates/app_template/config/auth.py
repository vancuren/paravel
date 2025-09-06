
config = {
    "defaults": {"guard": "session"},
    "guards": {
        "session": {"driver": "session", "provider": "users"},
        "api": {"driver": "token", "provider": "users"},
    },
    "providers": {"users": {"driver": "orm", "model": "app.Models.User"}},
    "passwords": {"users": {"expire": 60}},
}

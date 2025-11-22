import requests

GITHUB_API = "https://api.github.com/repos/"

def extract_repo_info(repo_url: str) -> dict:
    """
    Получает фичи репозитория по ссылке GitHub.
    """

    repo_url = repo_url.replace("https://github.com/", "").rstrip("/")
    api_url = GITHUB_API + repo_url

    r = requests.get(api_url)

    if r.status_code != 200:
        raise Exception(f"GitHub API Error: {r.status_code}")

    data = r.json()

    features = {
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
        "fork": data.get("fork"),
        "archived": data.get("archived"),
        "size": data.get("size"),
        "stargazers_count": data.get("stargazers_count"),
        "watchers_count": data.get("watchers_count"),
        "forks_count": data.get("forks_count"),
        "open_issues_count": data.get("open_issues_count"),
        "owner_type": data.get("owner", {}).get("type")
    }

    return features

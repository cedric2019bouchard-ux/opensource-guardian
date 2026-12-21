
import requests


def check_vulnerabilities(owner, repo):
    url = (
        f"https://api.github.com/repos/{owner}/{repo}"
        "/dependabot/alerts"
    )

    response = requests.get(
        url,
        headers={"Accept": "application/vnd.github+json"},
        timeout=15
    )

    if response.status_code == 404:
        return {
            "available": False,
            "message": "Dependabot alerts unavailable or inaccessible."
        }

    if response.status_code == 403:
        return {
            "available": False,
            "message": "Access restricted by GitHub."
        }

    response.raise_for_status()

    alerts = response.json()

    return {
        "available": True,
        "total_alerts": len(alerts),
        "alerts": [
            {
                "package": alert.get("dependency", {})
                    .get("package", {})
                    .get("name"),
                "severity": alert.get("security_advisory", {})
                    .get("severity"),
                "status": alert.get("state"),
            }
            for alert in alerts
        ]
    }


if __name__ == "__main__":
    owner = input("GitHub username: ")
    repo = input("Repository name: ")

    try:
        result = check_vulnerabilities(owner, repo)

        print("\n===== SECURITY REPORT =====")
        print(result)

    except requests.RequestException as error:
        print(f"GitHub API error: {error}")

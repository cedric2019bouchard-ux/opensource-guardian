
import requests
from security import check_vulnerabilities


def analyze_repository(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}"

    response = requests.get(url, timeout=15)

    if response.status_code == 404:
        return {"error": "Repository not found"}

    response.raise_for_status()
    data = response.json()

    readme_url = f"{url}/readme"
    readme_response = requests.get(readme_url, timeout=15)

    checks = {
        "Description": bool(data.get("description")),
        "License": data.get("license") is not None,
        "README": readme_response.status_code == 200,
        "Issue tracking": data.get("has_issues", False),
        "Topics": bool(data.get("topics")),
    }

    score = round(
        sum(checks.values()) / len(checks) * 100
    )

    security = check_vulnerabilities(owner, repo)

    return {
        "repository": data["full_name"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "health_score": score,
        "checks": checks,
        "security": security,
    }


if __name__ == "__main__":
    owner = input("GitHub username: ")
    repo = input("Repository name: ")

    try:
        result = analyze_repository(owner, repo)

        if "error" in result:
            print(result["error"])
        else:
            print("\n===== OPEN SOURCE GUARDIAN =====")
            print(f"Repository: {result['repository']}")
            print(f"Health score: {result['health_score']}/100")
            print(f"Stars: {result['stars']}")
            print(f"Forks: {result['forks']}")

            print("\n===== HEALTH CHECKS =====")
            for name, passed in result["checks"].items():
                status = "PASS" if passed else "NEEDS REVIEW"
                print(f"{name}: {status}")

            print("\n===== SECURITY =====")
            security = result["security"]

            if security["available"]:
                print(f"Alerts found: {security['total_alerts']}")
                for alert in security["alerts"]:
                    print(alert)
            else:
                print(security["message"])

    except requests.RequestException as error:
        print(f"GitHub API error: {error}")

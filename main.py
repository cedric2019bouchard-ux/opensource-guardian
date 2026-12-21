
import requests


def analyze_repository(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}"

    response = requests.get(url, timeout=15)

    if response.status_code == 404:
        return {"error": "Repository not found"}

    response.raise_for_status()
    data = response.json()

    checks = {
        "Description": bool(data.get("description")),
        "License": data.get("license") is not None,
        "README": False,
        "Open issues enabled": data.get("has_issues", False),
        "Has stars": data.get("stargazers_count", 0) > 0,
    }

    readme_url = (
        f"https://api.github.com/repos/{owner}/{repo}/readme"
    )
    readme_response = requests.get(readme_url, timeout=15)
    checks["README"] = readme_response.status_code == 200

    return {
        "repository": data["full_name"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "checks": checks,
    }


if __name__ == "__main__":
    owner = input("GitHub username: ")
    repo = input("Repository name: ")

    try:
        result = analyze_repository(owner, repo)

        print("\n===== OPEN SOURCE GUARDIAN =====")
        print(f"Repository: {result.get('repository', 'Unknown')}")

        if "error" in result:
            print(result["error"])
        else:
            for name, passed in result["checks"].items():
                status = "PASS" if passed else "NEEDS REVIEW"
                print(f"{name}: {status}")

    except requests.RequestException as error:
        print(f"Error: {error}")

# github_fetcher.py
import os, requests
from urllib.parse import urlparse
from dotenv import load_dotenv
load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")  # optional but recommended

HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}

def fetch_repo_files(owner: str, repo: str, max_files: int = 30, extensions=None):
    if extensions is None:
        extensions = [".py", ".js", ".ts", ".java", ".cpp", ".c", ".go"]
    # Get default branch
    repo_api = f"https://api.github.com/repos/{owner}/{repo}"
    r = requests.get(repo_api, headers=HEADERS)
    r.raise_for_status()
    default_branch = r.json().get("default_branch", "main")
    # Get tree recursively
    tree_api = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1"
    r = requests.get(tree_api, headers=HEADERS)
    r.raise_for_status()
    tree = r.json().get("tree", [])
    files = []
    for item in tree:
        if item["type"] == "blob":
            path = item["path"]
            if any(path.endswith(ext) for ext in extensions):
                raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{default_branch}/{path}"
                rr = requests.get(raw_url, headers=HEADERS)
                if rr.status_code == 200:
                    files.append((path, rr.text))
                if len(files) >= max_files:
                    break
    return files

def parse_github_url(url):
    # expects https://github.com/owner/repo or deeper
    parts = urlparse(url).path.strip("/").split("/")
    if len(parts) >= 2:
        owner, repo = parts[0], parts[1]
        return owner, repo
    raise ValueError("Invalid GitHub URL")

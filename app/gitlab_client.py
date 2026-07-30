import os
import urllib.parse
import requests
from fastapi import HTTPException, status

class GitLabClient:
    def __init__(self):
        self.gitlab_url = os.getenv("GITLAB_URL")
        self.gitlab_token = os.getenv("GITLAB_TOKEN")

        if not self.gitlab_url or not self.gitlab_token:
            raise RuntimeError("Missing GITLAB_URL or GITLAB_TOKEN environment variables")

        self.gitlab_url = self.gitlab_url.rstrip("/")
        self.headers = {"PRIVATE-TOKEN": self.gitlab_token}

    def _fetch_all_pages(self, endpoint: str, params: dict) -> list:
        """משוך את כל העמודים ב-GitLab API בעזרת Pagination"""
        url = f"{self.gitlab_url}/api/v4/{endpoint}"
        params["per_page"] = 100
        params["page"] = 1
        results = []

        while True:
            try:
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
            except requests.RequestException as e:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to connect to GitLab: {str(e)}"
                )

            if response.status_code == 401:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="GitLab authentication failed")
            elif response.status_code == 403:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="GitLab permission denied")
            elif response.status_code == 404:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="GitLab resource or project not found")
            elif response.status_code >= 400:
                raise HTTPException(status_code=response.status_code, detail=response.text)

            data = response.json()
            if isinstance(data, list):
                results.extend(data)
            else:
                break

            next_page = response.headers.get("X-Next-Page")
            if not next_page:
                break
            params["page"] = int(next_page)

        return results

    def get_issues_by_year(self, year: int, project_id_or_path: str = None) -> list:
        created_after = f"{year}-01-01T00:00:00Z"
        created_before = f"{year}-12-31T23:59:59Z"

        params = {
            "created_after": created_after,
            "created_before": created_before
        }

        if project_id_or_path:
            encoded_project = urllib.parse.quote(project_id_or_path, safe="")
            endpoint = f"projects/{encoded_project}/issues"
        else:
            endpoint = "issues"

        return self._fetch_all_pages(endpoint, params)

    def get_merge_requests_by_year(self, year: int, project_id_or_path: str = None) -> list:
        created_after = f"{year}-01-01T00:00:00Z"
        created_before = f"{year}-12-31T23:59:59Z"

        params = {
            "created_after": created_after,
            "created_before": created_before
        }

        if project_id_or_path:
            encoded_project = urllib.parse.quote(project_id_or_path, safe="")
            endpoint = f"projects/{encoded_project}/merge_requests"
        else:
            endpoint = "merge_requests"

        return self._fetch_all_pages(endpoint, params)
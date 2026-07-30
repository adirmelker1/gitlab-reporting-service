from fastapi import FastAPI, Query, HTTPException, status
from app.gitlab_client import GitLabClient

app = FastAPI(title="GitLab Yearly Reporting Service")

try:
    gitlab_client = GitLabClient()
except Exception as e:
    gitlab_client = None

@app.get("/health")
def health_check():
    if gitlab_client is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GitLab credentials/token missing from environment"
        )
    return {"status": "ok"}

def validate_year(year: str) -> int:
    if not year:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required query parameter: year"
        )
    if not year.isdigit() or len(year) != 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid year format. Year must be a 4-digit integer (e.g. 2025)"
        )
    return int(year)

@app.get("/issues")
def get_issues(
    year: str = Query(None, description="4-digit year, e.g. 2025"),
    project: str = Query(None, description="Project ID or URL-encoded path")
):
    if gitlab_client is None:
        raise HTTPException(status_code=500, detail="GitLab token or URL missing in environment")

    valid_year = validate_year(year)
    return gitlab_client.get_issues_by_year(year=valid_year, project_id_or_path=project)

@app.get("/merge-requests")
def get_merge_requests(
    year: str = Query(None, description="4-digit year, e.g. 2025"),
    project: str = Query(None, description="Project ID or URL-encoded path")
):
    if gitlab_client is None:
        raise HTTPException(status_code=500, detail="GitLab token or URL missing in environment")

    valid_year = validate_year(year)
    return gitlab_client.get_merge_requests_by_year(year=valid_year, project_id_or_path=project)
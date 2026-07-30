docker build -t gitlab-yearly-report-service .

docker run -d -p 8080:8080 -e GITLAB_URL="https://gitlab.com" -e GITLAB_TOKEN="YOUR_NEW_TOKEN" --name test-gitlab-app gitlab-reporting-service

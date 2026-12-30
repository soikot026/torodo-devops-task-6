# Task 6: Zero-Downtime Container Release

## Problem first

I ran app v1 and listeners.py together. Then I stopped app and started again.
Result: writes 99, reads 97, failed 44, wrong 0.
So restart time listeners got error. This is downtime problem.

## Four bad things in old Dockerfile

1. python:latest - version not fixed. Tomorrow image can change.
2. COPY . /app - copy everything, also extra files.
3. apt install vim curl git build-essential - image becomes big, slow.
4. ADMIN_TOKEN password inside file. Anybody with image can read secret. Also no USER, so runs as root.

## My Dockerfile

I used python:3.12-slim fixed version. Copy only app.py. No password inside. Created appuser and USER appuser, so not root. Added HEALTHCHECK on /health. Slim image is small, under 150 MB.

## Two copies behind nginx

nginx.conf has upstream app1 and app2. Listeners talk only to nginx. If one copy stops, other copy still answers.

## Release steps

1. Build new image with commit number tag.
2. Start new copy as app1, wait health check ok.
3. Remove old app1 only after new is ready.
4. Same for app2.
5. Watch listeners output. Failed should be 0, wrong should be 0.

After rolling change, listeners should see no error because one copy always running.

## Way back

If new version problem, start old image tag again one by one same way. Old tag is previous commit. Database volume same, so no data loss. Way back takes less than two minutes.

## GitHub Actions

.github/workflows/build.yml runs on every push. It checks app.py compile, then builds docker image with commit sha tag. Same image tested and released.

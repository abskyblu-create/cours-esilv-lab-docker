# Docker Guide

This file is a full walkthrough from the project description to the final Docker Compose scaling step.

The goal is not only to remember the commands, but also to understand:

- what each file does
- why each command is used
- what each Docker concept means
- how the frontend and backend communicate
- how the same setup evolves from plain Docker commands to Docker Compose

---

## 0. Project Overview

This project contains a very small web application split into two parts:

- a backend API written in Python with Flask
- a frontend web page served by Nginx

The backend returns:

- current time
- deployment environment
- called URL/result
- backend hostname

The backend also supports a write endpoint:

- `/write/<something>`

This endpoint stores text in a log file inside the container.

The frontend calls the backend and displays returned data in a table.

Learning - how to:

1. build Docker images
2. run containers
3. expose ports
4. pass environment variables
5. push images to Docker Hub
6. run multiple containers together
7. automate the setup with Docker Compose
8. inspect logs and scale services

---

## 1. Important Docker Concepts

### Image

A Docker image is a packaged blueprint of an application.

It contains:

- operating system base layer
- dependencies
- application code
- startup command

You build an image once, then start many containers from it.

### Container

A container is a running instance of an image.

You can think of it as:

- image = blueprint
- container = live running object created from that blueprint

### Dockerfile

A Dockerfile is the recipe used to build an image.

Common instructions:

- `FROM` chooses the base image
- `WORKDIR` sets the working directory
- `COPY` copies files into the image
- `RUN` executes commands during image build
- `CMD` sets the default start command
- `ENTRYPOINT` defines the executable that always runs

### Port Mapping

Applications run inside the container on internal ports.

To access them from your computer, you expose them with:

```bash
docker run -p HOST_PORT:CONTAINER_PORT ...
```

Example:

```bash
docker run -p 8080:5000 my-backend
```

This means:

- host port `8080`
- container port `5000`

### Environment Variable

An environment variable is a named value passed into a container or process.

Example:

```bash
-e CURRENT_ENVIRONMENT=dev
```

This lab uses environment variables to:

- tell the backend which environment it is running in
- tell Flask which app file to load
- tell the frontend where the backend API is located

### Detached Mode

Detached mode means the container runs in the background.

Example:

```bash
docker run -d ...
```

Without `-d`, the container occupies the terminal session.

### Volume

A volume or bind mount keeps data outside the container, so it survives restarts.

In this lab, logs can be persisted with:

```yaml
volumes:
  - ./logs:/app/logs
```

That maps:

- local folder `./logs`
- container folder `/app/logs`

### Docker Network

Containers on the same Docker network can communicate using container names.

This is why the frontend can talk to the backend using:

```txt
http://my-backend-container:5000
```

or with Docker Compose:

```txt
http://backend:5000
```

---

## 2. Project File Structure

```txt
app/
  back/
    app.py
    requirements.txt
    Dockerfile
  front/
    index.html
    style.css
    entrypoint.sh
    Dockerfile
  logs/
  docker-compose.yml
answers/
  1.3
  1.4
  ...
  2.8
```

### `app/back/app.py`

This is the backend Flask API.

It:

- checks for `CURRENT_ENVIRONMENT`
- serves `/`
- serves `/get/<name>`
- serves `/write/<something>`
- writes log messages to `/app/logs/my-messages.log`

### `app/back/requirements.txt`

This file lists Python libraries:

- `flask`
- `flask-cors`

These are installed inside the backend image.

### `app/back/Dockerfile`

This file defines how the backend image is built.

Typical flow:

1. start from a Python image
2. set a working directory
3. copy backend files
4. install dependencies
5. start the Flask app

### `app/front/index.html`

This is the frontend page.

It fetches backend data using:

```js
fetch('TR_WS_BACK_URL/get/example_of_path')
```

The `TR_WS_BACK_URL` placeholder gets replaced at container startup.

### `app/front/style.css`

This file contains basic styling for the page.

### `app/front/entrypoint.sh`

This script:

- reads `WS_BACK_URL`
- replaces `TR_WS_BACK_URL` in `index.html`
- starts Nginx

This is what makes the frontend configurable without editing HTML manually each time.

### `app/front/Dockerfile`

This file defines the frontend image.

It:

- starts from `nginx:alpine`
- copies HTML and CSS
- copies the entrypoint script
- runs the script as the container entrypoint

### `app/docker-compose.yml`

This file automates multi-container startup.

Instead of launching backend and frontend manually with many `docker run` commands, Docker Compose defines both in a single file.

---

## 3. Part 1: Docker Step-by-Step

### 1.1 Understanding the App

Before building anything, the project should be inspected.

The key idea is:

- backend provides data
- frontend displays data
- both need to work together

### 1.2 Build the Backend Image

The backend image is built from `app/back/Dockerfile`.

Core logic:

```dockerfile
FROM python:3.10
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python3", "-m", "flask", "run", "--host=0.0.0.0"]
```

Line by line:

- `FROM python:3.10`
  - use a Python image as the base
- `WORKDIR /app`
  - place the app inside `/app`
- `COPY . .`
  - copy all backend files
- `RUN pip install -r requirements.txt`
  - install backend dependencies
- `CMD [...]`
  - start the Flask server

### 1.3 First Run

Commands:

```bash
docker build -t my-backend .
docker run my-backend
```

What happens:

- image is built successfully
- container starts
- but the app is not reachable from the browser

Why:

- no port mapping was defined

### 1.4 Open the Port

Command:

```bash
docker run -p 8080:5000 my-backend
```

Why it matters:

- container listens on `5000`
- host listens on `8080`

But one more issue appears:

- the app expects an environment variable

### 1.5 Add Required Environment Variables

Command:

```bash
docker run -p 8080:5000 -e CURRENT_ENVIRONMENT=dev -e FLASK_APP=app.py my-backend
```

Why:

- `CURRENT_ENVIRONMENT` is mandatory in `app.py`
- `FLASK_APP=app.py` helps Flask load the app correctly

Now the backend becomes usable.

### 1.6 Push to Docker Hub

Commands:

```bash
docker login
docker tag my-backend ankitdevinci/my-backend
docker push ankitdevinci/my-backend
```

Logic:

- `docker login` authenticates with Docker Hub
- `docker tag` gives the image a registry-compatible name
- `docker push` uploads it to your repository

Why rename first:

Docker Hub expects image names in this format:

```txt
username/image-name
```

### 1.7 Remove Local Images

Commands:

```bash
docker rmi -f my-backend
docker rmi -f ankitdevinci/my-backend
```

Purpose:

- verify that the image can later be pulled from Docker Hub again
- clean the local environment

### 1.8 Run the Pushed Image Again

Command:

```bash
docker run -d -p 8080:5000 -e CURRENT_ENVIRONMENT=dev -e FLASK_APP=app.py ankitdevinci/my-backend
```

Important behavior:

- if the image is not local, Docker automatically pulls it
- `-d` runs it in the background

### 1.9 Name the Container

To inspect running containers:

```bash
docker ps
```

To restart with a meaningful name:

```bash
docker run -d -p 8080:5000 -e CURRENT_ENVIRONMENT=dev -e FLASK_APP=app.py --name my-backend-container ankitdevinci/my-backend
```

Why naming matters:

- easier to stop
- easier to inspect
- easier to reference later

### 1.10 Open an Interactive Shell

Command:

```bash
docker exec -it my-backend-container /bin/sh
```

This allows inspection from inside the container.

Then you can check the OS with:

```bash
cat /etc/*release
```

### 1.11 Build the Frontend Image

The frontend repeats the same containerization logic with a different base image.

Why different:

- frontend is not a Python app
- it is a static website served by Nginx

Frontend Dockerfile:

```dockerfile
FROM nginx:alpine
COPY index.html /usr/share/nginx/html/index.html
COPY style.css /usr/share/nginx/html/style.css
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
```

Entrypoint logic:

- read `WS_BACK_URL`
- inject it into HTML
- launch Nginx

### 1.12 Run Frontend and Backend Together

Commands:

```bash
docker network create my-network

docker run -d --name my-backend-container --network my-network -p 8080:5000 -e CURRENT_ENVIRONMENT=dev -e FLASK_APP=app.py ankitdevinci/my-backend

docker build -t my-frontend .
docker run -d --name my-frontend-container --network my-network -p 3000:80 -e WS_BACK_URL=http://my-backend-container:5000 my-frontend
```

Key idea:

- both containers join the same network
- frontend uses backend container name as hostname

Why not `localhost`:

- inside the frontend container, `localhost` means the frontend container itself

### 1.13 Test the Write Endpoint

Example URL:

```txt
http://localhost:8080/write/hello
```

Then inspect logs:

```bash
docker exec -it my-backend-container /bin/sh
cd /app/logs
cat my-messages.log
```

This proves:

- API wrote to the file
- file exists in the container

### 1.14 Cleanup

Commands:

```bash
docker stop my-backend-container
docker stop my-frontend-container
docker rm my-backend-container
docker rm my-frontend-container
docker rmi -f my-backend
docker rmi -f ankitdevinci/my-backend
docker rmi -f my-frontend
```

Purpose:

- stop all running containers
- remove containers
- remove images

---

## 4. Part 2: Docker Compose

Docker Compose is used when multiple containers need to be started together with a shared configuration.

Instead of writing many long commands, we describe services in a YAML file.

### 2.1 Create the Compose File

Initial idea:

```yaml
version: '3'
services:
  my-service:
    image: my-image
```

Then adapt it to the actual project.

### 2.2 Add Backend Port

Backend needs host access:

```yaml
ports:
  - "5000:5000"
```

### 2.3 Add Backend Environment Variables

Backend requires:

```yaml
environment:
  - CURRENT_ENVIRONMENT=dev
  - FLASK_APP=app.py
```

### 2.4 Add the Frontend Service

Frontend service:

```yaml
frontend:
  build: ./front
  ports:
    - "8080:80"
  environment:
    - WS_BACK_URL=http://backend:5000
```

This works because Docker Compose gives each service a hostname equal to its service name.

So:

- backend hostname = `backend`

### 2.5 Detached Mode

Command:

```bash
docker-compose up -d
```

This launches all services in the background.

### 2.6 Persistence

To persist logs:

```yaml
volumes:
  - ./logs:/app/logs
```

Meaning:

- local logs folder is mounted into container logs folder
- data survives restarts

In the final file, this can remain commented if the README requests it.

### 2.6.1 Start All Services in Detached Mode

Command:

```bash
docker-compose up -d
```

### 2.6.2 View Logs

Command:

```bash
docker-compose logs -f
```

This shows logs from all services together in real time.

### 2.8 Scale the Backend

Command:

```bash
docker-compose up -d --scale backend=3
```

Purpose:

- start three backend instances
- demonstrate service scaling
- observe different backend hostnames in responses

---

## 5. Final Compose File Explanation

Example final file:

```yaml
version: '3.8'

services:
  backend:
    build: ./back
    ports:
      - "5000:5000"
    environment:
      - CURRENT_ENVIRONMENT=dev
      - FLASK_APP=app.py
    # volumes:
    #   - ./logs:/app/logs

  frontend:
    build: ./front
    ports:
      - "8080:80"
    environment:
      - WS_BACK_URL=http://backend:5000
```

Line by line:

- `version: '3.8'`
  - Compose file format version
- `services:`
  - root section containing all containers to run
- `backend:`
  - backend service definition
- `build: ./back`
  - build backend image from the `back` folder
- `ports:`
  - expose backend to the host
- `environment:`
  - pass required variables
- `frontend:`
  - frontend service definition
- `build: ./front`
  - build frontend image from the `front` folder
- `WS_BACK_URL=http://backend:5000`
  - make frontend call backend by service name

---

## 6. Glossary of Hard Words

### Registry

A remote place where images are stored.

Examples:

- Docker Hub
- GitHub Container Registry

### Namespace

The account prefix used before an image name.

Example:

```txt
ankitdevinci/my-backend
```

Here:

- `ankitdevinci` = namespace
- `my-backend` = image name

### Host

The machine running Docker.

In this lab, the host is:

- your computer
- or Gitpod machine if used

### Bind Mount

A direct mapping from a local host folder into a container folder.

### Service

In Docker Compose, a service is one application component definition.

Examples:

- backend service
- frontend service

### Scale

Scaling means starting multiple instances of the same service.
 Example:

- 3 backend containers instead of 1

---

## 7. End-to-End Execution Order

1. build backend image
2. run backend without port mapping
3. rerun with port mapping
4. rerun with env vars
5. tag and push backend to Docker Hub
6. remove local images
7. rerun backend from pushed image
8. name the backend container
9. inspect backend container
10. build frontend image
11. create Docker network
12. run backend and frontend together
13. test `/write/...`
14. inspect log file
15. clean containers and images
16. create `docker-compose.yml`
17. run backend via Compose
18. add ports and env vars
19. add frontend service
20. run all services in detached mode
21. inspect logs
22. test persistence logic
23. scale backend service

---

## 8. Key Takeaways

- how to package an app with Docker
- how to expose ports
- how to pass environment variables
- how to push and pull images from Docker Hub
- how containers communicate over networks
- how to persist data with volume mounts
- how Docker Compose simplifies multi-container applications
- how to scale a service

This is the complete logic of the lab from point 0 to finish.

--------------------------------------------------------------------------------------------

### 9. Below are 'code block language labels' in Markdown.

Example:

```bash
docker build -t my-backend .
```

### What they do
- tell Markdown what kind of code is inside
- enable **syntax highlighting**
- make the code easier to read

### Common ones
- `txt` = plain text
- `bash` = shell commands
- `js` = JavaScript
- `python` = Python
- `yaml` = YAML
- `dockerfile` = Dockerfile syntax
- `html` = HTML
- `css` = CSS

# DevOps Capstone Project – Python Hello App

**Name:** Tharun V  
**Roll No:** 231001231  
**GitHub:** https://github.com/tharunvoffi/DevOps-Capstone

## Project Overview
Implemented a Python Flask Hello application using Jira, Docker, Docker Compose, Kubernetes, Minikube, Ansible and Jenkins.

---

## Q1 – Jira Project Management

- Created Scrum project: **Hello DevOps**
- Created six work items for Docker, Docker Compose, Kubernetes, Ansible and Jenkins.
- Added descriptions, acceptance criteria and priorities.
- Created and started **HD Sprint 1**.
- Tracked work using the Jira Scrum board.

## Q2 – Docker Basics

### Commands

```bash
docker --version
docker info
docker run -d --name web-test -p 8081:80 nginx
docker ps
docker logs web-test
docker exec -it web-test sh
docker inspect web-test
docker stop web-test
docker start web-test
docker stop web-test
docker rm web-test
```

**Verification:** Opened `http://localhost:8081` and verified the Nginx welcome page.

## Q3 – Docker Pull

### Commands

```bash
docker pull python:3.12-slim
docker pull nginx:alpine
docker pull python:3.12
docker images
docker image inspect python:3.12-slim
```

Downloaded and compared Python slim, Python standard and Nginx Alpine images, including image sizes and digest information.

## Q4 – Docker Image

Created a custom Docker image using Python 3.12 slim.

### Dockerfile – Main Configuration

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -m appuser

RUN mkdir -p /data && chown -R appuser:appgroup /data

COPY --chown=appuser:appgroup app.py .

ENV DATA_DIR=/data

USER appuser

EXPOSE 5000

CMD ["python", "app.py"]
```

### Commands

```bash
docker build -t hello-app:v1 .
docker run -d --name hello-v1 -p 5000:5000 hello-app:v1
curl http://localhost:5000

docker build -t hello-app:v2 .
docker history hello-app:v2
```

**Result:** Built custom images and verified the updated application response.

## Q5 – Docker Volume

Created a named volume to preserve application data.

### Commands

```bash
docker volume create hello-data
docker volume inspect hello-data

docker run -d --name volume-app1 -p 5000:5000 \
  -v hello-data:/data hello-app:v2

docker stop volume-app1
docker rm volume-app1

docker run -d --name volume-app2 -p 5000:5000 \
  -v hello-data:/data hello-app:v2

curl http://localhost:5000
```

### Bind Mount Test

```bash
echo "This is a host file" > host-test.txt

docker run --rm -v "$PWD":/project -w /project \
  python:3.12-slim python -c \
  "print(open('host-test.txt').read())"
```

**Result:** Verified that the visit count continued after replacing the container with another container using the same named volume.

## Q6 – Docker Network

### Commands

```bash
docker network create hello-net
docker network inspect hello-net

docker run -d --name web1 --network hello-net hello-app:v2
docker run -d --name web2 --network hello-net hello-app:v2
```

### Container Communication Test

```bash
docker exec web2 python -c \
"import urllib.request; print(urllib.request.urlopen('http://web1:5000').read().decode())"
```

Also tested the default bridge network and connected the containers to the custom network:

```bash
docker network connect hello-net web1
docker network connect hello-net web2
docker network inspect hello-net
```

**Result:** Verified communication between containers using container names on the custom bridge network.

## Q7 – Docker Compose

Created `docker-compose.yml` with two services, a shared volume, custom network, health check and service dependency.

### Compose Configuration – Main Structure

```yaml
name: devops-capstone

services:
  web1:
    build: .
    container_name: web1
    ports:
      - "5000:5000"
    environment:
      GREETING: ${GREETING}
      DATA_DIR: /data
    volumes:
      - hello-data:/data
    networks:
      - hello-network
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/')"
      interval: 10s
      timeout: 5s
      retries: 3

  web2:
    build: .
    container_name: web2
    ports:
      - "5003:5000"
    environment:
      GREETING: ${GREETING}
      DATA_DIR: /data
    volumes:
      - hello-data:/data
    networks:
      - hello-network
    depends_on:
      web1:
        condition: service_healthy

volumes:
  hello-data:

networks:
  hello-network:
    driver: bridge
```

### Environment File

```env
GREETING=Hello from Docker Compose
```

### Commands

```bash
docker compose config
docker compose up -d --build
docker compose ps
docker compose logs
curl http://localhost:5000
curl http://localhost:5003
docker compose down
```

**Result:** Both services ran successfully on ports 5000 and 5003.

## Q8 – Kubernetes with Minikube

### Commands

```bash
minikube start --driver=docker
kubectl cluster-info
kubectl get nodes
kubectl get pods -A

kubectl create namespace capstone
kubectl config set-context --current --namespace=capstone

minikube image load hello-app:v2
minikube image ls
```

**Result:** Started Minikube, checked cluster components, created the `capstone` namespace and loaded the application image.

## Q9 – Kubernetes Deployment

Created `deployment.yaml` and `service.yaml`.

### Deployment Configuration – Main Structure

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello-deployment
  namespace: capstone
spec:
  replicas: 2
  selector:
    matchLabels:
      app: hello-app
  template:
    metadata:
      labels:
        app: hello-app
    spec:
      containers:
        - name: hello-container
          image: hello-app:v2
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 5000
          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              cpu: "500m"
              memory: "256Mi"
          readinessProbe:
            httpGet:
              path: /
              port: 5000
          livenessProbe:
            httpGet:
              path: /
              port: 5000
```

### Service Configuration – Main Structure

```yaml
apiVersion: v1
kind: Service
metadata:
  name: hello-service
  namespace: capstone
spec:
  type: NodePort
  selector:
    app: hello-app
  ports:
    - port: 5000
      targetPort: 5000
      nodePort: 30080
```

### Commands

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl get deployments,pods,services -n capstone

kubectl scale deployment hello-deployment --replicas=4 -n capstone
kubectl get pods -n capstone

kubectl delete pod <pod-name> -n capstone

docker build -t hello-app:v3 .
minikube image load hello-app:v3

kubectl set image deployment/hello-deployment \
  hello-container=hello-app:v3 -n capstone

kubectl rollout status deployment/hello-deployment -n capstone
kubectl rollout history deployment/hello-deployment -n capstone
kubectl rollout undo deployment/hello-deployment -n capstone
```

**Result:** Verified scaling, automatic pod replacement, rolling update and rollback.

## Q10 – Kubernetes Volume

Created `pvc.yaml` and updated the Deployment to mount persistent storage and ConfigMap data.

### PersistentVolumeClaim Configuration

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: hello-pvc
  namespace: capstone
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
```

### Deployment Volume Configuration

The Deployment used `fsGroup: 10001`, mounted `hello-pvc` at `/data` and mounted the ConfigMap at `/config` as read-only.

### Commands

```bash
kubectl apply -f pvc.yaml
kubectl get pv,pvc -n capstone

kubectl scale deployment hello-deployment --replicas=1 -n capstone
kubectl apply -f deployment.yaml

kubectl get pods -n capstone
minikube service hello-service -n capstone --url

kubectl delete pod <pod-name> -n capstone
kubectl get pods -n capstone

kubectl create configmap hello-config \
  --from-file=config.txt -n capstone

kubectl get configmap hello-config -n capstone

kubectl exec <pod-name> -n capstone -- cat /config/config.txt
```

**Result:** Created a 1Gi PersistentVolumeClaim and ConfigMap, and configured their mounts in the application pod.

## Q11 – Ansible Automation

Created `inventory` and `deploy.yml`.

### Inventory

```ini
[local]
localhost ansible_connection=local
```

### Playbook – Main Configuration

The playbook automated:

1. Creation of `/opt/hello-app`.
2. Copying application and dependency files.
3. Copying the Dockerfile.
4. Building the Docker image using `community.docker.docker_image`.
5. Running the container using `community.docker.docker_container`.
6. Checking the application with `ansible.builtin.uri`.

The application was configured to run on port `5002`.

### Commands

```bash
ansible --version
ansible-playbook -i inventory deploy.yml
ansible-playbook -i inventory deploy.yml
curl http://localhost:5002
docker ps
```

**Result:** Successfully automated application deployment and HTTP health checking using Ansible.

## Q12 – Jenkins CI/CD Pipeline

Created `Jenkinsfile` and `test_app.py`.

### Pipeline Stages

1. **Checkout** – Retrieves source code from GitHub.
2. **Setup** – Creates a Python virtual environment and installs dependencies.
3. **Test** – Runs the application test using pytest.
4. **Deploy** – Starts the Flask application on port `5001`.
5. **Verify** – Checks the application response and archives build artifacts.

### Test Configuration

Used pytest and Flask's test client to verify the home route, HTTP response and visit counter.

### Git Commands

```bash
git status
git log --oneline
git push origin main
```

**Result:** Jenkins pipeline completed successfully. One test passed, the updated greeting was verified, and build artifacts including `version.txt` were archived.

---

## Conclusion

Completed the DevOps Capstone using Jira, Docker, Docker Compose, Kubernetes, Minikube, Ansible and Jenkins.

Practised containerization, persistent storage, networking, orchestration, deployment automation, testing and CI/CD.

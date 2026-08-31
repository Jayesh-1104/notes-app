# Notes App — Docker + Kubernetes Project

A simple Notes application (Flask + MongoDB) containerized with Docker and deployed on Kubernetes, demonstrating self-healing deployments and horizontal autoscaling.

## Architecture

```
Browser
  │  HTTP request
  ▼
Kubernetes Service (flask-service, NodePort)
  │
  ▼
Kubernetes Deployment (flask-deployment, 2 replicas)
  │  Flask Pods read MONGO_URI from a ConfigMap
  ▼
Kubernetes Service (mongo-service)
  │
  ▼
Kubernetes Deployment (mongo-deployment, 1 replica)
  │
  ▼
MongoDB Pod (stores notes)
```

**Flow:**
1. User sends a request to the Flask Service (exposed via NodePort).
2. The Service routes traffic to one of two Flask Pods (managed by a Deployment).
3. Flask reads the MongoDB connection string from a ConfigMap (`MONGO_URI`).
4. Flask talks to MongoDB through the internal `mongo-service` DNS name — Kubernetes resolves this to whichever Pod is currently running MongoDB.
5. MongoDB stores/returns notes; Flask returns JSON to the user.

## Tech Stack

- **Flask** (Python) — REST API backend
- **MongoDB** — NoSQL database
- **Docker** — containerizes the Flask app
- **Kubernetes (Minikube)** — orchestrates and runs the containers
- **HPA (Horizontal Pod Autoscaler)** — auto-scales Flask Pods based on CPU usage

## Project Structure

```
notes-app/
├── app.py                  # Flask application (routes: /, /notes GET & POST)
├── requirements.txt        # Python dependencies (flask, pymongo)
├── Dockerfile              # Container build instructions
└── k8s/
    ├── mongo-deployment.yaml   # MongoDB Deployment + Service
    ├── configmap.yaml          # MONGO_URI configuration
    └── flask-deployment.yaml   # Flask Deployment (+ resources) + Service
```

## Kubernetes Concepts Used

| Concept | Purpose in this project |
|---|---|
| **Deployment** | Ensures a desired number of Pod replicas are always running; auto-restarts failed Pods |
| **Service** | Stable network endpoint so Pods can find each other (and so users can reach the app) even as Pod IPs change |
| **ConfigMap** | Injects non-secret configuration (DB connection string) into Pods as environment variables |
| **NodePort** | Exposes the Flask Service on a fixed port accessible from outside the cluster |
| **HPA** | Automatically scales Flask Pods (2–5 replicas) based on CPU usage (target: 50%) |
| **Resource Requests/Limits** | Defines minimum CPU a container needs and a maximum cap, used by HPA to calculate usage % |

## How to Run Locally

```bash
# 1. Start a local Kubernetes cluster
minikube start --driver=docker

# 2. Build the Docker image
docker build -t notes-app:v1 .

# 3. Load the image into Minikube's internal registry
minikube image load notes-app:v1

# 4. Deploy MongoDB
kubectl apply -f k8s/mongo-deployment.yaml

# 5. Apply configuration
kubectl apply -f k8s/configmap.yaml

# 6. Deploy Flask app
kubectl apply -f k8s/flask-deployment.yaml

# 7. Enable autoscaling
minikube addons enable metrics-server
kubectl autoscale deployment flask-deployment --cpu-percent=50 --min=2 --max=5

# 8. Get the app URL
minikube service flask-service --url
```

## Testing the API

```bash
# Add a note
Invoke-RestMethod -Uri "http://127.0.0.1:<port>/notes" -Method POST -ContentType "application/json" -Body '{"text":"My first note"}'

# Get all notes
Invoke-RestMethod -Uri "http://127.0.0.1:<port>/notes" -Method GET
```

## Verifying Self-Healing

```bash
kubectl get pods
kubectl delete pod <any-flask-pod-name>
kubectl get pods   # a new Pod is automatically created to maintain 2 replicas
```

## Verifying Autoscaling

```bash
kubectl get hpa
# Shows current CPU % vs target (50%), current replica count, min/max bounds
```

## Key Learnings

- Separating application config (ConfigMap) from application code makes the same image portable across environments.
- Kubernetes Services provide stable DNS names for Pods, decoupling components even as individual Pod IPs change on restart.
- A Deployment continuously reconciles actual state vs desired state — this is what powers both self-healing (replacing crashed Pods) and rolling updates.
- HPA requires resource requests to be set on containers; without them, Kubernetes has no baseline to calculate usage percentage against.

# 📝 CloudNotes — Cloud-Native Notes Application

![CI/CD Pipeline](https://github.com/garimashah-ai/Notes-devOps/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.0-000000?logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Blue--Green%20%7C%20HPA-326CE5?logo=kubernetes&logoColor=white)
![Terraform](https://img.shields.io/badge/Terraform-Modular%20IaC-7B42BC?logo=terraform&logoColor=white)
![License](https://img.shields.io/badge/Course-ENSP461%20Capstone-10B981)

> **University Capstone Project** — *ENSP461: DevOps & Automation Lab (B.Tech CSE, Semester VII)*  
> **Project Title:** Design and Implementation of an End-to-End DevOps Pipeline for Cloud-Native Application Deployment

---

## 🌟 Overview

**CloudNotes** is a full-stack, cloud-native notes management platform engineered to integrate modern web application architecture with a complete, automated DevSecOps delivery pipeline.

### Key Application Highlights
- **Authentication & Security:** Stateless JWT (`PyJWT`) authentication with salted `scrypt` password hashing (`werkzeug.security`) and strict multi-tenant note ownership isolation.
- **Admin User Governance:** Built-in **Admin Users Directory** (`admin` / `Admin123!`) to inspect registered accounts, view credential protection status, and **Reject / Reinstate / Delete** user IDs.
- **Full Notes CRUD:** Create, read, update, delete, pin to top, archive/restore, color-code, tag by category, and real-time search.
- **Modern Responsive UI:** Glassmorphism Single-Page Application (SPA) with Dark/Light themes, skeleton loaders, inline form validation, toast notifications, and a live `/health` cluster status pill.
- **Observability Ready:** Built-in `/health` readiness/liveness probe, structured JSON logging for ELK/Fluentd, and a `/metrics` endpoint exporting Prometheus telemetry.

---

## 🚀 One-Click Cloud Deployment

Deploy directly with persistent PostgreSQL storage using the included Render Blueprint:

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/garimashah-ai/Notes-devOps)

* **Render (`render.yaml`):** Automatically provisions both the `cloudnotes-app` Gunicorn web service and a persistent `cloudnotes-db` PostgreSQL database.
* **Vercel (`vercel.json` + `api/index.py`):** Configured for Python serverless deployment. Add a PostgreSQL `DATABASE_URL` (Neon / Supabase / Render) in Vercel Environment Variables for persistent storage.

---

## 🏗️ Technology Stack & Choices

| Layer | Technology | Rationale |
|---|---|---|
| **Backend API** | Python 3.11+ / Flask 3.1 + SQLAlchemy 2.0 | Lightweight REST API, fast container startup, clean ORM abstraction, native Prometheus metrics |
| **Database** | SQLite (Local/Test) & PostgreSQL 15 (Docker/K8s/Cloud) | Zero-config local testing; reliable persistent storage with `PersistentVolume` in production |
| **Frontend UI** | HTML5, CSS3 Design Tokens, Vanilla ES6+ | Zero `node_modules` bloat, responsive mobile-to-desktop grid, zero build failures during lab demo |
| **CI/CD** | Jenkins (`Jenkinsfile`) & GitHub Actions (`.github/workflows/ci.yml`) | Automated linting (`flake8`), `pytest` suite, SonarQube SAST, Trivy CVE scan, and Docker build |
| **Containers** | Multi-stage `Dockerfile` + `docker-compose.yml` | Runs as unprivileged user (`UID 10001`), minimal image footprint, built-in `HEALTHCHECK` |
| **Orchestration** | Kubernetes (`k8s/`) + Helm (`helm/notes-app/`) | 3-replica rolling updates, `ConfigMap`, `Secret`, `PV/PVC`, `RBAC`, `Ingress`, `HPA`, and DB backup `CronJob` |
| **Deployment Strategy** | Blue-Green (`deployment-strategy/`) | Atomic zero-downtime traffic cutover between `blue` (`v1.0.0`) and `green` (`v2.0.0`) |
| **GitOps** | ArgoCD (`argocd/`) | Declarative Git-driven cluster synchronization with automated pruning and self-healing |
| **IaC & Automation** | Terraform (`terraform/`) & Ansible (`ansible/`) | Modular AWS VPC/Compute provisioning + playbooks for Docker, K8s, deployment, and UFW hardening |
| **Monitoring & Logging** | Prometheus, Grafana, ELK Stack, Fluentd | Tracks HTTP throughput, p95/p99 latency, pod CPU/memory, and centralized JSON logs |

---

## 📁 Repository Structure

```text
.
├── .github/workflows/ci.yml       # GitHub Actions CI pipeline (Flake8, Pytest, Trivy, Docker)
├── api/index.py                   # Vercel serverless WSGI entrypoint
├── app/                           # Flask backend + Glassmorphism SPA frontend
│   ├── __init__.py                # App factory, metrics hooks, JSON error handlers
│   ├── auth.py                    # JWT token validation, @token_required, @admin_required
│   ├── config.py                  # Environment configuration & cloud DB fallback
│   ├── database.py                # SQLAlchemy engine, pooling, automatic schema migration
│   ├── logger.py                  # Structured JSON formatter for ELK / Fluentd
│   ├── metrics.py                 # Custom Prometheus counters, histograms, and gauges
│   ├── models.py                  # User (with is_admin & status) and Note ORM models
│   ├── routes.py                  # Auth, Notes CRUD, Admin User Governance, Health & Metrics APIs
│   ├── static/css/style.css       # Design system, dark/light theme, responsive layout
│   ├── static/js/app.js           # SPA state controller, search, modals, admin table
│   └── templates/index.html       # Semantic accessible HTML5 interface
├── tests/                         # Automated Pytest suite (20 tests, 100% pass)
├── k8s/                           # Kubernetes manifests (Deployment, Service, PV/PVC, RBAC, HPA, CronJob)
├── deployment-strategy/           # Blue-Green manifests & switch-traffic scripts (.sh & .ps1)
├── argocd/                        # ArgoCD Application, AppProject & Root App CRDs
├── helm/notes-app/                # Production Helm chart
├── terraform/                     # Modular IaC (modules/vpc, modules/compute)
├── ansible/                       # Playbooks (install-docker, install-k8s, deploy-app, config-management)
├── monitoring/                    # Prometheus scrape config, alert rules & Grafana dashboards
├── logging/                       # Logstash pipeline, Filebeat config & Fluentd DaemonSet
├── git-setup/                     # Git branching & merge-conflict resolution demo scripts
├── Dockerfile                     # Multi-stage non-root production Dockerfile
├── docker-compose.yml             # App + PostgreSQL local container stack
├── docker-compose.monitoring.yml  # Prometheus + Grafana stack
├── docker-compose.logging.yml     # Elasticsearch + Logstash + Kibana (ELK) stack
├── Jenkinsfile                    # 9-stage Declarative Jenkins CI/CD pipeline
├── render.yaml                    # Render Blueprint (Web Service + PostgreSQL)
├── vercel.json                    # Vercel routing configuration
├── ARCHITECTURE.md                # System design & Mermaid architecture diagrams
├── TECHNICAL_REPORT.md            # Capstone technical report outline (within 20 pages)
├── PRESENTATION_OUTLINE.md        # 10-minute presentation slide deck & speaker notes
├── DEMO_SCRIPT.md                 # 10–15 minute live evaluation demonstration script
└── BONUS_FEATURES.md              # Extra-credit implementations summary
```

---

## 💻 Quick Start

### 1. Run Locally (Python)

```bash
# Clone the repository
git clone https://github.com/garimashah-ai/Notes-devOps.git
cd Notes-devOps

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run automated tests (20 tests)
python -m pytest tests/ -v

# Start the application
python run.py
```

Open **[http://localhost:5000](http://localhost:5000)** in your browser.

#### Demo Credentials (Built-in Quick Fill Buttons)
| Role | Username | Password | Capabilities |
|---|---|---|---|
| **Student** | `devops_student` | `Capstone2026!` | Full Notes CRUD, Pin, Archive, Search, Category Filters |
| **Administrator** | `admin` | `Admin123!` | All Student features + **🛡️ Admin Users** directory (Reject / Reinstate / Delete user IDs) |

---

### 2. Run with Docker Compose

```bash
# Start Notes App + PostgreSQL 15
docker compose up -d --build

# Check container health
docker compose ps

# Optional: Start Prometheus (9090) & Grafana (3000)
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

- **App:** `http://localhost:5000`
- **Health Check:** `http://localhost:5000/health`
- **Prometheus:** `http://localhost:9090`
- **Grafana:** `http://localhost:3000` (`admin` / `admin_devops_password`)

---

### 3. Deploy to Kubernetes & Blue-Green Switch

```bash
# Apply core Kubernetes resources
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/rbac.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/pv-pvc.yaml
kubectl apply -f k8s/postgres-deployment.yaml
kubectl rollout status deployment/notes-postgres -n notes-prod

kubectl apply -f k8s/app-deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml

# Blue-Green Zero-Downtime Switch
kubectl apply -f deployment-strategy/app-blue-deployment.yaml
kubectl apply -f deployment-strategy/app-green-deployment.yaml
kubectl apply -f deployment-strategy/blue-green-service.yaml
./deployment-strategy/switch-traffic.sh green
```

---

## 🔌 REST API Endpoints

| Method | Endpoint | Auth Required | Description |
|---|---|---|---|
| `GET` | `/health` | No | Liveness/Readiness & DB connectivity probe |
| `GET` | `/metrics` | No | Prometheus metrics exposition endpoint |
| `POST` | `/api/auth/register` | No | Register a new user account |
| `POST` | `/api/auth/login` | No | Authenticate and receive signed JWT |
| `GET` | `/api/auth/me` | Bearer JWT | Get current authenticated user profile |
| `GET` | `/api/notes` | Bearer JWT | List notes (supports `?search=`, `?category=`, `?archived=`) |
| `POST` | `/api/notes` | Bearer JWT | Create a new note |
| `GET` | `/api/notes/<id>` | Bearer JWT | Fetch a specific note owned by user |
| `PUT` | `/api/notes/<id>` | Bearer JWT | Update note, pin status, or archive status |
| `DELETE` | `/api/notes/<id>` | Bearer JWT | Permanently delete a note |
| `GET` | `/api/notes/categories` | Bearer JWT | List distinct note categories |
| `GET` | `/api/notes/stats` | Bearer JWT | Retrieve user note counts & metrics |
| `GET` | `/api/admin/users` | Admin JWT | List all registered users and credential status |
| `PUT` | `/api/admin/users/<id>/status` | Admin JWT | Reject or reinstate a user ID |
| `DELETE` | `/api/admin/users/<id>` | Admin JWT | Delete a user ID and cascade its notes |

---

## 📊 Evaluation Rubric Mapping (100 + 10 Marks)

| Rubric Component | Marks | Repository Artifact |
|---|---|---|
| **Application Development** | 15 | [`app/`](app/), [`tests/`](tests/) |
| **Git Repository Management** | 10 | [`git-setup/`](git-setup/), `main` & `develop` branches |
| **Jenkins CI/CD Pipeline** | 10 | [`Jenkinsfile`](Jenkinsfile), [`.github/workflows/ci.yml`](.github/workflows/ci.yml) |
| **Docker Implementation** | 10 | [`Dockerfile`](Dockerfile), [`docker-compose.yml`](docker-compose.yml) |
| **Kubernetes Deployment** | 15 | [`k8s/`](k8s/) |
| **Ansible Automation** | 10 | [`ansible/`](ansible/) |
| **Terraform Infrastructure** | 10 | [`terraform/`](terraform/) |
| **Monitoring & Logging** | 5 | [`monitoring/`](monitoring/), [`logging/`](logging/) |
| **Security Implementation** | 5 | [`sonar-project.properties`](sonar-project.properties), [`k8s/rbac.yaml`](k8s/rbac.yaml), Trivy scan |
| **GitOps / Deployment Strategy** | 5 | [`argocd/`](argocd/), [`deployment-strategy/`](deployment-strategy/) |
| **Documentation** | 3 | [`README.md`](README.md), [`ARCHITECTURE.md`](ARCHITECTURE.md), [`TECHNICAL_REPORT.md`](TECHNICAL_REPORT.md) |
| **Demonstration & Defense** | 2 | [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md), [`PRESENTATION_OUTLINE.md`](PRESENTATION_OUTLINE.md) |
| **Bonus Features** | +10 | [`BONUS_FEATURES.md`](BONUS_FEATURES.md) (HPA, Helm, Ingress, Trivy, DB Backups) |

---

## 📚 Additional Documentation

- **[Architecture & Data Flow Diagrams](ARCHITECTURE.md)**
- **[Technical Report Outline (20 Pages)](TECHNICAL_REPORT.md)**
- **[10-Minute Presentation Outline](PRESENTATION_OUTLINE.md)**
- **[10–15 Minute Live Demo Script](DEMO_SCRIPT.md)**
- **[Bonus Features Guide](BONUS_FEATURES.md)**

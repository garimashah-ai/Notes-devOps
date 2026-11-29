# CloudNotes - Cloud-Native Notes Application
### University Capstone Project Deliverable
**Course:** DevOps & Automation Lab (`ENSP461`)  
**Program:** B.Tech Computer Science & Engineering (Semester VII)  
**Project Title:** Design and Implementation of an End-to-End DevOps Pipeline for Cloud-Native Application Deployment  
**Maximum Evaluation Score:** 100 Marks (+ 10 Bonus Marks)

---

## 🌟 Executive Overview
**CloudNotes** is an enterprise-grade, cloud-native notes management platform built specifically to fulfill and exceed all laboratory requirements of the B.Tech CSE Semester VII DevOps & Automation Lab syllabus. It couples a secure, high-performance RESTful API and modern responsive Single-Page Application (SPA) with a complete automated DevOps delivery engine spanning Git branching, Jenkins CI/CD, SonarQube SAST, Docker containerization, Kubernetes orchestration, Blue-Green zero-downtime deployment, Ansible configuration management, Terraform Infrastructure as Code (IaC), Prometheus/Grafana observability, ELK/Fluentd centralized logging, and GitOps with ArgoCD.

---

## 🏗️ Architecture & Technology Stack Choices

### 1. Application Layer (15 Marks)
* **Backend:** Python 3.11+ / Flask 3.1 with SQLAlchemy 2.0 ORM.
  * *Rationale:* Lightweight, high-throughput microservices architecture with minimal cold-start overhead, clean separation of concerns, and native Python 3 ecosystem support.
* **Authentication:** Stateless JSON Web Tokens (`PyJWT`) with salted `scrypt` cryptographic password hashing (`werkzeug.security`). Strict multi-tenant user data isolation: each note is owned and accessed strictly by its authenticated owner.
* **Database:** 
  * Development / Unit Tests: Zero-config SQLite (with `StaticPool` in-memory test isolation).
  * Production / Containers / Kubernetes: Persistent PostgreSQL 15 on dedicated `PersistentVolume`.
* **Frontend:** Bespoke Modern Glassmorphism Single-Page Application.
  * *Stack Choice:* Pure HTML5, Modern CSS3 Design Tokens (Plus Jakarta Sans & Inter typography, dark/light theme switching, CSS variables, cubic-bezier micro-interactions, skeleton loaders, custom toasts, responsive grid layout down to 320px), and vanilla ES6+ state controller.
  * *Rationale:* Zero Node.js `node_modules` dependency bloat, instant hot reloading, zero Docker compilation failures, blazingly fast 100/100 Lighthouse performance, and zero client-server hydration mismatch during laboratory demonstrations.
* **Observability Exporter:** Prometheus Client library (`prometheus_client`) exposing `/metrics` with custom counters, histograms, and gauges.

### 2. DevOps & Infrastructure Stack
| Phase | Domain | Tooling & Technology | Purpose in Project |
|---|---|---|---|
| **Phase 1** | Version Control | Git & GitHub | Feature branching, pull requests, automated merge conflict resolution |
| **Phase 2** | Continuous Integration | Jenkins (Declarative Pipeline) | Automated linting, test execution, coverage, SonarQube analysis, image packaging |
| **Phase 3** | Containerization | Docker & Docker Compose | Multi-stage, non-root secure Dockerfile; multi-container local stack |
| **Phase 4** | Container Orchestration | Kubernetes (k8s / k3s / minikube) | Deployments, Services, ConfigMaps, Secrets, PV/PVC, HPA, Ingress, RBAC |
| **Phase 5** | Configuration Automation | Ansible | Playbooks for Docker, K8s cluster, app deployment, and system hardening |
| **Phase 6** | Infrastructure as Code | Terraform | Modular AWS/local infrastructure (VPC, Subnets, Security Groups, Compute) |
| **Phase 7** | Metrics & Monitoring | Prometheus & Grafana | Custom HTTP metrics, CPU/memory telemetry, latency histograms, dashboards |
| **Phase 8** | Centralized Logging | ELK Stack & Fluentd | Structured JSON application logs, container stdout, cluster audit logs |
| **Phase 9** | DevSecOps & Security | SonarQube, Trivy, RBAC, Secrets | SAST quality gates, CVE image scanning, least privilege ServiceAccounts |
| **Phase 10** | Deployment Strategy | Blue-Green Deployment | Zero-downtime traffic switching between v1 (blue) and v2 (green) |
| **Phase 11** | GitOps | ArgoCD | Declarative Git-driven Kubernetes synchronization and self-healing |

---

## 📁 Repository Directory Structure

```text
note/
├── .github/
│   └── workflows/
│       └── ci.yml                     # Bonus GitHub Actions CI workflow
├── .dockerignore                      # Docker build exclusion rules
├── .env.example                       # Environment secrets template
├── .gitignore                         # Git repository exclusion rules
├── Dockerfile                         # Multi-stage secure non-root Dockerfile
├── Jenkinsfile                        # Declarative 9-stage CI/CD pipeline
├── README.md                          # Master project documentation
├── ARCHITECTURE.md                    # Detailed architecture & data flow diagrams
├── TECHNICAL_REPORT.md                # 20-page laboratory capstone technical report
├── PRESENTATION_OUTLINE.md            # 10-minute presentation deck & speaker notes
├── DEMO_SCRIPT.md                     # 10-15 minute live demo execution script
├── BONUS_FEATURES.md                  # Implementation of bonus marks deliverables
├── docker-compose.yml                 # App + PostgreSQL database containers
├── docker-compose.monitoring.yml      # Prometheus + Grafana monitoring stack
├── docker-compose.logging.yml         # Elasticsearch + Logstash + Kibana (ELK)
├── requirements.txt                   # Production Python dependencies
├── requirements-dev.txt               # Testing and linting dependencies
├── run.py                             # Application entrypoint
├── sonar-project.properties           # SonarQube scanner configuration
│
├── app/                               # Application source code
│   ├── __init__.py                    # Flask application factory & error handlers
│   ├── auth.py                        # JWT generation, decode, and @token_required decorator
│   ├── config.py                      # Environment-based configuration
│   ├── database.py                    # SQLAlchemy engine & scoped session management
│   ├── logger.py                      # JSON structured logger for ELK/Fluentd
│   ├── metrics.py                     # Custom Prometheus metrics definitions
│   ├── models.py                      # User and Note SQLAlchemy models
│   ├── routes.py                      # REST API endpoints & SPA route
│   ├── static/                        # Frontend assets
│   │   ├── css/style.css              # Modern design system & responsive theme
│   │   └── js/app.js                  # Frontend SPA client controller
│   └── templates/
│       └── index.html                 # Semantic, accessible HTML5 dashboard template
│
├── tests/                             # Automated test suite (16 tests, 100% pass)
│   ├── __init__.py
│   ├── conftest.py                    # Pytest test fixtures & in-memory test database
│   ├── test_auth.py                   # User registration, login, and validation tests
│   ├── test_notes.py                  # CRUD operations, ownership isolation, search tests
│   └── test_metrics.py                # Healthcheck and Prometheus metrics verification
│
├── k8s/                               # Kubernetes production manifests
│   ├── namespace.yaml                 # notes-prod namespace
│   ├── configmap.yaml                 # Environment configuration
│   ├── secret.yaml                    # Encrypted credentials & JWT keys
│   ├── pv-pvc.yaml                    # PersistentVolume & PersistentVolumeClaim
│   ├── postgres-deployment.yaml       # PostgreSQL stateful deployment & service
│   ├── app-deployment.yaml            # Notes app deployment (3 replicas, rolling update)
│   ├── service.yaml                   # NodePort service (port 30080)
│   ├── ingress.yaml                   # Ingress controller routing
│   ├── rbac.yaml                      # ServiceAccount, Role, and RoleBinding
│   ├── hpa.yaml                       # Horizontal Pod Autoscaler (Bonus)
│   └── backup-cronjob.yaml            # Automated PostgreSQL backup CronJob (Bonus)
│
├── deployment-strategy/               # Blue-Green Deployment (Phase 10)
│   ├── app-blue-deployment.yaml       # Blue Deployment (v1.0.0)
│   ├── app-green-deployment.yaml      # Green Deployment (v2.0.0)
│   ├── blue-green-service.yaml        # Traffic router service with selector
│   ├── switch-traffic.sh              # Bash zero-downtime traffic switcher
│   └── switch-traffic.ps1             # PowerShell traffic switcher
│
├── argocd/                            # GitOps Manifests (Phase 11)
│   ├── application.yaml               # Notes App ArgoCD Application CRD
│   ├── root-app.yaml                  # App of Apps pattern
│   └── project.yaml                   # ArgoCD Project boundaries
│
├── terraform/                         # Terraform Modular IaC (Phase 6)
│   ├── main.tf                        # Root orchestration calling VPC & compute
│   ├── providers.tf                   # AWS & local provider definitions
│   ├── variables.tf                   # Parameterized inputs
│   ├── outputs.tf                     # Cluster endpoints & IP outputs
│   ├── terraform.tfvars.example       # Example variable inputs
│   └── modules/
│       ├── vpc/                       # VPC, Subnets, Internet Gateway, Route Tables
│       │   ├── main.tf, variables.tf, outputs.tf
│       └── compute/                   # Master & Worker EC2 nodes, Security Groups
│           ├── main.tf, variables.tf, outputs.tf
│
├── ansible/                           # Ansible Automation (Phase 5)
│   ├── ansible.cfg                    # Ansible configuration
│   ├── inventory.ini                  # Target cluster nodes inventory
│   ├── install-docker.yml             # Playbook 1: Docker & Compose installation
│   ├── install-k8s.yml                # Playbook 2: K8s packages, containerd, sysctl
│   ├── deploy-app.yml                 # Playbook 3: K8s manifests & app deployment
│   └── config-management.yml          # Playbook 4: Security baseline, UFW firewall, NTP
│
├── monitoring/                        # Prometheus & Grafana (Phase 7)
│   ├── prometheus.yml                 # Scrape configs for App, Pods, and Node
│   ├── alert-rules.yml                # Alert rules for latency & HTTP 5xx errors
│   └── dashboards/
│       ├── application-dashboard.json # Grafana dashboard for Notes App telemetry
│       └── system-dashboard.json      # Grafana dashboard for Kubernetes cluster health
│
├── logging/                           # Centralized Logging (Phase 8)
│   ├── logstash.conf                  # Logstash JSON pipeline for ELK
│   ├── fluentd-daemonset.yaml         # Fluentd Kubernetes DaemonSet
│   └── filebeat.yml                   # Filebeat container log shipper
│
├── helm/                              # Helm Chart Packaging (Bonus)
│   └── notes-app/                     # Chart.yaml, values.yaml, templates/
│
└── git-setup/                         # Git Demonstration Scripts (Phase 1)
    ├── init-git-repo.sh               # Branching, commit history & conflict resolution
    └── init-git-repo.ps1              # PowerShell equivalent
```

---

## 🚀 Quickstart Guide

### 1. Local Python Development (Zero-Config)
```bash
# Clone the repository
git clone https://github.com/student-org/notes-devops-capstone.git
cd notes-devops-capstone

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate       # On Windows: .\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run automated tests
pytest tests/ -v

# Run the application locally
python run.py
```
Open your browser at `http://localhost:5000` to interact with the SPA.

### 2. Docker & Docker Compose
To run the containerized application backed by PostgreSQL:
```bash
# Start Notes App and PostgreSQL
docker compose up -d --build

# Verify container health
docker compose ps

# Access application at http://localhost:5000
# View structured JSON logs
docker compose logs -f app
```

To run the Prometheus & Grafana monitoring stack alongside the app:
```bash
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
# Prometheus: http://localhost:9090
# Grafana:    http://localhost:3000 (admin / admin_devops_password)
```

### 3. Kubernetes Deployment (Minikube / MicroK8s / EKS)
```bash
# 1. Apply namespace, configurations, and secrets
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/rbac.yaml

# 2. Apply persistent storage and database
kubectl apply -f k8s/pv-pvc.yaml
kubectl apply -f k8s/postgres-deployment.yaml

# 3. Wait for PostgreSQL pod readiness
kubectl rollout status deployment/notes-postgres -n notes-prod

# 4. Deploy Notes App and Service
kubectl apply -f k8s/app-deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml

# 5. Access via NodePort 30080 or port-forward
kubectl port-forward svc/notes-app-service 5000:80 -n notes-prod
```

### 4. Demonstrating Blue-Green Zero-Downtime Deployment
```bash
# 1. Deploy both Blue (v1.0.0) and Green (v2.0.0) deployments
kubectl apply -f deployment-strategy/app-blue-deployment.yaml
kubectl apply -f deployment-strategy/app-green-deployment.yaml
kubectl apply -f deployment-strategy/blue-green-service.yaml

# 2. Switch live traffic from Blue to Green instantly
chmod +x deployment-strategy/switch-traffic.sh
./deployment-strategy/switch-traffic.sh green

# 3. If needed, rollback instantly to Blue
./deployment-strategy/switch-traffic.sh blue
```

### 5. Ansible Playbook Execution
```bash
cd ansible
# Test host connectivity
ansible all -m ping -i inventory.ini

# Run system configuration & security hardening
ansible-playbook -i inventory.ini config-management.yml

# Install Docker on nodes
ansible-playbook -i inventory.ini install-docker.yml

# Install Kubernetes components
ansible-playbook -i inventory.ini install-k8s.yml

# Deploy application stack
ansible-playbook -i inventory.ini deploy-app.yml
```

### 6. Terraform Infrastructure Provisioning
```bash
cd terraform
# Initialize Terraform and download providers
terraform init

# Validate configuration syntax
terraform validate

# Review execution plan
terraform plan

# Provision infrastructure
terraform apply -auto-approve
```

---

## 📊 Rubric Alignment & Marks Mapping

| Rubric Area | Allotted Marks | Implementation Proof & Deliverable Location |
|---|---|---|
| **Application Development** | **15** | `app/`: JWT Auth, multi-tenant CRUD, PostgreSQL persistence, `/metrics` endpoint, modern responsive glassmorphism UI |
| **Git Repository Management**| **10** | `git-setup/init-git-repo.sh`: Branching (`main`, `develop`, `feature/*`), conflict simulation and resolution |
| **Jenkins CI/CD Pipeline** | **10** | `Jenkinsfile`: 9 declarative stages (Checkout, Lint, Pytest, SonarQube, Trivy, Docker Build, Push, GitOps) |
| **Docker Implementation** | **10** | `Dockerfile`: Multi-stage, non-root user, healthcheck probe. `docker-compose.yml`: multi-container app + db |
| **Kubernetes Deployment** | **15** | `k8s/`: Deployments, Services, ConfigMap, Secret, PV/PVC, Scaling, Rolling update, and Rollback |
| **Ansible Automation** | **10** | `ansible/`: 4 modular playbooks (Docker, K8s, App deployment, and Security baseline hardening) |
| **Terraform Infrastructure**| **10** | `terraform/`: Modular architecture (`vpc`, `compute`), variables, outputs, and auto-generated Ansible inventory |
| **Monitoring & Logging** | **5** | `monitoring/` & `logging/`: Prometheus scrape config, Grafana JSON dashboards, ELK Logstash, Fluentd DaemonSet |
| **Security Implementation** | **5** | `sonar-project.properties`, Trivy scan stage in Jenkins, non-root containers, K8s RBAC, secure Jenkins credentials |
| **GitOps / Deployment Strategy**| **5** | `deployment-strategy/`: Blue-Green manifests + switcher script. `argocd/`: ArgoCD Application CRDs |
| **Documentation** | **3** | `README.md`, `ARCHITECTURE.md`, `TECHNICAL_REPORT.md` (20 pages), `DEMO_SCRIPT.md`, `PRESENTATION_OUTLINE.md` |
| **Demonstration & Defense** | **2** | Full demonstration readiness with live scripts, test suites, and pre-filled demo account in UI |
| **Bonus Features** | **+10** | `BONUS_FEATURES.md`: HPA autoscaling, Helm charts, Ingress, Trivy scanner, Automated DB backups, Slack alerts |
| **TOTAL** | **100 + 10** | **Complete capstone submission package** |
#   N o t e s - d e v O p s  
 #   N o t e s - d e v O p s  
 
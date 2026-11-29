# CloudNotes Architecture & System Design Specification
**Course:** ENSP461 DevOps & Automation Lab | B.Tech CSE Semester VII

---

## 1. High-Level End-to-End Pipeline Overview

The project implements a complete DevSecOps lifecycle connecting the developer to the cloud-native production cluster:

```mermaid
flowchart LR
    Dev[Developer] -->|1. git push| GH[GitHub Repository]
    GH -->|2. Webhook Trigger| Jen[Jenkins CI/CD Server]
    
    subgraph CI_Pipeline ["Jenkins Continuous Integration Pipeline"]
        direction TB
        Lint[Stage 1: Flake8 Linting] --> Test[Stage 2: Pytest Suite]
        Test --> Sonar[Stage 3: SonarQube SAST]
        Sonar --> QG{Quality Gate Passed?}
        QG -->|Yes| DBuild[Stage 4: Multi-Stage Docker Build]
        DBuild --> Trivy[Stage 5: Trivy CVE Scan]
        Trivy --> DPush[Stage 6: Push to Registry]
    end

    Jen --> CI_Pipeline
    DPush --> Reg[(Container Registry)]
    
    subgraph GitOps_Sync ["GitOps Continuous Deployment"]
        Argo[ArgoCD Controller] -->|Polls Manifests| GH
        Argo -->|Syncs Target State| K8sCluster[Kubernetes Cluster]
    end

    DPush -->|Update Image Tag| GH
    
    subgraph K8sCluster ["Kubernetes Production Cluster"]
        direction TB
        Ing[Nginx Ingress / Service] --> Router{Blue-Green Service}
        Router -->|Live Traffic| Blue[Deployment: Blue v1.0.0]
        Router -.->|Staged Traffic| Green[Deployment: Green v2.0.0]
        Blue --> PG[(PostgreSQL State PVC)]
        Green --> PG
    end

    subgraph Observability ["Telemetry & Logging"]
        Prom[Prometheus] -->|Scrapes /metrics| Blue
        Graf[Grafana] -->|Visualizes| Prom
        Fluentd[Fluentd DaemonSet] -->|Aggregates Logs| ELK[(Elasticsearch / Kibana)]
    end

    User[End User] -->|HTTP / SPA| Ing
```

---

## 2. Infrastructure Topology (Terraform & Ansible)

The underlying cloud infrastructure is provisioned reproducibly using Terraform into an isolated AWS VPC, and then configured via Ansible:

```text
+---------------------------------------------------------------------------------------+
| AWS Virtual Private Cloud (10.0.0.0/16)                                                |
|                                                                                       |
|   +------------------------------------+  +---------------------------------------+   |
|   | Public Subnet A (10.0.1.0/24)      |  | Public Subnet B (10.0.2.0/24)         |   |
|   |                                    |  |                                       |   |
|   |  +------------------------------+  |  |  +---------------------------------+  |   |
|   |  | K8s Master Control Plane     |  |  |  | K8s Worker Node 2               |  |   |
|   |  | (kube-apiserver, etcd,       |  |  |  | (kubelet, containerd, kube-proxy)|  |   |
|   |  |  controller-mgr, scheduler)  |  |  |  | Notes App Pods (Replica 3)      |  |   |
|   |  | IP: 10.0.1.10                |  |  |  | IP: 10.0.2.11                   |  |   |
|   |  +------------------------------+  |  |  +---------------------------------+  |   |
|   |                                    |  |                                       |   |
|   |  +------------------------------+  |  +---------------------------------------+   |
|   |  | K8s Worker Node 1            |  |                                              |
|   |  | (kubelet, containerd)        |  |  +---------------------------------------+   |
|   |  | Notes App Pods (Replica 1, 2)|  |  | Internet Gateway (0.0.0.0/0)          |   |
|   |  | PostgreSQL Pod + PV (5Gi)    |  |  +---------------------------------------+   |
|   |  | IP: 10.0.1.11                |  |                                              |
|   |  +------------------------------+  |                                              |
|   +------------------------------------+                                              |
+---------------------------------------------------------------------------------------+
```

---

## 3. Application Data Flow & Authentication Architecture

```sequenceDiagram
    autonumber
    actor User as User Browser (SPA)
    participant API as Flask REST API
    participant Auth as JWT Auth Engine
    participant DB as PostgreSQL Database
    participant Prom as Prometheus Scraper

    User->>API: POST /api/auth/login { username, password }
    API->>DB: Query user by username
    DB-->>API: Return password_hash
    API->>Auth: Verify hash (scrypt) & sign JWT (HS256)
    Auth-->>API: JWT Token (exp: 24h)
    API-->>User: 200 OK { token, user_profile }
    Note over User: Token stored in localStorage

    User->>API: GET /api/notes (Header: Bearer <token>)
    API->>Auth: Decode & validate JWT claims
    Auth-->>API: User ID validated
    API->>DB: SELECT * FROM notes WHERE user_id = :uid
    DB-->>API: Return notes rows
    API-->>User: 200 OK [ notes list ]

    loop Every 15 seconds
        Prom->>API: GET /metrics
        API-->>Prom: 200 OK (Prometheus text exposition format)
    end
```

---

## 4. Blue-Green Zero-Downtime Deployment Flow

1. **Current State:**
   - `notes-app-blue` runs `v1.0.0` (3 replicas).
   - `notes-production-service` selector is configured as `version: blue`.
   - External traffic reaches `notes-app-blue`.
2. **Release New Version:**
   - Deploy `notes-app-green` with `v2.0.0` (3 replicas).
   - Wait for Kubernetes readiness probes (`/health`) to confirm all green pods are healthy.
3. **Cutover (Atomic):**
   - Execute `kubectl patch service notes-production-service -p '{"spec":{"selector":{"version":"green"}}}'`.
   - Kubernetes endpoints controller immediately shifts traffic to green pods with **zero dropped requests**.
4. **Decommission / Fallback:**
   - Blue pods remain standby for instant rollback if anomalies appear in Grafana.
   - Once verified, blue pods can be scaled to 0 or replaced in the next cycle.

---

## 5. Security & DevSecOps Controls
* **Network Segmentation:** Pod-to-pod communication restricted via Kubernetes network policies and security groups.
* **Non-Root Execution:** App containers run as UID `10001` (`appuser`).
* **Static Analysis:** SonarQube scanner enforces 0 critical vulnerabilities and >80% code coverage.
* **Container Vulnerability Management:** Trivy automatically scans images for OS/library CVEs.
* **Secrets Segregation:** Database passwords and JWT encryption keys are stored in Kubernetes `Secret` objects and injected via environment variables, never hardcoded in source control.

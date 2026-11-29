# Bonus Features Specification & Implementation Guide
### DevOps & Automation Lab Capstone (ENSP461)
**Extra Marks Allotment:** Up to 10 Extra Marks

This document provides detailed implementation specifications for the six bonus features implemented in the CloudNotes project:

---

## 1. Horizontal Pod Autoscaler (HPA)
* **Location:** [`k8s/hpa.yaml`](file:///c:/Users/lenovo/Desktop/note/k8s/hpa.yaml)
* **Capability:** Automatically scales Notes Application pods based on observed CPU and memory load.
* **Specification:**
  * Target Deployment: `notes-app`
  * Minimum Replicas: `2`
  * Maximum Replicas: `10`
  * CPU Utilization Metric: `70%` average target
  * Memory Utilization Metric: `80%` average target
* **Verification Command:**
  ```bash
  kubectl apply -f k8s/hpa.yaml
  kubectl get hpa -n notes-prod
  ```

---

## 2. Production Helm Charts
* **Location:** [`helm/notes-app/`](file:///c:/Users/lenovo/Desktop/note/helm/notes-app/)
* **Capability:** Packages all Kubernetes resources into a parameterized, reusable Helm chart.
* **Included Components:**
  * `Chart.yaml`: Metadata, versioning (1.0.0), maintainer specifications.
  * `values.yaml`: Default configurations for replica counts, image repository, resource limits, and service ports.
  * Templates: `deployment.yaml`, `service.yaml`, `configmap.yaml`, `secret.yaml`, `ingress.yaml`, and `_helpers.tpl`.
* **Deployment Command:**
  ```bash
  helm install notes-app ./helm/notes-app -n notes-prod --create-namespace
  helm upgrade notes-app ./helm/notes-app --set replicaCount=4 -n notes-prod
  ```

---

## 3. Kubernetes Ingress Controller Integration
* **Location:** [`k8s/ingress.yaml`](file:///c:/Users/lenovo/Desktop/note/k8s/ingress.yaml)
* **Capability:** Directs external HTTP traffic into the cluster using standard host-based routing.
* **Specification:**
  * Ingress Class: `nginx`
  * Hostname: `notes.local`
  * Path Routing: Prefix `/` routed to `notes-app-service:80`
  * SSL/TLS ready annotations.

---

## 4. Shift-Left Container Vulnerability Scanning (Trivy)
* **Location:** Integrated in [`Jenkinsfile`](file:///c:/Users/lenovo/Desktop/note/Jenkinsfile) & [`.github/workflows/ci.yml`](file:///c:/Users/lenovo/Desktop/note/.github/workflows/ci.yml)
* **Capability:** Scans container images for Known Common Vulnerabilities and Exposures (CVEs) before pushing to the container registry.
* **Configuration:**
  * Scans for `HIGH` and `CRITICAL` severity CVEs.
  * Generates tabular vulnerability audit reports in the build console.

---

## 5. Automated Database Backup CronJob
* **Location:** [`k8s/backup-cronjob.yaml`](file:///c:/Users/lenovo/Desktop/note/k8s/backup-cronjob.yaml)
* **Capability:** Scheduled daily automated database backup running in a lightweight container.
* **Specification:**
  * Schedule: Daily at `02:00 AM UTC` (`0 2 * * *`).
  * Action: Executes `pg_dump` against PostgreSQL service and saves timestamped `.sql` archives to persistent volume storage `/backups`.
  * Retention: Automatically manages successful and failed job history.

---

## 6. Centralized ELK Stack & Fluentd Logging
* **Location:** [`docker-compose.logging.yml`](file:///c:/Users/lenovo/Desktop/note/docker-compose.logging.yml), [`logging/logstash.conf`](file:///c:/Users/lenovo/Desktop/note/logging/logstash.conf), [`logging/fluentd-daemonset.yaml`](file:///c:/Users/lenovo/Desktop/note/logging/fluentd-daemonset.yaml)
* **Capability:** Ingests structured JSON logs emitted by the application logger, aggregates container logs via Fluentd DaemonSets, and indexes them into Elasticsearch for Kibana search.

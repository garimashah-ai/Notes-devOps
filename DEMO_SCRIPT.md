# 10–15 Minute Laboratory Demonstration Script
**Course:** ENSP461 DevOps & Automation Lab | B.Tech CSE Semester VII  
**Project:** CloudNotes Application & Automated DevOps Pipeline  
**Target Audience:** Lab Examiner, Course Coordinator, and External Evaluator

---

## Demonstration Timeline & Checklist

| Time | Phase / Feature | Commands / Actions | Expected Outcome |
|---|---|---|---|
| **0:00 - 2:00** | Application UI & CRUD | Open browser at `http://localhost:5000` | Beautiful SPA, Login, Create/Edit/Pin/Search notes |
| **2:00 - 3:30** | Automated Test Suite | `python -m pytest tests/ -v` | 16 tests pass in <6 seconds |
| **3:30 - 5:00** | Docker & Compose | `docker compose ps` & `docker compose logs` | Container health checks, PostgreSQL connectivity |
| **5:00 - 7:30** | Kubernetes Orchestration | `kubectl get pods,svc -n notes-prod` | 3 app replicas, scaling, rolling update, rollback |
| **7:30 - 9:30** | Blue-Green Traffic Switch | `./deployment-strategy/switch-traffic.sh` | Instant cutover from Blue (v1) to Green (v2) |
| **9:30 - 11:30** | Jenkins CI/CD & SonarQube | Open Jenkins Dashboard (`http://localhost:8080`) | 9 stages green, SonarQube Quality Gate passed |
| **11:30 - 13:00** | Monitoring & Logging | Grafana (`http://localhost:3000`) & `/metrics` | Live latency graph, Prometheus metrics, ELK logs |
| **13:00 - 15:00** | Ansible & Terraform | Inspect `terraform/` & `ansible/` playbooks | Modular IaC and configuration automation scripts |

---

## Step-by-Step Examiner Demonstration Script

### Segment 1: Application Walkthrough & User CRUD (0:00 - 2:00)
**Action:** Open `http://localhost:5000` in the browser.
1. **Show Landing Page & Theme Toggle:**
   - Point out the modern Glassmorphism hero section and click the Sun/Moon icon to toggle between dark and light themes smoothly.
2. **Demonstrate Authentication:**
   - Click **"⚡ Fill Demo Account"** to pre-populate credentials (`devops_student` / `Capstone2026!`).
   - Click **Sign In** (or Create Account). Show the instant toast notification: *"Welcome back, devops_student!"*.
3. **Demonstrate Note CRUD Lifecycle:**
   - Click **"+ New Note"** (or press `Ctrl+N`).
   - Enter Title: `Kubernetes Cluster Architecture`, Category: `DevOps`, pick the Indigo color swatch, check `Pin to top of workspace`, and type content: `Demonstrating persistent note ownership and automated rolling updates.`
   - Click **Save Note**. Point out how the note appears in the **📌 Pinned Notes** section with an accent border.
4. **Demonstrate Live Search & Category Filtering:**
   - Press `/` to focus the search bar, type `Kubernetes`. The list filters instantly. Clear the search.
   - Click the **"DevOps"** category chip to show dynamic filtering.
5. **Demonstrate Data Isolation:**
   - Open an Incognito window, register a second user (`evaluator_test`).
   - Verify that the second user's workspace is completely clean and cannot see `devops_student`'s notes.

---

### Segment 2: Automated Pytest Suite Verification (2:00 - 3:30)
**Action:** Open terminal and run:
```bash
python -m pytest tests/ -v
```
**Spoken Commentary:**
> "Here we run our automated test suite across authentication, CRUD authorization, and metrics. All 16 tests execute and pass in under 6 seconds, validating that input validation, password security, user data isolation, and Prometheus scraping meet all requirements."

**Expected Terminal Output:**
```text
tests/test_auth.py::test_user_registration_success PASSED
tests/test_auth.py::test_user_registration_validation_errors PASSED
tests/test_auth.py::test_duplicate_user_registration PASSED
tests/test_auth.py::test_user_login_success PASSED
tests/test_auth.py::test_user_login_invalid_credentials PASSED
tests/test_auth.py::test_get_current_user_profile PASSED
tests/test_auth.py::test_missing_or_invalid_auth_token PASSED
tests/test_metrics.py::test_health_check_endpoint PASSED
tests/test_metrics.py::test_prometheus_metrics_endpoint PASSED
tests/test_metrics.py::test_frontend_index_route PASSED
tests/test_notes.py::test_create_and_read_note PASSED
tests/test_notes.py::test_update_note PASSED
tests/test_notes.py::test_delete_note PASSED
tests/test_notes.py::test_user_note_isolation PASSED
tests/test_notes.py::test_search_and_category_filtering PASSED
tests/test_notes.py::test_categories_and_stats_endpoints PASSED
============================= 16 passed in 5.73s ==============================
```

---

### Segment 3: Containerization & Docker Compose (3:30 - 5:00)
**Action:** Inspect Docker container configuration and status:
```bash
docker compose ps
docker compose logs --tail=20 app
```
**Spoken Commentary:**
> "Our application runs inside an isolated Docker network. Our Dockerfile utilizes a multi-stage build running under an unprivileged user UID 10001 with active curl health checks. The PostgreSQL database is attached to a named persistent volume so that container restarts never lose user data."

---

### Segment 4: Kubernetes Scaling, Rolling Updates, and Rollback (5:00 - 7:30)
**Action:** Demonstrate Kubernetes operations in front of the evaluator:
```bash
# 1. View running pods and services in notes-prod namespace
kubectl get pods,svc -n notes-prod

# 2. Demonstrate Dynamic Pod Scaling (Scale from 3 to 5 replicas)
kubectl scale deployment notes-app --replicas=5 -n notes-prod
kubectl get pods -n notes-prod -l app=notes-app

# 3. Demonstrate Rolling Update (Update image to v2.0.0 with zero downtime)
kubectl set image deployment/notes-app notes-app=devopsstudent/notes-app:2.0.0 -n notes-prod
kubectl rollout status deployment/notes-app -n notes-prod

# 4. Demonstrate Instant Rollback (Undo previous update)
kubectl rollout undo deployment/notes-app -n notes-prod
kubectl rollout status deployment/notes-app -n notes-prod
```
**Spoken Commentary:**
> "Kubernetes handles our deployment declaratively. Notice that when we trigger a rolling update, Kubernetes enforces `maxSurge: 1` and `maxUnavailable: 0`, spawning the new pod before terminating the old one. If a regression is detected, `kubectl rollout undo` reverts the cluster state instantly."

---

### Segment 5: Blue-Green Deployment Zero-Downtime Switch (7:30 - 9:30)
**Action:** Run the automated traffic switcher script:
```bash
# Verify both Blue and Green deployments are active
kubectl get deployments -n notes-prod -l app=notes-app

# Switch live production service selector from Blue to Green
./deployment-strategy/switch-traffic.sh green
```
**Spoken Commentary:**
> "This demonstrates Phase 10: Blue-Green deployment. Both blue and green replica sets are running side by side. When we run our switcher script, it verifies that green pods have passed health checks before atomically updating the production service selector. Live users experience zero dropped requests."

---

### Segment 6: Jenkins CI/CD & SonarQube Quality Gates (9:30 - 11:30)
**Action:** Open Jenkins web console at `http://localhost:8080` (or show Jenkinsfile and GitHub Actions):
1. Show the 9 pipeline stages: Checkout -> Lint -> Tests -> SonarQube -> Quality Gate -> Docker Build -> Trivy -> Push -> GitOps.
2. Highlight the Trivy container vulnerability scan stage ensuring no HIGH/CRITICAL CVEs enter production.
3. Show `sonar-project.properties` and the SonarQube dashboard verifying code coverage.

---

### Segment 7: Monitoring & Observability (11:30 - 13:00)
**Action:** Show live telemetry endpoints:
1. Open `http://localhost:5000/metrics`:
   - Point out `notes_http_requests_total`, `notes_http_request_duration_seconds`, and `notes_total_count`.
2. Open Grafana at `http://localhost:3000`:
   - Show the **CloudNotes - Application Performance Dashboard** displaying real-time request rates, latency histograms, and status code distributions.
3. Show `logging/logstash.conf` and `logging/fluentd-daemonset.yaml` collecting structured JSON logs for centralized ELK indexing.

---

### Segment 8: Infrastructure as Code & Q&A Defense (13:00 - 15:00)
**Action:** Walk through Terraform modules and Ansible playbooks:
- `terraform/modules/vpc` and `terraform/modules/compute`.
- `ansible/install-k8s.yml` and `ansible/deploy-app.yml`.
- Answer any specific questions from the evaluation rubric.

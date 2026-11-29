// ==============================================================================
// Jenkins Declarative Pipeline for Cloud-Native Notes Application
// Integrates: Build, Test, SonarQube, Trivy Security, Docker Packaging & GitOps
// Course: ENSP461 DevOps & Automation Lab Capstone
// ==============================================================================

pipeline {
    agent any

    triggers {
        // Trigger automatically after every Git push via GitHub webhook or polling
        githubPush()
        pollSCM('H/5 * * * *')
    }

    environment {
        APP_NAME          = 'notes-app'
        DOCKER_REGISTRY   = 'docker.io'
        DOCKER_IMAGE      = 'devopsstudent/notes-app'
        IMAGE_TAG         = "${env.BUILD_NUMBER}"
        REGISTRY_CREDS    = 'dockerhub-credentials-id'
        SONAR_SCANNER     = 'SonarQubeScanner'
        SLACK_CHANNEL     = '#devops-deployments'
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '15'))
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
        ansiColor('xterm')
    }

    stages {
        // ----------------------------------------------------------------------
        // Stage 1: Checkout Source Code
        // ----------------------------------------------------------------------
        stage('Checkout SCM') {
            steps {
                echo "📥 Checking out branch: ${env.GIT_BRANCH ?: 'main'}"
                checkout scm
            }
        }

        // ----------------------------------------------------------------------
        // Stage 2: Environment Setup & Python Linting
        // ----------------------------------------------------------------------
        stage('Lint & Code Quality') {
            steps {
                echo '🔍 Executing flake8 static analysis...'
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements-dev.txt
                    flake8 app --count --select=E9,F63,F7,F82 --show-source --statistics
                '''
            }
        }

        // ----------------------------------------------------------------------
        // Stage 3: Automated Unit & Integration Tests with Coverage
        // ----------------------------------------------------------------------
        stage('Automated Tests') {
            steps {
                echo '🧪 Running Pytest automated test suite and generating coverage report...'
                sh '''
                    . venv/bin/activate
                    pytest tests/ --cov=app --cov-report=xml:coverage.xml --cov-report=term
                '''
            }
            post {
                always {
                    echo 'Publishing test execution results...'
                }
            }
        }

        // ----------------------------------------------------------------------
        // Stage 4: SonarQube Static Application Security Testing (SAST)
        // ----------------------------------------------------------------------
        stage('SonarQube Analysis') {
            steps {
                echo '🛡️ Running SonarQube Code Analysis...'
                withSonarQubeEnv('SonarQube') {
                    sh """
                        sonar-scanner \
                          -Dsonar.projectKey=notes-application \
                          -Dsonar.sources=app \
                          -Dsonar.tests=tests \
                          -Dsonar.python.coverage.reportPaths=coverage.xml
                    """
                }
            }
        }

        // ----------------------------------------------------------------------
        // Stage 5: SonarQube Quality Gate Check
        // ----------------------------------------------------------------------
        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        // ----------------------------------------------------------------------
        // Stage 6: Build Docker Container Image
        // ----------------------------------------------------------------------
        stage('Docker Build') {
            steps {
                echo "🐳 Building Docker image: ${DOCKER_IMAGE}:${IMAGE_TAG} and latest..."
                sh """
                    docker build \
                      --build-arg APP_VERSION=${IMAGE_TAG} \
                      -t ${DOCKER_IMAGE}:${IMAGE_TAG} \
                      -t ${DOCKER_IMAGE}:latest .
                """
            }
        }

        // ----------------------------------------------------------------------
        // Stage 7: Container Vulnerability Security Scan (Trivy)
        // ----------------------------------------------------------------------
        stage('Container Security Scan (Trivy)') {
            steps {
                echo '🔒 Scanning Docker image for CVE vulnerabilities using Trivy...'
                sh """
                    trivy image \
                      --severity HIGH,CRITICAL \
                      --exit-code 0 \
                      --format table \
                      ${DOCKER_IMAGE}:${IMAGE_TAG}
                """
            }
        }

        // ----------------------------------------------------------------------
        // Stage 8: Secure Push to Container Registry
        // ----------------------------------------------------------------------
        stage('Docker Push') {
            steps {
                echo "🚀 Pushing image ${DOCKER_IMAGE}:${IMAGE_TAG} to Registry..."
                withCredentials([usernamePassword(credentialsId: "${REGISTRY_CREDS}", usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
                    sh """
                        echo "\$DOCKER_PASS" | docker login -u "\$DOCKER_USER" --password-stdin ${DOCKER_REGISTRY}
                        docker push ${DOCKER_IMAGE}:${IMAGE_TAG}
                        docker push ${DOCKER_IMAGE}:latest
                    """
                }
            }
        }

        // ----------------------------------------------------------------------
        // Stage 9: GitOps Sync Trigger (ArgoCD Manifest Update)
        // ----------------------------------------------------------------------
        stage('Trigger GitOps Deployment') {
            steps {
                echo "🔄 Updating Kubernetes deployment image tag to ${IMAGE_TAG} for ArgoCD sync..."
                sh """
                    # Update image tag in k8s/app-deployment.yaml or deployment-strategy
                    sed -i 's|image: .*/notes-app:.*|image: ${DOCKER_IMAGE}:${IMAGE_TAG}|g' k8s/app-deployment.yaml
                    git config user.name 'Jenkins CI Robot'
                    git config user.email 'jenkins-bot@university.edu'
                    git add k8s/app-deployment.yaml
                    git commit -m "chore(gitops): update notes-app image to ${IMAGE_TAG} [skip ci]" || echo "No changes to commit"
                """
            }
        }
    }

    post {
        success {
            echo "✅ Build #${BUILD_NUMBER} completed successfully!"
            // Bonus: Slack notification
            // slackSend channel: "${SLACK_CHANNEL}", color: 'good', message: "SUCCESS: Pipeline ${JOB_NAME} #${BUILD_NUMBER} deployed successfully."
        }
        failure {
            echo "❌ Pipeline failed at build #${BUILD_NUMBER}. Check logs for details."
            // slackSend channel: "${SLACK_CHANNEL}", color: 'danger', message: "FAILURE: Pipeline ${JOB_NAME} #${BUILD_NUMBER} failed."
        }
        always {
            cleanWs()
        }
    }
}

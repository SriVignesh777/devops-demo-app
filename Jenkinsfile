// ============================================================
// JENKINS CI/CD PIPELINE
// Project: devops-demo-app
// Application: Python Flask
// ============================================================

pipeline {

    // Use any available Jenkins agent to execute this pipeline.
    agent any


    // --------------------------------------------------------
    // ENVIRONMENT VARIABLES
    // --------------------------------------------------------

    environment {

        // AWS region where our ECR and EKS resources will exist.
        AWS_REGION = 'ap-southeast-2'

        // Replace with your actual AWS account ID.
        AWS_ACCOUNT_ID = 'YOUR_AWS_ACCOUNT_ID'

        // Name of the AWS ECR repository.
        ECR_REPOSITORY = 'devops-demo-app'

        // Full ECR image repository address.
        ECR_REGISTRY = "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

        // Docker image name.
        IMAGE_NAME = 'devops-demo-app'

        // Docker image tag based on the Jenkins build number.
        IMAGE_TAG = "${BUILD_NUMBER}"

        // Name of your AWS EKS cluster.
        EKS_CLUSTER_NAME = 'YOUR_EKS_CLUSTER_NAME'

        // Jenkins credential ID for AWS access keys.
        AWS_CREDENTIALS = 'aws-credentials'

    }


    // --------------------------------------------------------
    // PIPELINE STAGES
    // --------------------------------------------------------

    stages {


        // ====================================================
        // STAGE 1: CHECKOUT
        // ====================================================

        stage('Checkout') {

            steps {

                // Display a message in the Jenkins console.
                echo 'Checking out source code from GitHub'

                // Download source code from the configured GitHub SCM.
                checkout scm

                // Display the checked-out branch.
                sh 'git branch --show-current'

            }
        }


        // ====================================================
        // STAGE 2: BUILD
        // ====================================================

        stage('Build') {

            steps {

                // Create an isolated Python environment.
                sh 'python3 -m venv .venv'

                // Upgrade pip inside the virtual environment.
                sh '.venv/bin/python -m pip install --upgrade pip'

                // Install all dependencies from requirements.txt.
                sh '.venv/bin/python -m pip install -r requirements.txt'

                // Compile Python files to check for syntax errors.
                sh '.venv/bin/python -m compileall -q app tests'

            }
        }


        // ====================================================
        // STAGE 3: TEST
        // ====================================================

        stage('Test') {

            steps {

                // Create the directory for Jenkins test reports.
                sh 'mkdir -p reports'

                // Run tests and generate JUnit and coverage reports.
                sh '''
                    .venv/bin/python -m pytest -v \
                    --junitxml=reports/pytest-results.xml \
                    --cov=app \
                    --cov-report=xml:coverage.xml
                '''

            }

            post {

                always {

                    // Archive JUnit test reports when available.
                    // We will configure pytest to generate this report.
                    junit allowEmptyResults: true,
                          testResults: 'reports/*.xml'

                }

            }
        }


        // ====================================================
        // STAGE 4: SONARQUBE CODE ANALYSIS
        // ====================================================

        stage('SonarQube Analysis') {

            steps {

                // Load the SonarQube server configuration
                // registered in Jenkins Global Tool Configuration.
                script {
                    withSonarQubeEnv('sonarqube-server') {

                        // Locate the SonarQube Scanner installation.
                        def scannerHome = tool 'sonar-scanner'

                        // Execute static code analysis.
                        sh """
                            ${scannerHome}/bin/sonar-scanner \
                            -Dsonar.projectKey=devops-demo-app \
                            -Dsonar.projectName=devops-demo-app \
                            -Dsonar.sources=app \
                            -Dsonar.tests=tests \
                            -Dsonar.python.version=3.13 \
                            -Dsonar.python.coverage.reportPaths=coverage.xml
                        """
                    }
                }

            }
        }


        // ====================================================
        // STAGE 5: QUALITY GATE
        // ====================================================

        stage('Quality Gate') {

            steps {

                // Wait for SonarQube to finish evaluating the code.
                timeout(time: 5, unit: 'MINUTES') {

                    // Stop the pipeline if the Quality Gate fails.
                    waitForQualityGate abortPipeline: true

                }

            }
        }


        // ====================================================
        // STAGE 6: DOCKER BUILD
        // ====================================================

        stage('Docker Build') {

            steps {

                // Build a Docker image from the Dockerfile.
                sh """
                    docker build \
                    --pull --no-cache \
                    -t ${IMAGE_NAME}:${IMAGE_TAG} \
                    -t ${IMAGE_NAME}:latest \
                    .
                """

                // Display the newly created Docker images.
                sh 'docker images'

            }
        }


        // ====================================================
        // STAGE 7: TRIVY SECURITY SCAN
        // ====================================================

        stage('Trivy Security Scan') {

            steps {

                // Scan the Docker image for vulnerabilities.
                // HIGH and CRITICAL vulnerabilities cause failure.
                sh """
                    trivy image \
                    --exit-code 1 \
                    --severity HIGH,CRITICAL \
                    --ignore-unfixed \
                    ${IMAGE_NAME}:${IMAGE_TAG}
                """

            }
        }


        // ====================================================
        // STAGE 8: PUSH IMAGE TO AWS ECR
        // ====================================================

        stage('Push to AWS ECR') {

            steps {

                // Load AWS credentials securely from Jenkins.
                withCredentials([usernamePassword(
                    credentialsId: "${AWS_CREDENTIALS}",
                    usernameVariable: 'AWS_ACCESS_KEY_ID',
                    passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                )]) {

                    // Authenticate Docker with AWS ECR.
                    sh """
                        aws ecr get-login-password \
                        --region ${AWS_REGION} |
                        docker login \
                        --username AWS \
                        --password-stdin ${ECR_REGISTRY}
                    """

                    // Tag the local Docker image for ECR.
                    sh """
                        docker tag \
                        ${IMAGE_NAME}:${IMAGE_TAG} \
                        ${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}
                    """

                    // Push the image to AWS ECR.
                    sh """
                        docker push \
                        ${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}
                    """

                }

            }
        }


        // ====================================================
        // STAGE 9: DEPLOY TO AWS EKS
        // ====================================================

        stage('Deploy to AWS EKS') {

            steps {

                // Retrieve AWS credentials securely.
                withCredentials([usernamePassword(
                    credentialsId: "${AWS_CREDENTIALS}",
                    usernameVariable: 'AWS_ACCESS_KEY_ID',
                    passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                )]) {

                    // Configure kubectl to communicate with EKS.
                    sh """
                        aws eks update-kubeconfig \
                        --region ${AWS_REGION} \
                        --name ${EKS_CLUSTER_NAME}
                    """

                    // Apply Kubernetes Deployment and Service manifests.
                    sh 'kubectl apply -f k8s/'

                    // Update the Deployment to use our new ECR image.
                    sh """
                        kubectl set image \
                        deployment/devops-demo-app \
                        devops-demo-app=${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}
                    """

                    // Wait for the Kubernetes Deployment to become ready.
                    sh """
                        kubectl rollout status \
                        deployment/devops-demo-app \
                        --timeout=180s
                    """

                }

            }
        }

    }


    // --------------------------------------------------------
    // POST-BUILD ACTIONS
    // --------------------------------------------------------

    post {

        // Executed when every pipeline stage succeeds.
        success {
            echo 'CI/CD Pipeline completed successfully!'
        }

        // Executed when a pipeline stage fails.
        failure {
            echo 'CI/CD Pipeline failed. Check the Jenkins console output.'
        }

        // Executed regardless of success or failure.
        always {
            echo 'Pipeline execution finished.'
        }

    }

}

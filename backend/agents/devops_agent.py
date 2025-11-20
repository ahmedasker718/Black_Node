"""
DevOpsAgent: Generates Dockerfiles, CI/CD pipelines, build/deployment configs.
Creates infrastructure-as-code, manages containerization and orchestration.
"""

from backend.agents.base_agent import BaseAgent


class DevOpsAgent(BaseAgent):
    """
    Responsible for infrastructure, deployment, and CI/CD pipeline generation.

    Capabilities:
    - Generate Dockerfile for containerization
    - Generate Docker Compose for multi-service orchestration
    - Generate CI/CD pipeline YAML (GitHub Actions, GitLab CI, Jenkins)
    - Generate Kubernetes manifests (Deployment, Service, ConfigMap, Secret)
    - Generate infrastructure-as-code (Terraform, CloudFormation)
    - Generate deployment scripts and rollback procedures
    - Suggest deployment strategies (blue-green, canary, rolling)
    """

    def __init__(self):
        super().__init__("devops_agent")
        self.supported_platforms = {
            "github_actions": "GitHub Actions",
            "gitlab_ci": "GitLab CI/CD",
            "jenkins": "Jenkins",
            "circleci": "CircleCI"
        }
        self.supported_cloud_providers = {
            "aws": "Amazon Web Services",
            "gcp": "Google Cloud Platform",
            "azure": "Microsoft Azure",
            "digitalocean": "DigitalOcean"
        }

    def generate_dockerfile(self, spec: dict, code_context: dict) -> dict:
        """
        Generate Dockerfile based on specification and code context.

        Args:
            spec (dict): Application specification (language, framework, dependencies)
            code_context (dict): Code context (language, main file, port, dependencies)

        Returns:
            dict: Generated Dockerfile with metadata
        """
        # Extract relevant details from the code context
        language = code_context.get("language", "python")
        main_file = code_context.get("main_file", "app.py")
        port = code_context.get("port", 8000)
        dependencies_file = code_context.get(
            "dependencies_file", "requirements.txt")

        # Validate the provided language and dependencies file
        if not code_context.get("language"):
            raise ValueError("Language must be specified in the code context.")
        if not code_context.get("dependencies_file"):
            raise ValueError(
                "Dependencies file must be specified in the code context.")

        # Generate the Dockerfile content
        dockerfile_content = self._build_dockerfile(
            language, main_file, port, dependencies_file)

        # Return the Dockerfile content along with metadata
        return {
            "dockerfile": dockerfile_content,
            "metadata": {
                "language": language,
                "base_image": self._get_base_image(language),
                "port_exposed": port,
                "size_estimate": "250MB",  # Placeholder value
                "build_time_estimate": "3-5 minutes"  # Placeholder value
            }
        }

    def _build_dockerfile(self, language: str, main_file: str, port: int, deps_file: str) -> str:
        """Build Dockerfile content based on language and configuration."""
        if language == "python":
            return f"""FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    git \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# Copy dependencies
COPY {deps_file} .

# Install Python dependencies
RUN pip install --no-cache-dir -r {deps_file}

# Copy application code
COPY . .

# Expose port
EXPOSE {port}

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD curl -f http://localhost:{port}/ || exit 1

# Run application
CMD ["python", "{main_file}"]
"""
        elif language == "nodejs":
            return f"""FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json .

# Install dependencies
RUN npm ci --only=production

# Copy application code
COPY . .

# Expose port
EXPOSE {port}

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD wget --quiet --tries=1 --spider http://localhost:{port}/ || exit 1

# Run application
CMD ["npm", "start"]
"""
        else:
            return f"FROM ubuntu:22.04\\nWORKDIR /app\\nEXPOSE {port}\\nCMD [\"./app\"]"

    def _get_base_image(self, language: str) -> str:
        """Get appropriate base image for language."""
        base_images = {
            "python": "python:3.10-slim",
            "nodejs": "node:18-alpine",
            "java": "openjdk:17-jdk-alpine",
            "dotnet": "mcr.microsoft.com/dotnet/sdk:6.0"
        }
        return base_images.get(language, "ubuntu:22.04")

    def generate_docker_compose(self, services: list) -> dict:
        """
        Generate Docker Compose configuration for multi-service orchestration.

        Args:
            services (list): List of services with configs
                [
                    {"name": "backend", "image": "blacknode-api", "port": 8000, "env": {...}},
                    {"name": "rabbitmq", "image": "rabbitmq:3.9-management", "port": 5672},
                    {"name": "neo4j", "image": "neo4j:5.0", "port": 7687}
                ]

        Returns:
            dict: Generated docker-compose.yml content and metadata
        """
        compose_content = self._build_docker_compose(services)

        return {
            "docker_compose": compose_content,
            "services": len(services),
            "network": "blacknode_network",
            "volumes": ["postgres_data", "neo4j_data", "rabbitmq_data"]
        }

    def _build_docker_compose(self, services: list) -> str:
        """Build docker-compose.yml content."""
        compose = "version: '3.9'\n\nservices:\n"

        for service in services:
            name = service.get("name", "service")
            image = service.get("image", "service:latest")
            port = service.get("port", 8000)
            env = service.get("env", {})

            compose += f"\n  {name}:\n"
            compose += f"    image: {image}\n"
            compose += f"    ports:\n      - \"{port}:{port}\"\n"

            if env:
                compose += f"    environment:\n"
                for key, value in env.items():
                    compose += f"      {key}: {value}\n"

            compose += f"    networks:\n      - blacknode_network\n"

        compose += "\nnetworks:\n  blacknode_network:\n    driver: bridge\n"
        return compose

    def generate_ci_pipeline(self, platform: str, spec: dict) -> dict:
        """
        Generate CI/CD pipeline configuration for specified platform.

        Args:
            platform (str): CI/CD platform (github_actions, gitlab_ci, jenkins, circleci)
            spec (dict): Specification with test/build/deploy steps

        Returns:
            dict: Generated pipeline configuration
        """
        if platform == "github_actions":
            pipeline_content = self._build_github_actions_workflow(spec)
            filename = ".github/workflows/ci-cd.yml"
        elif platform == "gitlab_ci":
            pipeline_content = self._build_gitlab_ci(spec)
            filename = ".gitlab-ci.yml"
        elif platform == "jenkins":
            pipeline_content = self._build_jenkinsfile(spec)
            filename = "Jenkinsfile"
        else:
            pipeline_content = "# CI/CD pipeline for " + platform
            filename = f"pipeline-{platform}.yml"

        return {
            "pipeline": pipeline_content,
            "filename": filename,
            "platform": platform,
            "stages": ["build", "test", "deploy"]
        }

    def _build_github_actions_workflow(self, spec: dict) -> str:
        """Build GitHub Actions workflow YAML."""
        return """name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r backend/requirements.txt
      - name: Run tests
        run: pytest backend/tests/
      - name: Build Docker image
        run: docker build -t blacknode:latest -f Dockerfile .
      - name: Push to registry
        run: echo "Push to registry step"

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to production
        run: echo "Deploy to production"
"""

    def _build_gitlab_ci(self, spec: dict) -> str:
        """Build GitLab CI/CD configuration."""
        return """stages:
  - build
  - test
  - deploy

build:
  stage: build
  image: python:3.10
  script:
    - pip install -r backend/requirements.txt
    - docker build -t blacknode:latest .

test:
  stage: test
  image: python:3.10
  script:
    - pip install -r backend/requirements.txt
    - pytest backend/tests/

deploy:
  stage: deploy
  image: docker:latest
  script:
    - docker pull blacknode:latest
    - echo "Deploying to production"
  only:
    - main
"""

    def _build_jenkinsfile(self, spec: dict) -> str:
        """Build Jenkinsfile for Jenkins CI/CD."""
        return """pipeline {
    agent any
    
    stages {
        stage('Build') {
            steps {
                sh 'pip install -r backend/requirements.txt'
                sh 'docker build -t blacknode:latest .'
            }
        }
        
        stage('Test') {
            steps {
                sh 'pytest backend/tests/'
            }
        }
        
        stage('Deploy') {
            when {
                branch 'main'
            }
            steps {
                sh 'docker push blacknode:latest'
                sh 'kubectl apply -f k8s/deployment.yaml'
            }
        }
    }
}
"""

    def generate_kubernetes_manifests(self, spec: dict) -> dict:
        """
        Generate Kubernetes manifests for container orchestration.

        Args:
            spec (dict): Application specification (replicas, resources, env)

        Returns:
            dict: Generated Kubernetes manifests
        """
        deployment = self._build_k8s_deployment(spec)
        service = self._build_k8s_service(spec)
        configmap = self._build_k8s_configmap(spec)

        return {
            "deployment": deployment,
            "service": service,
            "configmap": configmap,
            "namespace": "blacknode",
            "replicas": spec.get("replicas", 3)
        }

    def _build_k8s_deployment(self, spec: dict) -> str:
        """Build Kubernetes Deployment manifest."""
        return """apiVersion: apps/v1
kind: Deployment
metadata:
  name: blacknode-api
  namespace: blacknode
spec:
  replicas: 3
  selector:
    matchLabels:
      app: blacknode-api
  template:
    metadata:
      labels:
        app: blacknode-api
    spec:
      containers:
      - name: api
        image: blacknode:latest
        ports:
        - containerPort: 8000
        env:
        - name: RABBITMQ_HOST
          valueFrom:
            configMapKeyRef:
              name: blacknode-config
              key: rabbitmq_host
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
"""

    def _build_k8s_service(self, spec: dict) -> str:
        """Build Kubernetes Service manifest."""
        return """apiVersion: v1
kind: Service
metadata:
  name: blacknode-api-service
  namespace: blacknode
spec:
  selector:
    app: blacknode-api
  type: LoadBalancer
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
"""

    def _build_k8s_configmap(self, spec: dict) -> str:
        """Build Kubernetes ConfigMap manifest."""
        return """apiVersion: v1
kind: ConfigMap
metadata:
  name: blacknode-config
  namespace: blacknode
data:
  rabbitmq_host: "rabbitmq-service.blacknode.svc.cluster.local"
  neo4j_host: "neo4j-service.blacknode.svc.cluster.local"
  environment: "production"
"""

    def suggest_deployment_strategy(self, spec: dict) -> dict:
        """
        Suggest deployment strategy based on application characteristics.

        Args:
            spec (dict): Application specification

        Returns:
            dict: Recommended deployment strategies with tradeoffs
        """
        strategies = {
            "blue_green": {
                "name": "Blue-Green Deployment",
                "description": "Two identical environments, switch traffic after validation",
                "pros": ["Zero downtime", "Easy rollback", "Full validation before switching"],
                "cons": ["Double resource usage", "Complex state management"],
                "best_for": "Critical production APIs"
            },
            "canary": {
                "name": "Canary Deployment",
                "description": "Gradually shift traffic to new version",
                "pros": ["Risk mitigation", "Real user feedback", "Minimal resource overhead"],
                "cons": ["Slower rollout", "Complex monitoring"],
                "best_for": "High-traffic services, gradual feature rollouts"
            },
            "rolling": {
                "name": "Rolling Deployment",
                "description": "Update instances one at a time",
                "pros": ["Simple", "No extra resources", "Built-in k8s support"],
                "cons": ["Downtime risk", "Complex rollback"],
                "best_for": "Non-critical services, small deployments"
            }
        }

        # Recommend based on spec
        if spec.get("criticality") == "high":
            recommended = "blue_green"
        elif spec.get("traffic") == "high":
            recommended = "canary"
        else:
            recommended = "rolling"

        return {
            "recommended": recommended,
            "strategies": strategies,
            "rationale": f"Recommended '{strategies[recommended]['name']}' for this application"
        }

#!/usr/bin/env bash

set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

ENV_FILE="$PROJECT_ROOT/.env"

CONFIGMAP_FILE="$SCRIPT_DIR/taskflow-config.yaml"
MAIN_POD_FILE="$SCRIPT_DIR/taskflow-pod.yaml"
HOSTPATH_DIR="$SCRIPT_DIR/hostpath"

MINIKUBE_DRIVER="docker"
MINIKUBE_CPUS=4
MINIKUBE_MEMORY=4096

log() {
    echo
    echo "[$(date '+%H:%M:%S')] $1"
}

error_exit() {
    echo
    echo "[ERROR] $1" >&2
    exit 1
}

trap 'error_exit "Deployment failed at line $LINENO."' ERR

log "Checking required tools..."

for tool in docker kubectl minikube; do
    command -v "$tool" >/dev/null 2>&1 \
        || error_exit "$tool is not installed."
done

docker info >/dev/null 2>&1 \
    || error_exit "Docker Engine is not running."

log "Checking project configuration..."

for file in \
    "$ENV_FILE" \
    "$CONFIGMAP_FILE" \
    "$MAIN_POD_FILE" \
    "$HOSTPATH_DIR/writer-pod.yaml" \
    "$HOSTPATH_DIR/reader-pod.yaml"
do
    [[ -f "$file" ]] || error_exit "Required file not found: $file"
done

log "Loading database configuration..."

set -a
source "$ENV_FILE"
set +a

: "${POSTGRES_DB:?POSTGRES_DB is missing in .env}"
: "${POSTGRES_USER:?POSTGRES_USER is missing in .env}"
: "${POSTGRES_PASSWORD:?POSTGRES_PASSWORD is missing in .env}"

log "Checking Minikube cluster..."

if ! minikube status >/dev/null 2>&1; then
    log "Starting Minikube..."

    minikube start \
        --driver="$MINIKUBE_DRIVER" \
        --cpus="$MINIKUBE_CPUS" \
        --memory="$MINIKUBE_MEMORY"
else
    log "Minikube is already running."
fi

kubectl config use-context minikube >/dev/null

kubectl cluster-info >/dev/null \
    || error_exit "Kubernetes API is unavailable."

log "Checking Docker images..."

IMAGES=(
    "taskflow-api:1.0.0"
    "taskflow-frontend:1.0.0"
    "postgres:16-alpine"
    "busybox:1.36"
)

for image in "${IMAGES[@]}"; do
    docker image inspect "$image" >/dev/null 2>&1 \
        || error_exit "Docker image not found: $image"
done

log "Loading application images into Minikube..."

for image in "${IMAGES[@]}"; do
    minikube image load "$image"
done

log "Creating or updating database Secret..."

kubectl create secret generic taskflow-db-secret \
    --from-literal="POSTGRES_DB=$POSTGRES_DB" \
    --from-literal="POSTGRES_USER=$POSTGRES_USER" \
    --from-literal="POSTGRES_PASSWORD=$POSTGRES_PASSWORD" \
    --dry-run=client -o yaml | kubectl apply -f -

unset POSTGRES_PASSWORD

log "Applying Nginx ConfigMap..."

kubectl apply -f "$CONFIGMAP_FILE"

log "Deploying TaskFlow multi-container Pod..."

kubectl apply -f "$MAIN_POD_FILE"

log "Deploying hostPath writer and reader Pods..."

kubectl apply -f "$HOSTPATH_DIR/"

log "Waiting for TaskFlow Pod..."

kubectl wait \
    --for=condition=Ready \
    pod/taskflow-pod \
    --timeout=240s

log "Waiting for hostPath Pods..."

kubectl wait \
    --for=condition=Ready \
    pod/hostpath-writer \
    pod/hostpath-reader \
    --timeout=120s

log "Deployment completed successfully!"

echo
echo "===== KUBERNETES NODES ====="
kubectl get nodes -o wide

echo
echo "===== DEPLOYED PODS ====="
kubectl get pods -o wide

echo
echo "===== TASKFLOW CONTAINERS ====="
kubectl get pod taskflow-pod \
    -o jsonpath='{range .status.containerStatuses[*]}{.name}{"\t"}{.ready}{"\n"}{end}'

echo
echo "===== DATABASE SECRET ====="
kubectl get secret taskflow-db-secret

echo
echo "===== CONFIGMAP ====="
kubectl get configmap taskflow-nginx-config

echo
echo "TaskFlow Kubernetes deployment is ready."

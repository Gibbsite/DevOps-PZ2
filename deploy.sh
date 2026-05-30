#!/bin/bash

# Перелік маніфестів
MANIFESTS=(
    "k8s/03-db.yaml"
    "k8s/04-api-deployment.yaml"
    "k8s/05-logger-deployment.yaml"
)

if [ "$1" == "--run" ] || [ "$1" == "-r" ]; then
    echo "=== Запуск компонентів ==="
    for file in "${MANIFESTS[@]}"; do
        kubectl apply -f "$file"
    done
    kubectl get pods
elif [ "$1" == "--delete" ] || [ "$1" == "-d" ]; then
    echo "=== Очищення середовища ==="
    for file in "${MANIFESTS[@]}"; do
        kubectl delete -f "$file"
    done
else
    echo "Використання: $0 [--run | -r] [--delete | -d]"
fi
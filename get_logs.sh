#!/bin/bash

DB_DEPLOYMENT="deployment/postgres-deployment"
DB_USER="admin"
DB_NAME="cyberdb"

if [ "$1" == "--clear" ] || [ "$1" == "-c" ]; then
    echo "=== Очищення таблиці логів ==="
    kubectl exec -it $DB_DEPLOYMENT -- psql -U $DB_USER -d $DB_NAME -c "TRUNCATE TABLE security_logs;"
    echo "Логи успішно видалено."
elif [ "$1" == "--see" ] || [ "$1" == "-s" ]; then
    echo "=== Всі записи з БД ==="
    kubectl exec -it $DB_DEPLOYMENT -- psql -U $DB_USER -d $DB_NAME -c "SELECT * FROM security_logs ORDER BY timestamp ASC;"
else
    echo "Використання: $0 [--clear | -c] [--see | -s]"
fi
#!/bin/bash
# ============================================================
#  Login Server entrypoint
#  Запуск в foreground (без & — чтобы Docker видел процесс)
#  При exit code 2 — перезапуск (как в оригинальном loop.sh)
# ============================================================

set -e

mkdir -p /app/log

echo "[LoginServer] Starting L2RT Login Server..."
echo "[LoginServer] Config dir: /app/config"
echo "[LoginServer] Classpath: /libs/*:/app/l2jserver.jar"

while true; do
    # Ротация логов (как в оригинальном LoginServer_loop.sh)
    [ -f /app/log/java0.log.0 ] && mv /app/log/java0.log.0 "/app/log/$(date +%Y-%m-%d_%H-%M-%S)_java.log"
    [ -f /app/log/stdout.log  ] && mv /app/log/stdout.log  "/app/log/$(date +%Y-%m-%d_%H-%M-%S)_stdout.log"

    # Запуск — параметры точно как в оригинальном LoginServer_loop.sh
    java \
        -Dfile.encoding=UTF-8 \
        -Xmx128m \
        -cp "/libs/*:/app/l2jserver.jar" \
        ru.rt.loginserver.L2LoginServer \
        2>&1 | tee /app/log/stdout.log

    EXIT_CODE=${PIPESTATUS[0]}

    # Exit code 2 = reboot request, остальное = штатная остановка
    if [ "$EXIT_CODE" -ne 2 ]; then
        echo "[LoginServer] Exited with code $EXIT_CODE. Stopping container."
        break
    fi

    echo "[LoginServer] Reboot requested (exit 2). Restarting in 10s..."
    sleep 10
done

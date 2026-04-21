#!/bin/bash
# ============================================================
#  Game Server entrypoint
#  Параметры JVM точно как в оригинальном GameServer_loop.sh
# ============================================================

set -e

mkdir -p /app/log

echo "[GameServer] Starting L2RT Game Server..."
echo "[GameServer] Config dir: /app/config"
echo "[GameServer] Data dir:   /app/data"

while true; do
    [ -f /app/log/java0.log.0 ] && mv /app/log/java0.log.0 "/app/log/$(date +%Y-%m-%d_%H-%M-%S)_java.log"
    [ -f /app/log/stdout.log  ] && mv /app/log/stdout.log  "/app/log/$(date +%Y-%m-%d_%H-%M-%S)_stdout.log"

    # Параметры точно как в оригинальном GameServer_loop.sh
    #java \
    #    -Dfile.encoding=UTF-8 \
    #    -Djava.util.logging.manager=ru.rt.util.L2LogManager \
    #    -Xms1024m \
    #    -Xmx1024m \
    #    -cp "/libs/*:/app/l2jserver.jar" \
    #    ru.rt.gameserver.GameServer \
    #    2>&1 | tee /app/log/stdout.log
	
	java \
		-Dfile.encoding=UTF-8 \
		-Djava.util.logging.manager=ru.rt.util.L2LogManager \
		-Xms1024m \
		-Xmx1024m \
		-Djava.compiler=NONE \
		-cp "/libs/*:/app/l2jserver.jar" \
		ru.rt.gameserver.GameServer \
		2>&1 | tee /app/log/stdout.log

    EXIT_CODE=${PIPESTATUS[0]}

    if [ "$EXIT_CODE" -ne 2 ]; then
        echo "[GameServer] Exited with code $EXIT_CODE. Stopping container."
        break
    fi

    echo "[GameServer] Reboot requested (exit 2). Restarting in 10s..."
    sleep 10
done
# ============================================================
#  Dockerfile — La2 Login Server (L2RT)
#  Расположение: loginserver/Dockerfile
#  Build context: корень проекта (docker/)
#
#  Оригинальный запуск:
#    java -Dfile.encoding=UTF-8 -Xmx128m \
#         -cp ./../libs/*:l2jserver.jar \
#         ru.rt.loginserver.L2LoginServer
# ============================================================

FROM eclipse-temurin:8-jre-jammy

# Утилиты для healthcheck (ss из iproute2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── Структура каталогов ──────────────────────────────────────
# Ожидаемая раскладка в папке loginserver/ на хосте:
#
#   loginserver/
#   ├── Dockerfile
#   ├── server/          ← содержимое C:\Games\La2offline 4\server\login\
#   │   ├── l2jserver.jar
#   │   ├── LoginServer_loop.sh
#   │   ├── startLoginServer.sh
#   │   └── config/          (монтируется как volume — не копируем)
#   └── libs/            ← содержимое C:\Games\La2offline 4\server\libs\
#       └── *.jar
#
# Копируем JAR и libs (config монтируется снаружи через volume)
COPY loginserver/server/l2jserver.jar /app/l2jserver.jar
COPY loginserver/log.cfg /app/log.cfg
COPY libs/ /libs/

# Создаём директорию для логов
RUN mkdir -p /app/log /app/config

# ── Стартовый скрипт ────────────────────────────────────────
# Не используем оригинальный loop-скрипт (он запускает фоном &).
# Запускаем JVM напрямую в foreground — так Docker видит процесс.
COPY loginserver/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Порты
EXPOSE 2106
EXPOSE 9014

HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=8 \
  CMD ss -tlnp | grep ':2106' || exit 1

ENTRYPOINT ["/entrypoint.sh"]

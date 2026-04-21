# ============================================================
#  Dockerfile — La2 Game Server (L2RT)
#  Расположение: gameserver/Dockerfile
#  Build context: корень проекта (docker/)
#
#  Оригинальный запуск:
#    java -Dfile.encoding=UTF-8 \
#         -Djava.util.logging.manager=ru.rt.util.L2LogManager \
#         -Xms1024m -Xmx1024m \
#         -cp ./../libs/*:l2jserver.jar \
#         ru.rt.gameserver.GameServer
# ============================================================

FROM la2_java7:latest

RUN apt-get update && apt-get install -y --no-install-recommends \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── Структура каталогов ──────────────────────────────────────
# Ожидаемая раскладка на хосте:
#
#   gameserver/
#   ├── Dockerfile
#   ├── server/          ← содержимое C:\Games\La2offline 4\server\game\
#   │   ├── l2jserver.jar
#   │   └── config/     (монтируется как volume)
#   └── (data/ монтируется как volume)
#
#   libs/                ← содержимое C:\Games\La2offline 4\server\libs\
#
COPY gameserver/server/l2jserver.jar /app/l2jserver.jar
COPY gameserver/log.cfg /app/log.cfg
COPY libs/ /libs/

RUN mkdir -p /app/log /app/config /app/data

COPY gameserver/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Порт для клиентов
EXPOSE 7777

HEALTHCHECK --interval=20s --timeout=5s --start-period=90s --retries=5 \
  CMD ss -tlnp | grep ':7777' || exit 1

ENTRYPOINT ["/entrypoint.sh"]
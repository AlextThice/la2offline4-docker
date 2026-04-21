# 🐉 Lineage 2 Server 4 (La2Offline 4/L2RT) — Docker Setup

🌐 **Язык:** [English](README.md) | Русский

---

## Структура проекта

```
docker/
│
├── docker-compose.yml
│
├── java/                            ← базовый образ Java 7 (Zulu JDK)
│   └── Dockerfile
│
├── libs/                            ← общие JAR библиотеки обоих серверов
│   └── *.jar
│
├── loginserver/
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── config/                      ← конфиги login сервера
│   │   ├── loginserver.properties
│   │   └── *.properties
│   ├── logs/
│   └── server/
│       └── l2jserver.jar
│
├── gameserver/
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── config/                      ← конфиги game сервера
│   │   ├── server.properties
│   │   ├── hexid.txt
│   │   └── *.properties
│   ├── logs/
│   ├── data/                        ← xml, скрипты, NPC данные
│   └── server/
│       └── l2jserver.jar
│
├── adminpanel/
│   └── app.py                       ← веб-панель смены паролей
│
├── mysql/
│   └── data/                        ← файлы БД на локальном диске
│
└── initdb/
    └── la2rt_dump.sql               ← дамп БД для первого запуска
```

---

## Описание сервисов

| Сервис | Образ | Порты | Назначение |
|---|---|---|---|
| `mysql` | `mysql:5.7` | `3306` | База данных. Хранит аккаунты, персонажей, игровые данные. Данные хранятся на локальном диске в `mysql/data/`. При первом запуске автоматически импортирует дамп из папки `initdb/` |
| `loginserver` | `la2_java7` | `2106`, `9014` | Сервер авторизации. Принимает подключения клиентов на порту `2106`, регистрирует GameServer на порту `9014`. Стартует после готовности MySQL |
| `gameserver` | `la2_java7` | `7777` | Игровой сервер. Принимает клиентов на порту `7777` после успешной авторизации на LoginServer. Стартует после готовности MySQL и LoginServer |
| `adminpanel` | `python:3.11-slim` | `8080` | Веб-панель управления аккаунтами. Доступна по адресу `http://[IP]:8080`. Позволяет менять пароли аккаунтов. Пароль хранится как SHA1 в Base64 |

---

## Шаг 1 — Сборка базового образа Java 7

Серверы написаны под Java 1.6. Для корректной компиляции скриптов (AI, квесты, admin-команды) используется **Zulu JDK 7** — совместим с кодом под Java 1.6.

> ⚠️ Этот шаг выполняется **один раз** перед первым запуском. Образ сохраняется локально в Docker.

Перейти в папку `la2docker/` и выполнить:
```cmd
docker build -t la2_java7:latest ./java/
```

Проверь что образ собрался:
```cmd
docker images | findstr la2_java7
```

Должна появиться строка с образом `la2_java7`.

---

## Шаг 2 — Настройка IP адресов

IP адрес нужно прописать в **двух файлах конфигов**. Это адрес машины в локальной сети — его получают клиенты для подключения.

Узнай свой IP:
```cmd
ipconfig | findstr "IPv4"
```

### `gameserver/config/server.properties`

```properties
# IP который получат клиенты для подключения к игровому серверу
ExternalHostname = 192.168.1.99   ← замени на свой IP

# IP для клиентов из локальной сети (тот же)
InternalHostname = 192.168.1.99   ← замени на свой IP

# Адрес LoginServer внутри Docker — не менять!
LoginHost = loginserver
```

### `loginserver/config/loginserver.properties`

```properties
# IP который получат клиенты для подключения к login серверу
ExternalHostname = 192.168.1.99   ← замени на свой IP

# IP для клиентов из локальной сети (тот же)
InternalHostname = 192.168.1.99   ← замени на свой IP
```

> 💡 Если `ExternalHostname` указан неверно — клиент подключится к LoginServer, получит неправильный адрес и не сможет войти в игру.

---

## Шаг 3 — Настройка пароля MySQL (опционально)

По умолчанию MySQL запускается с **пустым паролем root** — как в оригинальной установке.

Если хочешь установить пароль — измени в **трёх местах**:

### 1. `docker-compose.yml` — секция `mysql`:
```yaml
environment:
  MYSQL_ROOT_PASSWORD: "новый_пароль"
  MYSQL_ALLOW_EMPTY_PASSWORD: "no"
```

### 2. `gameserver/config/server.properties`:
```properties
Password = новый_пароль
```

### 3. `loginserver/config/loginserver.properties`:
```properties
Password = новый_пароль
```

> ⚠️ Все три места должны содержать одинаковый пароль, иначе серверы не смогут подключиться к БД.

---
## Шаг 4 — Первый запуск
Перейти в папку `gameserver/` и извлечь архив data.zip в корень папки gameserver

## Шаг 5 — Первый запуск

Перейти в папку `la2docker/` и выполнить:
```cmd
docker compose up --build -d
```

### Порядок запуска сервисов:
1. **mysql** — инициализация и импорт дампа (~30-60 сек)
2. **loginserver** — стартует автоматически после готовности MySQL
3. **gameserver** — стартует автоматически после готовности MySQL и LoginServer (сервис запускается очень долго)
4. **adminpanel** — стартует автоматически после готовности MySQL

Следи за статусом:
```cmd
:: Статус всех контейнеров
docker compose ps

:: Логи в реальном времени
docker compose logs -f

:: Логи отдельного сервиса
docker compose logs -f gameserver
```

Сервер готов когда в логах gameserver появится:
```
Registered on login as Server 1
```

---

## Управление

```cmd
:: Остановить все сервисы
docker compose down

:: Перезапустить один сервис
docker compose restart gameserver

:: Посмотреть логи Java (внутри контейнера)
docker exec la2_game cat /app/log/stdout.log

:: Войти в контейнер для отладки
docker exec -it la2_game bash
docker exec -it la2_login bash

:: Подключиться к MySQL
docker exec -it la2_mysql mysql -u root l2rt
```

---

## Открыть порты в брандмауэре Windows

```powershell
# Запусти PowerShell от имени администратора
netsh advfirewall firewall add rule name="L2 LoginServer" dir=in action=allow protocol=TCP localport=2106
netsh advfirewall firewall add rule name="L2 GameServer"  dir=in action=allow protocol=TCP localport=7777
netsh advfirewall firewall add rule name="L2 Admin Panel" dir=in action=allow protocol=TCP localport=8080
```

---

## Сводка портов

| Сервис | Порт | Кто подключается |
|---|---|---|
| MySQL | `3306` | Только внутренние сервисы Docker |
| LoginServer | `2106` | Клиенты Lineage 2 |
| LoginServer | `9014` | GameServer (внутри Docker) |
| GameServer | `7777` | Клиенты Lineage 2 |
| Admin Panel | `8080` | Браузер — `http://192.168.1.99:8080` |

---

## Частые проблемы

| Проблема | Причина | Решение |
|---|---|---|
| Клиент не заходит в игру | Неверный `ExternalHostname` | Проверь IP в `server.properties` и `loginserver.properties` |
| `//admin` не работает | Скрипты скомпилировались с ошибками | Убедись что используется образ `la2_java7`, не Java 8+ |
| GameServer не регистрируется на Login | Неверный `LoginHost` | Должно быть `LoginHost = loginserver` (имя сервиса Docker) |
| MySQL не стартует | Папка `mysql/data/` не пустая или повреждена | Очисти папку и запусти заново — дамп применится снова |
| Серверы падают сразу | Неверный пароль к БД | Проверь `Password =` в `.properties` файлах |
| `.sh` скрипт не запускается | CRLF окончания строк (Windows) | Открой в Notepad++ → Edit → EOL → Unix (LF) → Save |

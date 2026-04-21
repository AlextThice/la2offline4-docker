# 🐉 Lineage 2 Server (La2Offline 4/L2RT) — Docker Setup

🌐 **Language:** English | [Русский](README.ru.md)

---

## Project Structure

```
docker/
│
├── docker-compose.yml
│
├── java/                            ← Java 7 base image (Zulu JDK)
│   └── Dockerfile
│
├── libs/                            ← shared JAR libraries for both servers
│   └── *.jar
│
├── loginserver/
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── config/                      ← login server config files
│   │   ├── loginserver.properties
│   │   └── *.properties
│   ├── logs/
│   └── server/
│       └── l2jserver.jar
│
├── gameserver/
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── config/                      ← game server config files
│   │   ├── server.properties
│   │   ├── hexid.txt
│   │   └── *.properties
│   ├── logs/
│   ├── data/                        ← xml, scripts, NPC data
│   └── server/
│       └── l2jserver.jar
│
├── adminpanel/
│   └── app.py                       ← web panel for password management
│
├── mysql/
│   └── data/                        ← database files stored on local disk
│
└── initdb/
    └── la2rt_dump.sql               ← DB dump applied on first launch
```

---

## Services Overview

| Service | Image | Ports | Description |
|---|---|---|---|
| `mysql` | `mysql:5.7` | `3306` | Database. Stores accounts, characters, and game data. Data is persisted on the local disk in `mysql/data/`. On first launch, automatically imports the dump from the `initdb/` folder |
| `loginserver` | `la2_java7` | `2106`, `9014` | Authorization server. Accepts client connections on port `2106`, registers the GameServer on port `9014`. Starts after MySQL is healthy |
| `gameserver` | `la2_java7` | `7777` | Game server. Accepts clients on port `7777` after successful authorization via LoginServer. Starts after MySQL and LoginServer are healthy |
| `adminpanel` | `python:3.11-slim` | `8080` | Account management web panel. Available at `http://[IP]:8080`. Allows changing account passwords. Passwords are stored as SHA1 encoded in Base64 |

---

## Step 1 — Build the Java 7 Base Image

The servers are written for Java 1.6. To correctly compile scripts (AI, quests, admin commands), **Zulu JDK 7** is used — it is fully compatible with Java 1.6 code.

> ⚠️ This step is performed **once** before the first launch. The image is saved locally in Docker.

Navigate to the `la2docker/` folder and run:
```cmd
docker build -t la2_java7:latest ./java/
```

Verify the image was built successfully:
```cmd
docker images | findstr la2_java7
```

You should see a line with the `la2_java7` image.

---

## Step 2 — Configure IP Addresses

The IP address must be set in **two config files**. This is the host machine's address on the local network — clients use it to connect.

Find your IP:
```cmd
ipconfig | findstr "IPv4"
```

### `gameserver/config/server.properties`

```properties
# IP address sent to clients for connecting to the game server
ExternalHostname = 192.168.1.99   ← replace with your IP

# IP for clients on the same local network (same value)
InternalHostname = 192.168.1.99   ← replace with your IP

# LoginServer address inside Docker — do not change!
LoginHost = loginserver
```

### `loginserver/config/loginserver.properties`

```properties
# IP address sent to clients for connecting to the login server
ExternalHostname = 192.168.1.99   ← replace with your IP

# IP for clients on the same local network (same value)
InternalHostname = 192.168.1.99   ← replace with your IP
```

> 💡 If `ExternalHostname` is incorrect — clients will connect to LoginServer but receive a wrong address and won't be able to enter the game.

---

## Step 3 — Configure MySQL Password (optional)

By default, MySQL starts with an **empty root password** — matching the original installation.

If you want to set a password, change it in **three places**:

### 1. `docker-compose.yml` — `mysql` section:
```yaml
environment:
  MYSQL_ROOT_PASSWORD: "your_new_password"
  MYSQL_ALLOW_EMPTY_PASSWORD: "no"
```

### 2. `gameserver/config/server.properties`:
```properties
Password = your_new_password
```

### 3. `loginserver/config/loginserver.properties`:
```properties
Password = your_new_password
```

> ⚠️ All three values must be identical, otherwise the servers will fail to connect to the database.

---

## Step 4 — Extract data zip
Navigate to the `gameserver/` folder and extract data.zip to root gameserver folder

## Step 5 — First Launch

Navigate to the `la2docker/` folder and run:
```cmd
docker compose up --build -d
```

### Service startup order:
1. **mysql** — initialization and dump import (~30–60 sec)
2. **loginserver** — starts automatically after MySQL is healthy
3. **gameserver** — starts automatically after MySQL and LoginServer are healthy (very long)
4. **adminpanel** — starts automatically after MySQL is healthy

Monitor the status:
```cmd
:: Status of all containers
docker compose ps

:: Live logs from all services
docker compose logs -f

:: Logs from a specific service
docker compose logs -f gameserver
```

The server is ready when the following line appears in gameserver logs:
```
Registered on login as Server 1
```

---

## Management

```cmd
:: Stop all services
docker compose down

:: Restart a single service
docker compose restart gameserver

:: View Java logs (inside the container)
docker exec la2_game cat /app/log/stdout.log

:: Open a shell inside a container
docker exec -it la2_game bash
docker exec -it la2_login bash

:: Connect to MySQL
docker exec -it la2_mysql mysql -u root l2rt
```

---

## Open Firewall Ports on Windows

```powershell
# Run PowerShell as Administrator
netsh advfirewall firewall add rule name="L2 LoginServer" dir=in action=allow protocol=TCP localport=2106
netsh advfirewall firewall add rule name="L2 GameServer"  dir=in action=allow protocol=TCP localport=7777
netsh advfirewall firewall add rule name="L2 Admin Panel" dir=in action=allow protocol=TCP localport=8080
```

---

## Port Reference

| Service | Port | Used by |
|---|---|---|
| MySQL | `3306` | Internal Docker services only |
| LoginServer | `2106` | Lineage 2 clients |
| LoginServer | `9014` | GameServer (inside Docker) |
| GameServer | `7777` | Lineage 2 clients |
| Admin Panel | `8080` | Browser — `http://192.168.1.99:8080` |

---

## Troubleshooting

| Problem | Cause | Solution |
|---|---|---|
| Client cannot enter the game | Wrong `ExternalHostname` | Check IP in `server.properties` and `loginserver.properties` |
| `//admin` command not working | Scripts failed to compile | Make sure `la2_java7` image is used, not Java 8+ |
| GameServer not registering on Login | Wrong `LoginHost` | Must be `LoginHost = loginserver` (Docker service name) |
| MySQL fails to start | `mysql/data/` folder is not empty or corrupted | Clear the folder and restart — the dump will be re-applied |
| Servers crash immediately | Wrong database password | Check `Password =` in both `.properties` files |
| `.sh` script fails to run | CRLF line endings (Windows) | Open in Notepad++ → Edit → EOL → Unix (LF) → Save |

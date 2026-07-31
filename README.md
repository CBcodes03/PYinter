# PYinter 🐍⚡  
**Online Python Interpreter at Scale**

PYinter is a scalable, secure **online Python code execution platform** built using modern backend and DevOps technologies.  
It allows multiple users to execute Python code concurrently while ensuring isolation, performance, and reliability.

---

## 🚀 Features

- 🔹 Execute Python code online in real-time
- 🔹 Supports **up to 100,000 concurrent requests**
- 🔹 Secure sandboxed execution using Docker containers
- 🔹 Asynchronous task processing for high scalability
- 🔹 Low-latency execution with caching and async APIs
- 🔹 Designed for high availability and fault tolerance

---

## 🛠️ Tech Stack

- **Backend:** FastAPI (Async Python APIs)
- **Containerization:** Docker
- **Message Queue:** RabbitMQ
- **Caching / State Management:** Redis
- **Execution Engine:** Isolated Docker containers
- **API Protocol:** REST

---

## 🧩 Architecture Overview

1. Client submits Python code via REST API
2. FastAPI receives and validates the request
3. Code execution task is queued using RabbitMQ
4. Worker containers pick up tasks asynchronously
5. Python code runs in an isolated Docker environment
6. Execution results are cached/stored in Redis
7. Output is returned to the client

> This architecture enables horizontal scaling and safe execution under heavy load.

---

## 📦 Installation & Setup

### Prerequisites
- Docker
- Python 3.9+
- RabbitMQ
- Redis

### ⛴️ Run Redis and RabbitMQ via docker
```bash
#redis 
docker run -d --name redis-container -p 6379:6379 redis
#RabbitMQ
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

### 🧬🧬 Clone the repository
```bash
git clone https://github.com/CBcodes03/pyinter.git
cd pyinter
python3 runner.py 

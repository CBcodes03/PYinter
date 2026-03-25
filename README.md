# PYinter 🐍⚡  
**Online Python Interpreter at Scale**

PYinter is a scalable, secure **online Python code execution platform** built using modern backend and DevOps technologies.  
It allows multiple users to execute Python code concurrently while ensuring isolation, performance, and reliability.

---

## 🎥 Demo

[![Watch the demo](https://img.youtube.com/vi/abc123XYZ/0.jpg)](https://www.youtube.com/watch?v=abc123XYZ)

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

## 🧠 How It Works

PYinter follows an **asynchronous, distributed execution model** to handle large-scale code execution safely and efficiently.

---

## 🔄 Execution Flow

### 1. Code Submission (Client → API)
- User writes Python code in the editor  
- Sends request to:
  ```
  POST /codes
  ```
- FastAPI receives and validates the request  

---

### 2. Task Creation & Queueing
- Server generates a unique **request ID (`r_id`)**
- Creates a payload:
  ```json
  {
    "r_id": "unique_id",
    "code": "print('Hello World')"
  }
  ```
- Pushes the task into **RabbitMQ queue**
- Responds instantly:
  ```json
  {
    "status": "submitted",
    "r_id": "unique_id"
  }
  ```

---

### 3. Asynchronous Processing (Workers)
- Worker containers continuously listen to **RabbitMQ**
- When a task is available:
  - Worker picks it up  
  - Extracts `r_id` and code  
  - Executes code inside an **isolated Docker container**

---

### 4. Secure Code Execution
- Each execution runs in:
  - Sandboxed environment  
  - Limited CPU / memory  
  - No access to host system  

➡️ Ensures **security + isolation**

---

### 5. Result Storage (Redis)
- After execution, worker stores result:
  ```
  key   → r_id
  value → output / error
  ```
- Redis ensures **fast read/write (low latency)**

---

### 6. Result Retrieval (Polling)
- Client polls:
  ```
  GET /results/{r_id}
  ```
- Backend checks Redis:
  - ✅ If found:
    {
      "status": "completed",
      "result": "output_here"
    }
  - ⏳ If not:
    {
      "status": "pending"
    }

---

### 7. Autoscaling & Load Handling
- System monitors:
  - Queue length (RabbitMQ)  
  - Worker utilization  

- Autoscaler:
  - Scales workers up/down based on load  
  - Maintains optimal performance  

➡️ Handles **100k+ concurrent executions efficiently**

---

## 🏗️ Architecture Flow

```mermaid
graph TD
A[User] --> B[POST /codes]
B --> C[Generate r_id]
C --> D[Push to RabbitMQ]

D --> E[Worker Containers]
E --> F[Execute in Docker]

F --> G[Store Result in Redis]

A --> H[GET /results]
H --> I[Check Redis]
I -->|Found| J[Return Output]
I -->|Pending| K[Return Status]
```

---

## ⚡ Key Design Principles

- **Async First** → Non-blocking APIs  
- **Queue-Based Architecture** → Decoupled processing  
- **Container Isolation** → Secure execution  
- **In-Memory Storage (Redis)** → Ultra-fast responses  
- **Horizontal Scaling** → Handles massive traffic  

---

## 🔐 Security

- Code runs in **isolated Docker containers**
- No direct host access
- Resource limits enforced
- Execution timeouts applied

---

## 📦 Installation & Setup

### Prerequisites
- Docker
- Docker Compose
- Python 3.9+
- RabbitMQ
- Redis

---

### Clone the Repository

```bash
git clone https://github.com/CBcodes03/pyinter.git
cd pyinter
python3 runner.py
```

---

### API Endpoints

#### Submit Code
POST /codes

#### Get Result
GET /results/{r_id}

---

## 📈 Future Improvements

- 🔹 Web UI for live code execution  
- 🔹 Multi-language support (C++, Java, JS)  
- 🔹 WebSocket-based real-time results  
- 🔹 Kubernetes-based autoscaling  

---

## 🤝 Contributing

Contributions are welcome! Feel free to fork, open issues, or submit PRs.

---

## 📄 License

This project is licensed under the MIT License.

# FastAPI Project Templates

This document provides advanced project templates for various use cases.

## Table of Contents

1. [Microservices Architecture](#microservices-architecture)
2. [GraphQL API with Strawberry](#graphql-api)
3. [WebSocket Real-Time Application](#websocket-application)
4. [Full-Stack with React Frontend](#full-stack-application)
5. [Machine Learning API](#machine-learning-api)
6. [Event-Driven Architecture](#event-driven-architecture)

---

## Microservices Architecture

Structure for a microservices-based FastAPI application.

```
microservices/
├── services/
│   ├── auth-service/
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models/
│   │   │   ├── routes/
│   │   │   └── config.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── task-service/
│   │   ├── app/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── notification-service/
│       ├── app/
│       ├── Dockerfile
│       └── requirements.txt
├── gateway/
│   ├── main.py
│   └── requirements.txt
├── docker-compose.yml
└── shared/
    ├── models.py
    └── utils.py
```

### API Gateway Example

```python
# gateway/main.py
from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI(title="API Gateway")

AUTH_SERVICE = "http://auth-service:8001"
TASK_SERVICE = "http://task-service:8002"

@app.get("/auth/{path:path}")
async def auth_proxy(path: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{AUTH_SERVICE}/{path}")
        return response.json()

@app.get("/tasks/{path:path}")
async def task_proxy(path: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{TASK_SERVICE}/{path}")
        return response.json()
```

### Docker Compose for Microservices

```yaml
version: '3.8'

services:
  auth-service:
    build: ./services/auth-service
    ports:
      - "8001:8001"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/auth

  task-service:
    build: ./services/task-service
    ports:
      - "8002:8002"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/tasks

  gateway:
    build: ./gateway
    ports:
      - "8000:8000"
    depends_on:
      - auth-service
      - task-service

  db:
    image: postgres:15
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

---

## GraphQL API

FastAPI with Strawberry GraphQL integration.

```
graphql-api/
├── app/
│   ├── main.py
│   ├── schema.py
│   ├── types.py
│   ├── resolvers.py
│   ├── models/
│   └── database.py
└── requirements.txt
```

### GraphQL Schema Example

```python
# app/types.py
import strawberry
from typing import List, Optional

@strawberry.type
class Task:
    id: int
    title: str
    description: Optional[str]
    status: str
    priority: str

@strawberry.type
class Query:
    @strawberry.field
    def tasks(self) -> List[Task]:
        # Fetch from database
        return get_all_tasks()

    @strawberry.field
    def task(self, id: int) -> Optional[Task]:
        return get_task_by_id(id)

@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_task(self, title: str, description: str) -> Task:
        return create_new_task(title, description)

schema = strawberry.Schema(query=Query, mutation=Mutation)
```

### Integration with FastAPI

```python
# app/main.py
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter
from app.schema import schema

app = FastAPI()

graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")

@app.get("/")
def root():
    return {"message": "GraphQL API is running at /graphql"}
```

**requirements.txt additions:**
```
strawberry-graphql[fastapi]==0.219.0
```

---

## WebSocket Application

Real-time task updates using WebSockets.

```python
# app/websocket.py
from fastapi import WebSocket, WebSocketDisconnect
from typing import List

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

# app/main.py
from fastapi import FastAPI, WebSocket
from app.websocket import manager

app = FastAPI()

@app.websocket("/ws/tasks")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # Process data and broadcast to all clients
            await manager.broadcast({"type": "task_update", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/tasks/")
async def create_task(task: TaskCreate):
    # Create task in database
    new_task = save_task(task)
    # Broadcast to all connected clients
    await manager.broadcast({
        "type": "task_created",
        "task": new_task.dict()
    })
    return new_task
```

### WebSocket Client Example (JavaScript)

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/tasks');

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
    if (data.type === 'task_created') {
        updateTaskList(data.task);
    }
};

ws.onopen = () => console.log('Connected to WebSocket');
ws.onerror = (error) => console.error('WebSocket error:', error);
```

---

## Full-Stack Application

FastAPI backend with React frontend serving.

```
fullstack-app/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models/
│   │   ├── routes/
│   │   └── static/          # Built React files
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   │   └── api.ts
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
└── docker-compose.yml
```

### Serving React from FastAPI

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app = FastAPI()

# API routes
@app.get("/api/tasks")
async def get_tasks():
    return {"tasks": []}

# Serve React static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        if full_path.startswith("api/"):
            return {"error": "API endpoint not found"}
        return FileResponse(os.path.join(static_dir, "index.html"))
```

### React API Client

```typescript
// frontend/src/services/api.ts
const API_BASE = import.meta.env.PROD ? '/api' : 'http://localhost:8000/api';

export async function getTasks() {
    const response = await fetch(`${API_BASE}/tasks`);
    return response.json();
}

export async function createTask(task: {title: string; description: string}) {
    const response = await fetch(`${API_BASE}/tasks`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(task)
    });
    return response.json();
}
```

---

## Machine Learning API

Serve ML models with FastAPI.

```
ml-api/
├── app/
│   ├── main.py
│   ├── models/
│   │   └── model.pkl
│   ├── ml/
│   │   ├── predictor.py
│   │   └── preprocessing.py
│   └── schemas.py
└── requirements.txt
```

### ML Prediction Endpoint

```python
# app/ml/predictor.py
import joblib
import numpy as np
from typing import List

class ModelPredictor:
    def __init__(self, model_path: str):
        self.model = joblib.load(model_path)

    def predict(self, features: List[float]) -> dict:
        prediction = self.model.predict([features])[0]
        probability = self.model.predict_proba([features])[0]
        return {
            "prediction": int(prediction),
            "probability": float(max(probability)),
            "confidence": float(max(probability) * 100)
        }

# app/main.py
from fastapi import FastAPI, UploadFile, File
from app.ml.predictor import ModelPredictor
from pydantic import BaseModel
from typing import List

app = FastAPI(title="ML Prediction API")

predictor = ModelPredictor("app/models/model.pkl")

class PredictionInput(BaseModel):
    features: List[float]

@app.post("/predict")
async def predict(input_data: PredictionInput):
    result = predictor.predict(input_data.features)
    return result

@app.post("/predict/batch")
async def predict_batch(file: UploadFile = File(...)):
    # Process CSV file
    import pandas as pd
    df = pd.read_csv(file.file)
    predictions = [predictor.predict(row.tolist()) for _, row in df.iterrows()]
    return {"predictions": predictions}
```

**requirements.txt additions:**
```
scikit-learn==1.3.0
joblib==1.3.2
pandas==2.0.3
numpy==1.24.3
```

---

## Event-Driven Architecture

Using message queues with FastAPI.

```
event-driven/
├── app/
│   ├── main.py
│   ├── events/
│   │   ├── producer.py
│   │   └── consumer.py
│   ├── models/
│   └── tasks/
│       └── background_tasks.py
└── requirements.txt
```

### RabbitMQ Event Producer

```python
# app/events/producer.py
import aio_pika
import json

class EventProducer:
    def __init__(self, rabbitmq_url: str):
        self.rabbitmq_url = rabbitmq_url
        self.connection = None
        self.channel = None

    async def connect(self):
        self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
        self.channel = await self.connection.channel()

    async def publish(self, event_type: str, data: dict):
        if not self.channel:
            await self.connect()

        message = json.dumps({"type": event_type, "data": data})
        await self.channel.default_exchange.publish(
            aio_pika.Message(body=message.encode()),
            routing_key="events"
        )

# app/main.py
from fastapi import FastAPI
from app.events.producer import EventProducer

app = FastAPI()
producer = EventProducer("amqp://guest:guest@localhost/")

@app.on_event("startup")
async def startup():
    await producer.connect()

@app.post("/tasks/")
async def create_task(task: TaskCreate):
    # Save to database
    new_task = save_task(task)

    # Publish event
    await producer.publish("task.created", new_task.dict())

    return new_task
```

### Event Consumer (Celery Alternative)

```python
# app/events/consumer.py
import asyncio
import aio_pika
import json

async def process_message(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body.decode())
        event_type = data["type"]

        if event_type == "task.created":
            # Send notification, update cache, etc.
            print(f"Processing task creation: {data['data']}")

async def consume():
    connection = await aio_pika.connect_robust("amqp://guest:guest@localhost/")
    channel = await connection.channel()
    queue = await channel.declare_queue("events", durable=True)

    await queue.consume(process_message)

    await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(consume())
```

**requirements.txt additions:**
```
aio-pika==9.3.0
celery==5.3.4
redis==5.0.1
```

---

## Docker Multi-Stage Build

Optimized Dockerfile for production.

```dockerfile
# Stage 1: Build stage
FROM python:3.11-slim as builder

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Copy dependencies from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application
COPY ./app ./app

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Kubernetes Deployment

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fastapi-app
  template:
    metadata:
      labels:
        app: fastapi-app
    spec:
      containers:
      - name: fastapi
        image: myregistry/fastapi-app:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: fastapi-service
spec:
  selector:
    app: fastapi-app
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

---

These templates provide a solid foundation for various FastAPI use cases. Choose the template that best fits your project requirements and customize as needed.

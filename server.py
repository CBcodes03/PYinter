from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel
import itertools
import m_queue
import pika
import uuid
import redis
import json

class RequestData(BaseModel):
    code: str


class ResultId(BaseModel):
    request_id: str

queues = m_queue.fetch_queues()        
all_queues = itertools.cycle(queues)            # round-robin generator
print("Available queues:", queues)
def push_to_next_queue(data: str):
    connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost'))
    channel = connection.channel()
    q = next(all_queues)
    channel.basic_publish(exchange='' , routing_key=q, body=data)
    print("Pushed to queue:", q)
    return q


redis_client = redis.Redis(host='localhost', port=6379, db=1)

app = FastAPI()

@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response

app.mount("/static", StaticFiles(directory="static", html=True), name="static")
@app.get("/")
async def index():
    return RedirectResponse(url="/static/index.html")

@app.post("/codes/")
async def run_code(request: Request, request_data: RequestData):
    r_id = str(uuid.uuid4())
    code = request_data.code

    print("Received Code:", code)

    payload = {
        "r_id": r_id,
        "code": code
    }

    try:
        push_to_next_queue(json.dumps(payload))  # ✅ JSON string
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

    return {
        "status": "queued",
        "request_id": r_id
    }


@app.post("/results/")
async def get_result(data: ResultId):
    result = redis_client.get(data.request_id)
    print("Fetched result for", data.request_id, ":", result)
    if result:
        return {
            "status": "ok",
            "request_id": data.request_id,
            "output": result
        }

    return {
        "status": "pending",
        "request_id": data.request_id,
        "output": None
    }
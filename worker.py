import pika
import sys
import atexit
import json
import redis

class Worker:
    def __init__(self, queues, name, host='localhost'):
        self.name = name
        self.queues = queues
        self.host = host
        self.connection = None
        self.channel = None
        self.container = None
        self.redis_client = redis.Redis(host='localhost', port=6379, db=1)

    def connect(self):
        """Connects to RabbitMQ and declares queue."""
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=self.host)
        )
        self.channel = self.connection.channel()
        print("Worker connected to RabbitMQ")
        return self.channel

    def execute_task(self, body):
        """Your actual work logic goes here."""
        body = body.decode("utf-8")
        data=json.loads(body)
        code = data["code"]
        r_id = data["r_id"]
        cmd = [
            "sh", "-c",
            "cat > /tmp/code.py << 'EOF'\n" + code + "\nEOF\npython /tmp/code.py"
        ]

        output = self.container.exec_run(
            cmd=cmd,
            stdout=True,
            stderr=True,
            timeout=30
        )
        print("Executed task:", code)
        print("Output:", output.output.decode())
        self.redis_client.setex(r_id, 120, output.output.decode())
        return True

    def start_consuming(self):
        """Register callback and consume messages from multiple queues."""
        
        def callback(ch, method, properties, body):
            queue = method.routing_key
            print(f"[x] Received from {queue}: {body}")
            self.execute_task(body)
        
        # Register all queues
        for queue_name in self.queues:
            self.channel.basic_consume(
                queue=queue_name,
                on_message_callback=callback,
                auto_ack=True
            )
            print(f"[*] Worker registered on queue: {queue_name}")
        
        print("[*] Waiting for messages. To exit press CTRL+C")
        try:
            self.channel.start_consuming()
        except KeyboardInterrupt:
            print("Interrupted by user")
            sys.exit(0)

    def close_connection(self):
        if self.connection:
            self.connection.close()

    def make_conatiner_core(self):
        import docker
        client = docker.from_env()
        self.container = client.containers.run(
            "python:3.13-slim",
            name=self.name,
            command="sleep infinity",
            network="none",
            mem_limit="256m",
            nano_cpus=250_000_000,
            blkio_weight=300,
            detach=True,
            tty=False,
            stdin_open=False,
        )
        return self.container

def initialize_workers(name,queues):
    globals()[f"{name}"]=Worker(queues,name)
    globals()[f"{name}"].make_conatiner_core()
    globals()[f"{name}"].connect()
    globals()[f"{name}"].start_consuming()     
    return True 

def kill_workers(name):
    globals()[f"{name}"].close_connection()
    globals()[f"{name}"].container.stop()
    globals()[f"{name}"].container.remove()
    sys.executable("docker rm -f {name}")
    #just to confirm
    del globals()[f"{name}"]
    return True

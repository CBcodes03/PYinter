import default_parameters
import worker
import time
import m_queue
import threading    
import redis

class AutoScaler:
    def __init__(self, check_interval=10, max_workers=5, min_workers=1):
        self.check_interval = check_interval
        self.max_workers = max_workers
        self.min_workers = min_workers
        self.workers = []      # list of worker names
        self.queues = []       # list of queue names
        self.lock = threading.Lock()
        self.redis = redis.StrictRedis(host='localhost', port=6379, db=0)

    # -----------------------------
    # HELPER: get int from redis
    # -----------------------------
    def _get_int(self, key, default=0):
        value = self.redis.get(key)
        return int(value) if value else default

    def _set_int(self, key, value):
        self.redis.set(key, int(value))

    # -----------------------------
    # SCALE QUEUES
    # -----------------------------
    def scale_up_queue(self):
        with self.lock:
            qc = self._get_int("queue_count")
            new_queue_name = f"task_queue{qc}"
            m_queue.make_queue(new_queue_name)

            print(f"[+] Queue created: {new_queue_name}")
            self.queues.append(new_queue_name)
            self._set_int("queue_count", qc + 1)

    def scale_down_queue(self):
        with self.lock:
            qc = self._get_int("queue_count")

            if len(self.queues) <= 1:
                return

            last_queue = self.queues.pop()
            m_queue.delete_queue(last_queue)

            print(f"[-] Queue removed: {last_queue}")
            self._set_int("queue_count", qc - 1)

    # -----------------------------
    # SCALE WORKERS
    # -----------------------------
    def scale_up_worker(self):
        with self.lock:
            wc = self._get_int("worker_count")

            new_worker_name = f"worker{wc}"
            worker.initialize_workers(new_worker_name, self.queues)

            print(f"[+] Worker started: {new_worker_name}")
            self.workers.append(new_worker_name)
            self._set_int("worker_count", wc + 1)

    def scale_down_worker(self):
        with self.lock:
            wc = self._get_int("worker_count")

            if len(self.workers) <= self.min_workers:
                return

            dying_worker = self.workers.pop()
            worker.kill_workers(dying_worker)

            print(f"[-] Worker stopped: {dying_worker}")
            self._set_int("worker_count", wc - 1)

    # -----------------------------
    # MONITOR / DECISION LOGIC
    # -----------------------------
    def get_total_messages(self):
        """Fetch real message counts from RabbitMQ."""
        total = 0
        for qname in self.queues:
            queue_obj = m_queue.get_queue(qname)  # YOU MUST HAVE THIS IN m_queue
            total += queue_obj.message_count
        return total

    def monitor_queue(self):
        while True:
            print(self.queues,self.workers)
            # Lazy initialize if empty
            if len(self.queues) == 0:
                for i in range(default_parameters.INITIAL_QUEUES):
                    self.scale_up_queue()

            if len(self.workers) < self.min_workers:
                self.scale_up_worker()

            total_messages = self.get_total_messages()
            print(f"[INFO] Total messages = {total_messages}")

            # WORKER SCALING
            worker_capacity = len(self.workers) * default_parameters.MESSAGES_PER_WORKER

            if total_messages > worker_capacity:
                self.scale_up_worker()

            elif total_messages < (len(self.workers) - 1) * default_parameters.MESSAGES_PER_WORKER:
                self.scale_down_worker()

            # QUEUE SCALING
            queue_capacity = len(self.queues) * default_parameters.MESSAGES_PER_QUEUE

            if total_messages > queue_capacity:
                self.scale_up_queue()

            elif total_messages < (len(self.queues) - 1) * default_parameters.MESSAGES_PER_QUEUE:
                self.scale_down_queue()

            time.sleep(self.check_interval)

    def start(self):
        monitor_thread = threading.Thread(target=self.monitor_queue)
        monitor_thread.start()

if __name__ == "__main__":
    autoscaler = AutoScaler(
        check_interval=default_parameters.CHECK_INTERVAL,
        max_workers=default_parameters.MAX_WORKERS,
        min_workers=default_parameters.MIN_WORKERS
    )
    autoscaler.start()

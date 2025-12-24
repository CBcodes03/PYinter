import pika

def make_queue(queue_name, host='localhost'):
    """Creates a RabbitMQ queue."""
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=host)
    )
    channel = connection.channel()
    channel.queue_declare(queue=queue_name)
    channel.close()
    connection.close()  
    return channel


def fetch_queues(host='localhost'):
    import requests
    response = requests.get('http://localhost:15672/api/queues', auth=('guest', 'guest'))
    queues_info = response.json()
    queues = [queue['name'] for queue in queues_info]
    return queues

def delete_queue(queue_name, host='localhost'):
    """Deletes a RabbitMQ queue."""
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=host)
    )
    channel = connection.channel()
    channel.queue_delete(queue=queue_name)
    channel.close()
    connection.close()  
    print(f"Deleted queue: {queue_name}")
    return True
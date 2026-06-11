import json
import os
import socket

from confluent_kafka import Consumer, KafkaException, KafkaError

DEFAULT_BOOTSTRAP_SERVERS = os.environ.get('KAFKA_BOOTSTRAP_SERVERS', 'broker:9092')
DEFAULT_CONSUMER_GROUP = os.environ.get('KAFKA_CONSUMER_GROUP', 'tactical-optimization-consumer')
DEFAULT_TOPIC = os.environ.get('KAFKA_SQUAD_EVENTS_TOPIC', 'squad_events')
DEFAULT_AUTO_OFFSET_RESET = os.environ.get('KAFKA_AUTO_OFFSET_RESET', 'latest')


def create_consumer() -> Consumer:
    """Create and return a configured Kafka consumer."""
    config = {
        'bootstrap.servers': DEFAULT_BOOTSTRAP_SERVERS,
        'group.id': DEFAULT_CONSUMER_GROUP,
        'auto.offset.reset': DEFAULT_AUTO_OFFSET_RESET,
        'enable.auto.commit': True,
        'client.id': socket.gethostname(),
        'session.timeout.ms': 6000,
    }
    return Consumer(config)


def handle_squad_event(event: dict) -> None:
    """Process a squad event message payload."""
    event_type = event.get('event_type')
    team_id = event.get('team')
    print(f"📥 Received squad event: type={event_type} team={team_id}")

    # TODO: implement real event processing logic here.
    # For example, update cached squad analytics, trigger recalculation,
    # or notify downstream systems about roster changes.


def consume_squad_events() -> None:
    """Consume messages from the configured squad_events Kafka topic."""
    consumer = create_consumer()
    consumer.subscribe([DEFAULT_TOPIC])
    print(f"Subscribed to topic '{DEFAULT_TOPIC}' with bootstrap servers '{DEFAULT_BOOTSTRAP_SERVERS}'")

    try:
        while True:
            message = consumer.poll(timeout=1.0)
            if message is None:
                continue

            if message.error():
                error = message.error()
                if error.code() == KafkaError._PARTITION_EOF:
                    continue
                raise KafkaException(error)

            raw_value = message.value()
            if raw_value is None:
                print('Skipping empty message payload.')
                continue

            try:
                payload = json.loads(raw_value.decode('utf-8'))
            except (ValueError, TypeError) as exc:
                print(f"Failed to decode JSON payload: {exc}")
                continue

            handle_squad_event(payload)
    except KeyboardInterrupt:
        print('Consumer shutdown requested.')
    except Exception as exc:
        print(f"Kafka consumer error: {exc}")
    finally:
        consumer.close()
        print('Kafka consumer closed.')


if __name__ == '__main__':
    consume_squad_events()

import paho.mqtt.client as mqtt
import json
import base64

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS


MQTT_HOST = "eu1.cloud.thethings.network"
MQTT_PORT = 8883
APP_ID = "263942-264026-iot"
API_KEY = ""


INFLUX_URL = "http://localhost:8086"  
INFLUX_TOKEN = ""  
INFLUX_ORG = "iot_org"                 
INFLUX_BUCKET = "iot_bucket"       

influx_client = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG,
)

write_api = influx_client.write_api(write_options=SYNCHRONOUS)


def on_connect(client, userdata, flags, rc):
    print("Connected with result code", rc)
    topic = f"v3/{APP_ID}@ttn/devices/+/up"
    client.subscribe(topic)
    print("Subscribed to", topic)


def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    uplink = data.get("uplink_message", {})
    frm_payload_b64 = uplink.get("frm_payload")

    if frm_payload_b64 is None:
        print("No frm_payload in message")
        return

    raw_bytes = base64.b64decode(frm_payload_b64)
    arr = list(raw_bytes)  
    print("Raw bytes:", arr)

    if len(arr) < 2:
        print("Not enough data bytes")
        return

    temperature = float(arr[0])  # first byte
    humidity = float(arr[1])     # second byte

    device_id = data.get("end_device_ids", {}).get("device_id", "unknown")

    point = (
        Point("lora_env")
        .tag("device_id", device_id)
        .field("temperature", temperature)
        .field("humidity", humidity)
    )

    try:
        write_api.write(
            bucket=INFLUX_BUCKET,
            org=INFLUX_ORG,
            record=point
        )
        print("Written to Influx:", device_id, temperature, humidity)
    except Exception as e:
        print("Failed to write to Influx:", e)




client = mqtt.Client(client_id="my-ttn-client")
client.username_pw_set(APP_ID, password=API_KEY)

client.tls_set()  # for port 8883
client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_HOST, MQTT_PORT, 60)
client.loop_forever()

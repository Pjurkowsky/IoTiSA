
import paho.mqtt.client as mqtt
import json
import base64

MQTT_HOST = "eu1.cloud.thethings.network"
MQTT_PORT = 8883
APP_ID = "263942-264026-iot"
API_KEY = "NNSXS.XKVLPQRA63T36NHXCWWJ7H46ZTDDQSUJMPSMN2A.MPXDPRBJCNZPZ524QW26IRYIDYNTD5JMPMSIAH4GOW5CE6A56N4A"


def on_connect(client, userdata, flags, rc):
    print("Connected with result code", rc)
    # subscribe to all devices uplink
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
    print("Raw bytes:", list(raw_bytes))

    try:
        text = raw_bytes.decode("utf-8")
        print("ASCII:", text)
    except UnicodeDecodeError:
        pass

client = mqtt.Client(client_id="my-ttn-client")
client.username_pw_set(APP_ID, password=API_KEY)

client.tls_set()  # dla portu 8883
client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_HOST, MQTT_PORT, 60)
client.loop_forever()

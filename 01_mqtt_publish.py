# DX・IoTデータ処理講座 第3回　MQTT送信の入門（UIFlow 1 / M5StickC）
# 約1秒ごとに「hello: 0」「hello: 1」… を mqtt.m5stack.com へ送信します。
# Wi-Fi は本体で接続済みの前提です。

# ===== ここだけ自分の参加者番号に変える（p01〜p05）=====
PARTICIPANT = 'p01'
# ======================================================

from m5stack import *
from m5ui import *
from uiflow import *
from m5mqtt import M5mqtt

CLIENT_ID = 'innov2026-3-' + PARTICIPANT + '-m5'   # 例：innov2026-3-p03-m5
TOPIC = 'innov2026-3/' + PARTICIPANT + '/test'     # 例：innov2026-3/p03/test

setScreenColor(0x111111)
label0 = M5TextBox(0, 65, "start", lcd.FONT_Default, 0xFFFFFF, rotate=0)

n = 0
# ブローカー mqtt.m5stack.com、ポート1883（TLSなし）、ユーザー名・パスワードなし、keepalive 300秒
m5mqtt = M5mqtt(CLIENT_ID, 'mqtt.m5stack.com', 1883, '', '', 300)
m5mqtt.start()

while True:
    m5mqtt.publish(TOPIC, 'hello: ' + str(n), 0)   # QoS 0
    label0.setText('pub: ' + str(n))
    wait(1)
    n += 1
    wait_ms(2)

# 参考：03_call_env3.m5f と同じ処理を UIFlow 1 の Python で書いた例（実機では未確認）
# 教材は .m5f（ブロック）を使う。UIFlow 1 の［Python］画面の表示と一字一句同じとは限らない。
from m5stack import *
from m5ui import *
from uiflow import *
from m5mqtt import M5mqtt
import time
import unit

setScreenColor(0x111111)
env3_0 = unit.get(unit.ENV3, unit.PORTA)              # ENV III を Grove ポートA に接続

PARTICIPANT = None
CLIENT_ID = None
TOPIC_CALL = None
TOPIC_ENV = None
count = None
temp = None

label0 = M5TextBox(4, 10, "pxx", lcd.FONT_Default, 0xFFFFFF, rotate=0)
label1 = M5TextBox(4, 50, "T:--", lcd.FONT_Default, 0xFFFFFF, rotate=0)
label2 = M5TextBox(4, 90, "call:--", lcd.FONT_Default, 0xFFFFFF, rotate=0)


def buttonA_wasPressed():
  global PARTICIPANT, CLIENT_ID, TOPIC_CALL, TOPIC_ENV, count, temp
  m5mqtt.publish(str(TOPIC_CALL), str('ON'), 0)
  label2.setText('call:ON')
  pass
btnA.wasPressed(buttonA_wasPressed)


def buttonB_wasPressed():
  global PARTICIPANT, CLIENT_ID, TOPIC_CALL, TOPIC_ENV, count, temp
  m5mqtt.publish(str(TOPIC_CALL), str('OFF'), 0)
  label2.setText('call:OFF')
  pass
btnB.wasPressed(buttonB_wasPressed)


PARTICIPANT = 'pxx'                                   # ← pxx を自分の番号（p01〜p05）に変える
CLIENT_ID = (str('innov2026-3-') + str((str(PARTICIPANT) + str('-m5'))))
TOPIC_CALL = (str('innov2026-3/') + str((str(PARTICIPANT) + str('/call'))))
TOPIC_ENV = (str('innov2026-3/') + str((str(PARTICIPANT) + str('/env'))))
count = 45                                            # 起動後すぐ（約0.5秒後）に1回目を送る
temp = 0
m5mqtt = M5mqtt(CLIENT_ID, 'mqtt.m5stack.com', 1883, '', '', 300)
m5mqtt.start()
label0.setText(str(PARTICIPANT))
label1.setText('T:--')
label2.setText('call:--')
while True:
  wait(0.1)                                           # 0.1秒ずつ待つので、ボタンの反応は遅れない
  count = (count if isinstance(count, int) else 0) + 1
  if count >= 50:                                     # 0.1秒 × 50回 ＝ 約5秒ごと
    temp = (round(env3_0.temperature * 10)) / 10      # 小数1けたにする
    m5mqtt.publish(str(TOPIC_ENV), str((str('{"temperature_c":') + str((str(temp) + str('}'))))), 0)
    label1.setText(str((str('T:') + str(temp))))
    count = 0
  wait_ms(2)

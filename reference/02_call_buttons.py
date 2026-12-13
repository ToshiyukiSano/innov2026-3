# 参考：02_call_buttons.m5f と同じ処理を UIFlow 1 の Python で書いた例（実機では未確認）
# 教材は .m5f（ブロック）を使う。UIFlow 1 の［Python］画面の表示と一字一句同じとは限らない。
from m5stack import *
from m5ui import *
from uiflow import *
from m5mqtt import M5mqtt

setScreenColor(0x111111)

PARTICIPANT = None
CLIENT_ID = None
TOPIC_CALL = None

label0 = M5TextBox(4, 10, "pxx", lcd.FONT_Default, 0xFFFFFF, rotate=0)
label1 = M5TextBox(4, 50, "start", lcd.FONT_Default, 0xFFFFFF, rotate=0)


def buttonA_wasPressed():
  global PARTICIPANT, CLIENT_ID, TOPIC_CALL
  m5mqtt.publish(str(TOPIC_CALL), str('ON'), 0)   # Aボタン：ON を1回
  label1.setText('call:ON')
  pass
btnA.wasPressed(buttonA_wasPressed)


def buttonB_wasPressed():
  global PARTICIPANT, CLIENT_ID, TOPIC_CALL
  m5mqtt.publish(str(TOPIC_CALL), str('OFF'), 0)  # Bボタン：OFF を1回
  label1.setText('call:OFF')
  pass
btnB.wasPressed(buttonB_wasPressed)


PARTICIPANT = 'pxx'                                   # ← pxx を自分の番号（p01〜p05）に変える
CLIENT_ID = (str('innov2026-3-') + str((str(PARTICIPANT) + str('-m5'))))
TOPIC_CALL = (str('innov2026-3/') + str((str(PARTICIPANT) + str('/call'))))
m5mqtt = M5mqtt(CLIENT_ID, 'mqtt.m5stack.com', 1883, '', '', 300)
m5mqtt.start()
label0.setText(str(PARTICIPANT))
label1.setText('A:ON B:OFF')

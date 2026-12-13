# DX・IoTデータ処理講座 第3回　現場の呼出表示盤を作ろう

豊田市・とよたイノベーションセンター「DX・IoTデータ処理講座」第3回の実習教材です。
Node-RED・MQTT・生成AIを使って、M5StickC のボタンから講師席のランプを点け、温度の見える化と通知まで進めます。

```
M5StickC（送信） ──▶ mqtt.m5stack.com ──▶ Node-RED（受信・振り分け） ──▶ 講師機（4Relay のランプ）
```

会場Wi-Fiは端末どうしが直接通信できないため、どの機器もインターネット上の公開ブローカー `mqtt.m5stack.com` に接続します。

## 目次

- [教材の取得と更新（git clone／git pull）](#教材の取得と更新)
- [ファイル一覧と使う実習](#ファイル一覧と使う実習)
- [参加者が変更する箇所](#参加者が変更する箇所)
- [MQTTトピックの一覧](#mqttトピックの一覧)
- [UIFlow 1 で .m5f を開く方法](#uiflow-1-で-m5f-を開く方法)
- [Node-RED で JSON を読み込む方法](#node-red-で-json-を読み込む方法)
- [Dashboard 2.0 のインストール方法](#dashboard-20-のインストール方法)
- [各実習の手順と成功の判定](#各実習の手順と成功の判定)
- [トラブルシューティング](#トラブルシューティング)
- [AI用プロンプト](#ai用プロンプト)

## 教材の取得と更新

講座の冒頭で、教材を自分のPCに複製（clone）します。以降の実習は、このフォルダのファイルを開いて使います。

Windows（コマンド プロンプト）：

```
cd /d "%USERPROFILE%"
git clone https://github.com/ToshiyukiSano/innov2026-3.git
cd innov2026-3
dir
explorer .
```

Mac・Linux（ターミナル）：

```
cd ~
git clone https://github.com/ToshiyukiSano/innov2026-3.git
cd innov2026-3
ls
```

**講師が教材を更新したとき**は、教材フォルダの中で次を実行します（`Already up to date.` と出れば最新）。

```
git pull
```

配布ファイルを直接書き換えていると、更新がぶつかって止まることがあります。自分で変えたいときは、コピーしてから変えてください（実習①で保存する `01_mqtt_publish_p03.m5f` のように、名前を変えて保存する）。

Git が使えない場合は、このページの緑の［Code］→［Download ZIP］で取得し、展開した `innov2026-3-main` フォルダを使います（ZIP では `git pull` は使えません。更新されたらもう一度ダウンロードします）。

## ファイル一覧と使う実習

```
innov2026-3/
├── README.md
├── 01_mqtt_publish.m5f
├── 02_call_buttons.m5f
├── 03_call_env3.m5f
├── node-red/
│   ├── 01_receive_hello.json
│   ├── 02_lamp_on_off.json
│   ├── 03_call_router_teacher.json
│   ├── 04_A_temperature_chart.json
│   └── 05_B_temperature_alert.json
├── teacher/
│   ├── 02_relay_receiver_relay01.m5f
│   └── 02_relay_receiver_relay02.m5f
├── prompts/
│   ├── README.md
│   ├── 01_button_call.txt
│   ├── 02_temperature_alert.txt
│   └── 03_fix_request.txt
└── reference/
    ├── 02_call_buttons.py
    └── 03_call_env3.py
```

| ファイル | 使う実習 | 役割 | 誰が使う |
|---|---|---|---|
| [01_mqtt_publish.m5f](01_mqtt_publish.m5f) | 実習① | M5StickC から約1秒ごとに `hello: n` を送る（UIFlow 1 のブロック） | 受講者 |
| [02_call_buttons.m5f](02_call_buttons.m5f) | AIワーク⑤（完成見本） | Aボタンで `ON`、Bボタンで `OFF` を1回ずつ送る。AIによる改変がうまくいかないときに使う | 受講者 |
| [03_call_env3.m5f](03_call_env3.m5f) | 発展A・B | 呼出ボタン（A＝ON、B＝OFF）に、ENV III の温度を5秒ごとに送る機能を追加したもの | 受講者 |
| [node-red/01_receive_hello.json](node-red/01_receive_hello.json) | 実習①（完成見本） | `mqtt in` → `debug` で `hello: n` を受信 | 受講者 |
| [node-red/02_lamp_on_off.json](node-red/02_lamp_on_off.json) | 実習② | `inject`（ON／OFF）→ `mqtt out` で担当のランプを操作 | 受講者 |
| [node-red/03_call_router_teacher.json](node-red/03_call_router_teacher.json) | 講師デモ④ | 全員の呼出を受け、担当ランプのトピックに振り分けて送る。講師用の ON／OFF ボタン（5人分・10個）付き | 講師 |
| [node-red/04_A_temperature_chart.json](node-red/04_A_temperature_chart.json) | 発展A | 温度を受信 → JSON変換 → 温度だけ取り出す → グラフ（Dashboard 2.0） | 受講者 |
| [node-red/05_B_temperature_alert.json](node-red/05_B_temperature_alert.json) | 発展B（完成見本） | 28℃以上になったら1回だけ通知（センサーの経路とテストの経路） | 受講者 |
| [teacher/02_relay_receiver_relay01.m5f](teacher/02_relay_receiver_relay01.m5f) | 解説③・講師デモ④ | 講師機①（M5StickC＋4Relay）。`relay01/ch1〜ch4/set` を購読してリレーを入切 | 講師 |
| [teacher/02_relay_receiver_relay02.m5f](teacher/02_relay_receiver_relay02.m5f) | 解説③・講師デモ④ | 講師機②。`relay02` の同じ内容 | 講師 |
| [prompts/01_button_call.txt](prompts/01_button_call.txt) | AIワーク⑤ | AIに渡すプロンプト（呼出ボタンに変える） | 受講者 |
| [prompts/02_temperature_alert.txt](prompts/02_temperature_alert.txt) | 発展B | AIに相談するプロンプト（温度の判定・通知） | 受講者 |
| [prompts/03_fix_request.txt](prompts/03_fix_request.txt) | AIワーク⑤・発展B | AIの答えで動かないとき、様子を伝えて直してもらうプロンプト | 受講者 |
| [reference/](reference) | 参考 | 02・03 と同じ処理を UIFlow 1 の Python で書いた参考（実機では未確認。教材は .m5f を使う） | 参考 |

## 参加者が変更する箇所

> **【重要】教材の `pxx` を自分の参加者番号に変更してください。** `pxx` のままでは動きません。

配布する教材では、参加者番号を設定する箇所がすべて `pxx` になっています。実習を始める前に、講師から割り当てられた自分の参加者番号に変更します。

| 参加者番号 | 1番 | 2番 | 3番 | 4番 | 5番 |
|---|---|---|---|---|---|
| 設定値 | `p01` | `p02` | `p03` | `p04` | `p05` |

- `p` は小文字、数字は2桁（`p3` ではなく `p03`）
- `pxx` のまま実行しない
- 送信側（M5StickC）と受信側（Node-RED）の参加者番号を一致させる

| ファイル | 変更する箇所 | 変更前 | 変更後（参加者03の場合の例） |
|---|---|---|---|
| 01・02・03 の .m5f | 「Setup」のすぐ下の `PARTICIPANT` | `pxx` | `p03` |
| node-red/01_receive_hello.json | `mqtt in` のトピック | `innov2026-3/pxx/test` | `innov2026-3/p03/test` |
| node-red/04・05 | `mqtt in` のトピック | `innov2026-3/pxx/env` | `innov2026-3/p03/env` |
| prompts/01・02・03 | プロンプト内の `pxx` | `pxx` | `p03` |
| node-red/02_lamp_on_off.json | `mqtt out` のトピック（担当ランプ。参加者番号ではなく、下の担当ランプの表で決める） | `innov2026-3/relay01/ch1/set` | `innov2026-3/relay01/ch3/set` |

.m5f では **`PARTICIPANT` だけを変更すればよく**、次の値はブロックで自動的に組み立てられます（クライアントIDやトピックを直接書き換える必要はありません）。

| 値 | 組み立て方 | 参加者03の場合 |
|---|---|---|
| CLIENT_ID | `innov2026-3-` ＋ PARTICIPANT ＋ `-m5` | `innov2026-3-p03-m5` |
| TOPIC（01） | `innov2026-3/` ＋ PARTICIPANT ＋ `/test` | `innov2026-3/p03/test` |
| TOPIC_CALL（02・03） | `innov2026-3/` ＋ PARTICIPANT ＋ `/call` | `innov2026-3/p03/call` |
| TOPIC_ENV（03） | `innov2026-3/` ＋ PARTICIPANT ＋ `/env` | `innov2026-3/p03/env` |

同じクライアントIDの機器が2台つながると、先に接続していた機器の接続が切れることがあります。`pxx` のまま全員が実行すると、全員が同じクライアントID（`innov2026-3-pxx-m5`）になり、互いに接続を切り合います。必ず自分の番号にしてください。

接続設定（共通）：ブローカー `mqtt.m5stack.com`、ポート `1883`、TLS なし、ユーザー名・パスワードなし、QoS `0`。PC の Node-RED のクライアントIDは空欄でよい（指定する場合は `innov2026-3-pxx-pc` の `pxx` を自分の番号にする。参加者03なら `innov2026-3-p03-pc`）。

## MQTTトピックの一覧

| 用途 | トピック | 内容（Payload） | 送る機器 → 受ける機器 |
|---|---|---|---|
| ① 通信確認 | `innov2026-3/pxx/test` | `hello: 7` など | 受講者の M5StickC（01）→ 受講者の Node-RED |
| ② 呼出ボタン | `innov2026-3/pxx/call` | `ON`／`OFF` | 受講者の M5StickC（02・03）→ 講師PCの Node-RED |
| ③ 温度測定 | `innov2026-3/pxx/env` | `{"temperature_c":26.4}`（JSON、温度は数値） | 受講者の M5StickC（03）→ 受講者の Node-RED（発展A・B） |
| 講師機への指示 | `innov2026-3/relay01/chN/set`、`innov2026-3/relay02/chN/set` | `ON`／`OFF`（QoS 0、保持しない） | Node-RED → 講師機①② |

担当ランプ：p01→`relay01/ch1`、p02→`relay01/ch2`、p03→`relay01/ch3`、p04→`relay02/ch1`、p05→`relay02/ch2`

前半の練習（自分のPCの中だけ）では、ブローカー `127.0.0.1:1883`（自分のPCの Mosquitto）を使います。練習では「1番」「3番」の2人分の呼出を区別するため、トピック `innov2026/p01/call`・`innov2026/p03/call` をスライドのとおりに入力します（この練習は自分の番号に変えなくてよい）。

## UIFlow 1 で .m5f を開く方法

1. M5StickC に UIFlow 1 のファームウェアを書き込み（講師が MQTT 送信を確認した版は 1.12.0）、UIFlow 1（https://flow.m5stack.com/）に API KEY で接続します。
2. UIFlow 1 のメニューの［開く］で、教材フォルダの `.m5f` を選びます。ブロックが表示されます。
3. `PARTICIPANT` の `pxx` を自分の番号（例：参加者03なら `p03`）に変えて［Run］。

ファームウェアの書き込みは、Web版の M5Burner（https://burner.m5stack.com/ 、インストール不要、Chrome か Edge で開く）か、デスクトップ版の M5Burner（https://docs.m5stack.com/en/download からダウンロード）で行います。PCの環境によってはWeb版がうまく動かないことがあります。そのときは時間をかけすぎず、デスクトップ版に切り替えてください。

※ UIFlow 1 では、Python の画面でコードを書き換えると、ブロックの画面に戻せない場合があります。ブロックで続けたいときは、先に .m5f を保存してから Python の画面を開いてください。
※ UIFlow 1 と UIFlow 2 は別物です。.m5f は UIFlow 2 では開けません。

## Node-RED で JSON を読み込む方法

1. Node-RED の右上のメニュー（≡）→［読み込み］。
2. ［読み込むファイルを選択］で、教材フォルダの `node-red/○○.json` を選ぶ（またはファイルの中身を貼り付ける）。
3. ［読み込み］→ 置きたい場所でクリック →［デプロイ］。

どのフローにも、ブローカー設定「会場実習」（`mqtt.m5stack.com`・1883・TLSなし・ユーザー名とパスワードなし）が入っています。2本目以降を読み込んで「すでにある」と表示されたときは、既存のものをそのまま使ってかまいません。

## Dashboard 2.0 のインストール方法

発展A のグラフには Node-RED Dashboard 2.0（パッケージ名 `@flowfuse/node-red-dashboard`）が必要です。

1. Node-RED の右上のメニュー（≡）→［パレットの管理］→［ノードを追加］。
2. `@flowfuse/node-red-dashboard` を検索して［ノードを追加］。
3. パレットに `chart` などのダッシュボードのノードが出れば完了です。

グラフは `http://localhost:1880/dashboard` で見られます。古い `node-red-dashboard`（1.x）ではありません。

## 各実習の手順と成功の判定

| 実習 | 使うファイル | 成功の判定 |
|---|---|---|
| 実習① 通信確認 | 01_mqtt_publish.m5f、node-red/01_receive_hello.json | PC のデバッグ欄に自分のトピックの `hello: 7`、`hello: 8`、… が届き、本体の `pub: 7` と番号がそろう |
| 実習①の最後 保存 | — | `01_mqtt_publish_p03.m5f` と `01_mqtt_publish_p03.py`（参加者03の場合の例。自分の番号を付ける）がPCに保存され、UIFlow のタブを閉じていない |
| 実習② ランプ | node-red/02_lamp_on_off.json | `ON` で講師席の自分の担当ランプが点き、`OFF` で消える |
| 講師デモ④ 振り分け | node-red/03_call_router_teacher.json | 講師用ボタン p01〜p05 の ON／OFF で、担当ランプだけが点灯・消灯する |
| AIワーク⑤ 呼出ボタン | prompts/01_button_call.txt（見本 02_call_buttons.m5f） | Aボタンで自分の担当ランプが点き、Bボタンで消える。講師PCの「届いた呼出」に `innov2026-3/pxx/call` の ON／OFF が出る |
| 発展A 温度グラフ | 03_call_env3.m5f、node-red/04_A_temperature_chart.json | デバッグ欄に ①文字列 → ②オブジェクト → ③数値 の順に表示され、グラフに約5秒ごとに点が増える。センサーを手で温めると線が上がる |
| 発展B 判定・通知 | prompts/02_temperature_alert.txt（見本 node-red/05_B_temperature_alert.json） | テスト用の inject を 27→29→30→27→29 の順に押すと、「通知（テスト）」が2回だけ出る |

### 実習① 通信確認（01_mqtt_publish.m5f）

1. 受信側を先に準備：Node-RED で `mqtt in`（トピック `innov2026-3/pxx/test` の `pxx` を自分の番号に。参加者03なら `innov2026-3/p03/test`。ブローカー「会場実習」）→ `debug` を作るか、`node-red/01_receive_hello.json` を読み込んでトピックを自分の番号にする →［デプロイ］→「接続済」。
2. UIFlow 1 の［開く］で `01_mqtt_publish.m5f` を読み込み、`PARTICIPANT` の `pxx` を自分の番号にして［Run］。
3. 両方の画面で番号がそろって増えることを確かめる。
4. **後の実習で使うので保存しておく**：
   - ① UIFlow 1 のプロジェクトを `.m5f` で保存（参加者03の場合の例：`01_mqtt_publish_p03.m5f`）
   - ② ［Python］画面のコード全体をコピーしてメモ帳などに保存（参加者03の場合の例：`01_mqtt_publish_p03.py`）
   - ③ UIFlow のブラウザのタブは閉じない（AIワーク⑤で使う）

### AIワーク⑤ 呼出ボタン

[prompts/01_button_call.txt](prompts/01_button_call.txt) をコピーし、`pxx` を自分の番号に、最後の行を実習①で保存したコードに置き換えてAIに渡します。AIの答えで動かないときは [prompts/03_fix_request.txt](prompts/03_fix_request.txt) で様子を伝えて直してもらいます。時間が足りないときは [02_call_buttons.m5f](02_call_buttons.m5f) を［開く］で読み込み、`PARTICIPANT` を変えて［Run］します。

### 発展A 温度のリアルタイムグラフ

1. M5StickC の Grove ポート（ポートA）に ENV III をつなぐ。
2. UIFlow 1 の［開く］で `03_call_env3.m5f` を読み込み、`PARTICIPANT` の `pxx` を自分の番号にして［Run］。本体に番号・温度（`T:26.4`）・最後のボタン操作（`call:ON`）が表示される。
3. Node-RED に `node-red/04_A_temperature_chart.json` を読み込み、`mqtt in` のトピック `innov2026-3/pxx/env` の `pxx` を自分の番号にして［デプロイ］。
4. デバッグ欄でデータの変化を見る。

| 段階 | 中身 |
|---|---|
| ① 受信直後 | `'{"temperature_c":26.4}'`（文字列） |
| ② JSON変換後 | `msg.payload.temperature_c = 26.4` |
| ③ change 処理後 | `msg.payload = 26.4`（数値） |
| グラフ | 26.4℃ の点が追加される（直近10分を表示） |

5. Dashboard を開く：［デプロイ］→ 右下のサイドバー切り替えボタンのうち棒グラフのアイコン（Dashboard 2.0）→［Open Dashboard］。ブラウザの新しいタブで開きます（初期設定なら `http://localhost:1880/dashboard` でも開けます）。
6. 温度の折れ線グラフが、データが届くたびに更新されることを確かめる。ENV III を手で温め、温度が上がり、手を離すと徐々に戻ることを見る。

センサーがなくても、フローの「試し：26.4℃」の inject で流れを確かめられます。

### 発展B 温度による判定・通知

[prompts/02_temperature_alert.txt](prompts/02_temperature_alert.txt) で、ノード構成・条件分岐・覚えておく状態・テスト方法をAIに相談し、function ノードのコードを作ってもらいます。完成見本は `node-red/05_B_temperature_alert.json` です。AIの答えで期待どおりにならないときは、[prompts/03_fix_request.txt](prompts/03_fix_request.txt) で、押した順番と通知が出た回数をそのまま伝えて直してもらいます。

- 28℃以上になったら1回だけ通知し、28℃以上が続く間は繰り返さない。28℃未満に戻ったら通知済みを解除し、また28℃以上になったら通知する。**28℃は講座用の練習基準です。**
- センサーの経路とテストの経路は、別々の function ノード（別々に状態を覚える）なので、センサーの値が届いていてもテストと干渉しません。
- テスト：27→29→30→27→29 の順に押すと、通知は2回（29℃のとき2回）。
- 通知先は debug ノード。Slack や Microsoft Teams への通知は、講座では活用事例として紹介するだけです（実演・実習は行いません）。

## トラブルシューティング

| 症状 | 確かめること |
|---|---|
| `mqtt in` が「接続済」にならない | サーバ `mqtt.m5stack.com`、ポート `1883`、「TLSを使用」のチェックなし。会場のネットワークで 1883 番が使えるか（講師に確認） |
| 本体の数字は増えるのにPCに届かない | トピックが1文字も違わずに同じか（番号、`/` の数、大文字・小文字）。［デプロイ］したか。debug が有効か |
| 本体の接続が切れたりつながったりする | ほかの参加者とクライアントIDが重なっていないか（`PARTICIPANT` を変え忘れて `pxx` のままになっていないか） |
| ランプが点かない | `mqtt out` のトピックが自分の担当ランプか。保持（Retain）が「しない」か。講師機の画面が `relay01 ready` か |
| ボタンを押しても何も起きない（02・03） | 本体の表示が `call:ON` に変わるか。講師PCの「届いた呼出」に自分のトピックが出るか |
| 温度が届かない（03） | ENV III がポートAにつながっているか。本体の `T:` の表示が変わるか。Node-RED のトピックが `innov2026-3/pxx/env` か |
| グラフが出ない | Dashboard 2.0 が入っているか。`http://localhost:1880/dashboard` を開いているか。③のデバッグが数値か |
| M5Burner で書き込めない | Web版でうまくいかないときは、時間をかけずにデスクトップ版へ。ケーブル（データ通信用か）、ポート、ボーレートを下げる |
| UIFlow で Python からブロックに戻せない | 実習①で保存した .m5f を［開く］で読み込み直す |

## AI用プロンプト

| ファイル | 使う場面 |
|---|---|
| [prompts/01_button_call.txt](prompts/01_button_call.txt) | AIワーク⑤：実習①で動いたコードを、Aボタン ON／Bボタン OFF の呼出ボタンに変える |
| [prompts/02_temperature_alert.txt](prompts/02_temperature_alert.txt) | 発展B：28℃以上で1回だけ通知する処理を相談する |
| [prompts/03_fix_request.txt](prompts/03_fix_request.txt) | AIワーク⑤・発展B：AIの答えで動かないとき、期待した動きと実際の動きを伝えて直してもらう |

コピーしやすい形で、[prompts/README.md](prompts/README.md) に全文と使い方をまとめています。

AIには、Wi-Fi のパスワード、API KEY、Webhook URL などの秘密情報を入力しないでください。

## 注意

- 公開ブローカーには誰でも接続できます。講座用の文字列と練習用のデータだけを送ってください。
- 講師機への指示は保持（Retain）しません。
- 確認できたら、本体をリセット（電源を入れ直す）して送信を止めてください。

## 動作確認の状況（2026年12月12日）

| 対象 | 確認したこと | 未確認 |
|---|---|---|
| 01_mqtt_publish.m5f | 講師が UIFlow 1 でブロックの表示と MQTT 送信を確認（送信はファームウェア 1.12.0） | — |
| 02_call_buttons.m5f・03_call_env3.m5f | JSON と Blockly XML の構造、使うブロックの種類を動作確認済みの .m5f・M5Stack 公式の例と照合 | UIFlow 1 での読み込み・実機での送信（03 の `math_arithmetic`・`math_round` のブロック、ENV III の値） |
| node-red/03〜05 | Node-RED 5.0.10 に読み込み、手元のブローカーで動作を確認（03：10個のボタンで5人分の ON／OFF、04：①〜③とグラフ、05：通知2回） | 会場のブローカー mqtt.m5stack.com での動作 |
| teacher/*.m5f | 構造の確認 | 4Relay の実機での動作 |

# DX・IoTデータ処理講座 第3回　MQTT送信の入門

豊田市・とよたイノベーションセンター「DX・IoTデータ処理講座」第3回の実習教材です。

## 実習のゴール

自分の M5StickC から約1秒ごとに `hello: 0`、`hello: 1`、… と送信し、自分のPCで起動した Node-RED のデバッグ欄で受け取れたことを確かめます。

会場Wi-Fiは端末どうしが直接通信できないため、M5StickC と PC の両方から、インターネット上の公開ブローカー `mqtt.m5stack.com` に接続します。

```
M5StickC（送信） ──▶ mqtt.m5stack.com ──▶ 自分のPCの Node-RED（受信）
```

## 自分の参加者番号で使う値

参加者番号は講師が割り当てます（p01〜p05）。下の表の `p03` を自分の番号に読み替えてください。

| 項目 | 値（p03 の例） |
|---|---|
| ブローカー（サーバ） | `mqtt.m5stack.com` |
| ポート | `1883`（TLS は使わない） |
| ユーザー名・パスワード | 空欄 |
| トピック | `innov2026-3/p03/test` |
| M5StickC のクライアントID | `innov2026-3-p03-m5`（コードが自動で作る） |
| PC（Node-RED）のクライアントID | `innov2026-3-p03-pc`（指定する場合） |
| QoS | `0` |

## ① PCで受信の準備（Node-RED）

受信側を先に準備します。送ってから準備すると、それまでのメッセージは表示されません。

1. 自分のPCで Node-RED を起動します。
   - Windows はコマンド プロンプト、Mac はターミナルで `node-red` と入力して Enter。
   - Chrome で `http://localhost:1880` を開きます。
2. 左のパレットの検索欄で `mqtt in` を探し、作業領域に置きます。
3. 同じように `debug` を置きます。
4. `mqtt in` の右の端子から、`debug` の左の端子までドラッグして線でつなぎます。
5. `mqtt in` をダブルクリックし、「サーバ」の右の鉛筆ボタンを押して、ブローカーの設定を作ります。
   - 名前：`会場実習`（分かりやすい名前なら何でもよい）
   - サーバ：`mqtt.m5stack.com`
   - ポート：`1883`
   - 「TLSを使用」：チェックしない
   - クライアント：空欄のままでよい。指定する場合は `innov2026-3-p03-pc` のように、M5StickC（`-m5`）と区別します。
   - 「セキュリティ」タブのユーザ名・パスワード：空欄
   - ［更新］を押して戻ります。
6. `mqtt in` の画面で、次のように入力します。
   - トピック：`innov2026-3/p03/test`（自分の番号）
   - QoS：`0`
   - ［完了］を押します。
7. 右上の［デプロイ］を押します。`mqtt in` の下に緑の■「接続済」が出れば準備完了です。
8. 右側のサイドバーで、虫のマークのボタンを押してデバッグ欄を開きます。

## ② M5StickCで送信（UIFlow 1 のブロック）

1. このリポジトリの [01_mqtt_publish.m5f](01_mqtt_publish.m5f) を開き、右上のダウンロードボタン（Download raw file）でPCに保存します。
2. UIFlow 1 で自分の M5StickC につなぎます。
3. UIFlow 1 のメニューの［開く］（Open）で、保存した `01_mqtt_publish.m5f` を選びます。ブロックが表示されます。
4. 「Setup」のすぐ下にある、次のブロックの `p01` を自分の参加者番号に変えます。

   ```
   PARTICIPANT を "p01" にする   →   PARTICIPANT を "p03" にする
   ```

   変えるのはこの1か所だけです。クライアントIDとトピックは、この番号からブロックで組み立てられます。
5. ［Run］を押します。

Wi-Fi は、本体で接続済みの前提です。

ブロックの中身（上から順に）：

| ブロック | 内容 |
|---|---|
| Setup | `PARTICIPANT` ＝ `p01`（ここだけ変える） |
| | `CLIENT_ID` ＝ `innov2026-3-` ＋ `PARTICIPANT` ＋ `-m5` |
| | `TOPIC` ＝ `innov2026-3/` ＋ `PARTICIPANT` ＋ `/test` |
| | `n` ＝ `0` |
| | MQTTの設定：クライアントID `CLIENT_ID`、サーバー `mqtt.m5stack.com`、ポート `1883`、ユーザー名・パスワード空欄、keepalive `300` → MQTT開始 |
| Loop | `TOPIC` に `hello: ` ＋ `n` を送信（QoS 0） → label0 に `pub: ` ＋ `n` を表示 → 1秒待つ → `n` を1増やす |

※ UIFlow 1 では、Python の画面からブロックの画面には戻せません。ブロックで見るときは、この `.m5f` を［開く］で読み込みます。

## ③ 両方の画面で確認

約1秒ごとに、本体とPCの数字がそろって増えていきます。

| 場所 | 表示の例 |
|---|---|
| M5StickC の画面 | `pub: 7` |
| PC の Node-RED のデバッグ欄 | `hello: 7`（トピック `innov2026-3/p03/test`） |

**成功の判定**：PCのデバッグ欄で、自分のトピックの連番（`hello: 7`、`hello: 8`、…）を受け取れたら成功です。

途中から受信を始めた場合は、その時点の番号から表示されます（`hello: 0` から出なくても問題ありません）。

## 本体の数字だけ増えて、PCに届かないとき

- `mqtt in` の下が「接続済」になっているか（「切断」「接続中」なら、サーバ・ポート・TLSのチェックを見直す）。
- M5StickC と Node-RED のトピックが、1文字も違わずに同じか（`innov2026-3/p03/test`。番号、`/` の数、大文字・小文字）。
- ほかの参加者とクライアントIDが重なっていないか（`PARTICIPANT` のブロックを変え忘れて `p01` のままになっていないか）。
- ［デプロイ］を押したか。`debug` ノードの右の四角が有効（濃い色）になっているか。

## 注意

- 公開ブローカーには、誰でも接続できます。講座用の文字列だけを送ってください。
- 確認できたら、本体をリセット（電源を入れ直す）して、送信を止めてください。

## 発展・講師用のサンプル

### トピックの決まり

| 用途 | トピック | 内容 |
|---|---|---|
| 受信の練習（この実習） | `innov2026-3/pNN/test` | `hello: 番号` |
| 呼出 | `innov2026-3/pNN/call` | `ON`／`OFF` |
| ランプ（講師機①） | `innov2026-3/relay01/ch1/set`〜`ch4/set` | `ON`／`OFF`（保持しない） |
| ランプ（講師機②） | `innov2026-3/relay02/ch1/set`〜`ch4/set` | `ON`／`OFF`（保持しない） |

担当ランプ：p01→relay01/ch1、p02→relay01/ch2、p03→relay01/ch3、p04→relay02/ch1、p05→relay02/ch2

### Node-RED のフロー（`node-red` フォルダー）

| ファイル | 内容 |
|---|---|
| [01_receive_hello.json](node-red/01_receive_hello.json) | この実習の受信フロー（`mqtt in` → `debug`）。トピックの `p01` を自分の番号に変える |
| [02_lamp_on_off.json](node-red/02_lamp_on_off.json) | `inject`（ON／OFF）→ `mqtt out` で担当のランプを操作。トピックを自分の担当ランプに変える |
| [03_call_router_teacher.json](node-red/03_call_router_teacher.json) | 講師PC用。全員の呼出 `innov2026-3/+/call` を受け、担当ランプのトピックに振り分けて送る。試し用の `inject` 付き |

読み込み方：Node-RED の右上のメニュー（≡）→［読み込み］→ ファイルの中身を貼り付ける（またはファイルを選ぶ）→［読み込み］→［デプロイ］。

どのフローにも、ブローカー設定「会場実習」（`mqtt.m5stack.com`・1883・TLSなし・ユーザー名とパスワードなし）が入っています。2本目以降を読み込んで「すでにある」と表示されたときは、既存のものをそのまま使ってかまいません。

### 講師機（M5StickC＋4Relay）のブロック（`teacher` フォルダー）

| ファイル | 内容 |
|---|---|
| [02_relay_receiver_relay01.m5f](teacher/02_relay_receiver_relay01.m5f) | 講師機①。`innov2026-3/relay01/ch1/set`〜`ch4/set` を購読し、`ON` でそのCHのリレーを入れ、`OFF` で切る |
| [02_relay_receiver_relay02.m5f](teacher/02_relay_receiver_relay02.m5f) | 講師機②。`relay02` の同じ内容 |

使い方：4Relay ユニットを M5StickC の Grove ポート（ポートA）につなぎ、UIFlow 1 の［開く］で読み込んで［Run］。画面に `relay01 ready` と出たら受信の準備完了で、指示が届くと `CH1 ON` などと表示します。クライアントIDは `innov2026-3-relay01-m5`／`innov2026-3-relay02-m5` で、受講者の機器と重なりません。

## ファイル

| ファイル | 内容 |
|---|---|
| [01_mqtt_publish.m5f](01_mqtt_publish.m5f) | M5StickC（UIFlow 1）用のブロックのプロジェクト。UIFlow 1 の［開く］で読み込み、`PARTICIPANT` だけを変えて使う |
| [node-red/](node-red) | Node-RED のフロー例（受信・ランプ操作・講師PCの振り分け） |
| [teacher/](teacher) | 講師機（M5StickC＋4Relay）のブロックのプロジェクト |

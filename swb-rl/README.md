# SWB-RL 日本語版の公開・運用

**公開URL： https://swb-rl.jkdv1.net/**

ユーザーの公開再開依頼により、日本語化済みのprivateリポジトリの`main`を配信しています。
今回の公開・検証記録は [REPUBLISH.md](REPUBLISH.md) を参照してください。
GitHubリポジトリは引き続きprivateです。

## 現在の構成

| 対象 | 場所・バージョン |
|---|---|
| アプリのソース | `/home/pm/workspace/swb-rl` |
| ソース管理 | `nishimura-yuma77/swb-rl-private`、`main`、`c614ad9` |
| 公開設定の作業ツリー | `/home/pm/workspace/swb-rl-deployment` |
| 対戦・推論API | Docker `swb-rl-api-1`、`127.0.0.1:8765` |
| 日本語の本番UI | Docker `swb-rl-ui-1`、`127.0.0.1:3018` |
| HTTPS | 既存の `/srv/compose.yaml` のnginx |
| Node | `24.24.0-bookworm-slim` |
| CPU推論 | PyTorch 2.13.0、Pillow 13.0.0、filelock 4.5.3、setuptools 84.2.1 |
| モデル | generation-001の6モデル、既定は`seed_20260903` |
| デッキ | 検証済み固定デッキ8種類 |

APIとUIはループバックだけで待ち受け、外部からはnginxのHTTPS経由で利用します。
ユーザーID/GIDは1000。ソースは読み取り専用でマウントし、対戦履歴だけを書き込み可能にしています。

1人用の対戦サービスです。複数ブラウザは同じ対戦を参照し、新しい対戦を始めると前の対戦は中断扱いになります。
ページの再読み込みでは進行中の対戦へ戻れます。APIを再起動すると進行中の対戦は失われますが、履歴JSONは残ります。

## 本番起動と停止

単体の`compose.yaml`は引き続きローカル検証用です。本番では追加設定を明示します。
本番用追加設定で`production`プロファイルと`restart: unless-stopped`を有効にし、ログをローテーションします。

以下は公開設定の作業ツリーから実行します。

```sh
docker compose -f swb-rl/compose.yaml -f swb-rl/compose.production.yaml --profile production config --quiet
docker compose -f swb-rl/compose.yaml -f swb-rl/compose.production.yaml --profile production up -d --wait --wait-timeout 180
docker compose -f swb-rl/compose.yaml -f swb-rl/compose.production.yaml --profile production ps
docker compose -f swb-rl/compose.yaml -f swb-rl/compose.production.yaml --profile production logs --tail 100 api ui
```

公開を停止する依頼があった場合は、先にnginxを画面・APIとも410応答へ切り替えて検証・reloadし、次にアプリを停止します。

```sh
docker compose -f swb-rl/compose.yaml -f swb-rl/compose.production.yaml --profile production down
```

ローカル検証では元の設定だけを使用できます。プロジェクト名とポートは本番と共通なので、本番稼働中に併用しないでください。

```sh
docker compose -f swb-rl/compose.yaml --profile local up -d --wait --wait-timeout 180
docker compose -f swb-rl/compose.yaml --profile local down
```

## ソース更新と本番ビルド

未コミットの作業を保持し、`main`をfast-forwardできることを確認してから更新します。

```sh
git -C /home/pm/workspace/swb-rl status --short --branch
git -C /home/pm/workspace/swb-rl switch main
git -C /home/pm/workspace/swb-rl pull --ff-only origin main
```

本番と同じNodeで、ホストのUIディレクトリへビルドします。
`NEXT_PUBLIC_SWB_API_BASE`を空にすることで、API・画像も同一HTTPSオリジンへ接続します。

```sh
docker run --rm --user 1000:1000 -e HOME=/tmp -e NEXT_PUBLIC_SWB_API_BASE= \
  -v /home/pm/workspace/swb-rl/simulator-ui:/app -w /app \
  node:24.24.0-bookworm-slim sh -c \
  'npm ci --ignore-scripts && npm test && npm run lint && npm audit --audit-level=low'
```

稼働中のビルド更新ではUIの再起動が必要です。APIソースを更新した場合はAPIも再起動します。
API再起動は対戦を中断するため、プレイ中でないことを確認してください。

## nginx・DNS・証明書

- DNS Aレコード：`swb-rl.jkdv1.net` → `210.131.219.238`
- `/srv/compose.yaml`が、この作業ツリーの`nginx-https.conf`を`conf.d/swb-rl.conf`としてマウントします。
- HTTPはHTTPSへ301リダイレクト。HTTPのACME確認用パスは維持します。
- `/api/`は8765へ、それ以外は3018へ転送します。
- 証明書は `/srv/certbot/conf/`。既存の1日2回の更新cronが更新・reloadします。
- 初回証明書の発行前だけ、HTTP用の`nginx-http.conf`を使用します。

設定を変更したら、必ず検証してから反映します。

```sh
docker compose -f /srv/compose.yaml exec -T nginx nginx -t
docker compose -f /srv/compose.yaml exec -T nginx nginx -s reload
```

reload直後は旧workerが410を返す場合があるため、少し待って再確認します。
マウント先ファイルのパスを変更した場合は、reloadではなくnginxコンテナの再作成が必要です。

## データと監査

ソースディレクトリ内の以下を使用します。

| データ | 保存先 |
|---|---|
| 元のリリース資産 | `data/checkpoints/` |
| 推論専用モデル | `data/checkpoints/web_inference/` |
| カード画像 | `data/card_images/` |
| 対戦履歴 | `data/match_history/` |

リリース`league-g001-resume`は、アプリの`python -m scripts.bootstrap --release latest`でサイズ・SHA-256を検証して導入します。
`prepare_inference.py`はWindowsの学習用パスへの依存を除いた推論専用ファイルを別途作成し、元モデルの全テンソルとバージョンが不変であることを確認します。
元のチェックポイントは保持し、推論専用ファイルで学習は再開しません。

Pythonの監査では、CPU版PyTorchの`+cpu`を上流版に対応付け、監査から除外しないようにしています。

```sh
docker run --rm --user root \
  -v /home/pm/workspace/swb-rl-deployment/swb-rl:/deploy:ro \
  swb-rl-api:local sh -c \
  'pip install --quiet --no-cache-dir pip-audit && python /deploy/audit_python.py'
```

対戦の通し検証は新しい対戦を作成するため、他のブラウザでプレイ中に実行しないでください。

```sh
python3 swb-rl/smoke_api.py --url http://127.0.0.1:8765
```

アプリ側の日本語資料は `docs/japanese_index.md`、画面の検証は `docs/japanese_ui_verification.md` が入口です。
初回公開・公開停止・依存修正・移行時点の記録は [VERIFICATION.md](VERIFICATION.md) と [SECURITY.md](SECURITY.md) に保持しています。
公開fork削除とprivateリポジトリの正式名への改名は、以前からの権限承認待ちのままです。

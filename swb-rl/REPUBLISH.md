# 日本語版の公開再開・検証記録 — 2026-12-15

## 公開状態

ユーザーから公開再開の依頼を受け、日本語化済みのprivateリポジトリの`main`を公開しました。

- URL： **https://swb-rl.jkdv1.net/**
- ソース：`nishimura-yuma77/swb-rl-private`、`main`、`c614ad968d6ddbe20eb630ed0f525314065b0c79`
- ソースの作業ツリー：差分なし、`origin/main`と一致。
- GitHubのリポジトリはprivateのまま。
- 本番は`compose.yaml`と`compose.production.yaml`を併用。API/UIはhealthy、自動再起動は`unless-stopped`。
- 通信は既存Docker nginxのHTTPS経由。アプリのポート8765/3018はループバック限定。

## 今回の確認結果

| 項目 | 結果 |
|---|---|
| npm依存 | Node 24.24.0コンテナでclean `npm ci --ignore-scripts`。`npm audit`の既知の脆弱性0件 |
| Python依存 | CPU版PyTorchを除外しない正規化監査で、既知の脆弱性0件 |
| 本番ビルド | 同じNodeコンテナで`npm test`（build＋SSR2件）成功 |
| lint | 成功 |
| 本番設定 | 本番Composeの検証成功、API/UIのhealthcheck成功 |
| nginx | `nginx -t`成功後にreload |
| 公開HTTPS | 正常なDNS・証明書検証でUI 200、health API 200 |
| HTTP | 301で同じホストのHTTPSへ転送 |
| 日本語 | HTMLの`lang=ja`、タイトル「SWB 対戦シミュレーター」、カード名・表示文言を確認 |
| 画像 | 公開ブラウザで画像の読み込み成功 |
| スマホ幅 | 公開ブラウザで390px・320px、PCの1440pxを確認。画面全体の横方向のはみ出しなし |
| モデル・デッキ | 6モデル・8デッキを取得、互換性警告なし |
| 既存サイト | `jkdv1.net`・`storybook.jkdv1.net`は200 |

公開への切り替え前に、同じ本番サービスをループバックの一時転送先で検証しました。
アプリの `simulator-ui/tests/japanese-browser.mjs` で、マリガン、4操作、AI応答、カード詳細、
履歴、接続・入力・履歴取得・再対戦の失敗表示、フォーカス復帰、Reduced Motion、
対戦完了まで成功。13ターンでAIの勝利となり、page error／failed requestはありませんでした。
検証用対戦IDは`20261215T204640920944Z-eea53ad6`です。

切り替え前に新しい対戦を用意し、公開先では閲覧だけを検証しました。公開後の検証は
対戦操作を送らず、モデル・デッキ・API・画像・日本語表示・画面幅を確認しています。
公開確認時の対戦IDは`20261215T204705340581Z-ab86d5ce`です。

スクリーンショットはローカルの以下に保存しています。

- ループバックの通し検証：`/tmp/opencode/swb-browser/republish/`
- 公開先の表示確認：`/tmp/opencode/swb-browser/republish-public/1440.png`、`390.png`、`320.png`

一時検証proxyは削除し、本番API/UIは継続稼働させています。
nginxのreload直後の最初の確認は旧workerから410を受けましたが、その後の再確認と
公開ブラウザ検証では200となっています。

## 検証範囲

今回は配信設定の変更で、アプリコード・DB・カードルール・モデルは変更していません。
コード変更時に実行済みのPython全体テスト（3064件、既存の研究資料パス起因の6エラー）は
再実行していません。スクリーンリーダー実機、Chromium以外、スマートフォン実機は未確認です。
依存監査の0件はnpm/PyPIの既知advisoryに対する結果で、OSの全パッケージを監査したものではありません。

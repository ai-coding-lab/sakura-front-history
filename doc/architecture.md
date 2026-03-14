# アーキテクチャドキュメント

## ディレクトリ構成

```
sakura-front-history/
├── PROMPT.md                 # 要求仕様
├── README.md                 # プロジェクト概要
├── CONVERSATION.md           # 対話ログ
├── Dockerfile                # 本番用イメージ定義
├── Dockerfile.scraper        # データ取得用イメージ
├── docker-compose.yml        # コンテナ構成
├── nginx.conf                # nginx設定
├── doc/                      # ドキュメント
│   └── architecture.md       # 本ファイル
├── scripts/                  # ユーティリティスクリプト
│   └── scrape_sakura_data.py # 気象庁データスクレイピング
└── src/                      # ソースコード
    ├── index.html            # メインページ
    ├── app.js                # アプリケーションロジック
    ├── summary.html          # 動画用サマリーページ
    └── sakura-data.json      # 桜データ（生成物）
```

## 使用ライブラリ一覧

| ライブラリ | バージョン | 用途 |
|-----------|-----------|------|
| Leaflet.js | 1.9.4 | インタラクティブ地図表示 |
| 地理院タイル | - | 日本の地図タイル提供 |

フロントエンドはバニラJavaScriptで実装。

## コンテナレベルのデータフロー

```mermaid
graph LR
    subgraph External
        JMA[気象庁サイト]
    end

    subgraph Docker
        Scraper[scraper<br/>Python]
        App[app<br/>nginx:8888]
    end

    subgraph Browser
        Client[ブラウザ]
    end

    JMA -->|HTML| Scraper
    Scraper -->|JSON| App
    App -->|HTTP:8888| Client
```

### コンテナ構成

| サービス | ベースイメージ | ポート | 役割 |
|---------|--------------|--------|------|
| app | nginx:alpine | 8888:80 | 静的ファイル配信 |
| scraper | python:3.11-slim | - | データ取得（1回のみ） |

## モジュールレベルのデータフロー

```mermaid
graph TB
    subgraph HTML/CSS
        Index[index.html]
        Styles[CSS Styles]
    end

    subgraph JavaScript
        App[app.js]
        State[Global State]
        Map[Map Module]
        Markers[Markers Module]
        Animation[Animation Loop]
        Petals[Petals Canvas]
    end

    subgraph Data
        JSON[(sakura-data.json)]
    end

    subgraph External
        Leaflet[Leaflet.js]
        Tiles[地理院タイル]
    end

    Index --> App
    App --> State
    State --> Map
    State --> Markers
    State --> Animation
    State --> Petals

    JSON --> App
    Leaflet --> Map
    Tiles --> Map

    Animation --> Markers
    Animation --> Petals
```

## 状態遷移図

```mermaid
stateDiagram-v2
    [*] --> Loading: ページ読み込み

    Loading --> Ready: データ読み込み完了
    Loading --> Error: 読み込み失敗

    Ready --> Playing: 再生ボタン押下
    Playing --> Paused: 一時停止押下
    Paused --> Playing: 再生ボタン押下
    Playing --> Ready: リセット押下
    Paused --> Ready: リセット押下
    Playing --> Ready: 再生完了（5月末到達）

    Ready --> Ready: 年変更
    Paused --> Paused: 年変更

    state Playing {
        [*] --> Animating
        Animating --> UpdateDate: 1/speed 秒経過
        UpdateDate --> UpdateMarkers
        UpdateMarkers --> SpawnPetals
        SpawnPetals --> DrawPetals
        DrawPetals --> Animating
    }
```

## データ構造

### sakura-data.json

```javascript
{
  "stations": [
    {
      "id": "東京",
      "name": "東京",
      "lat": 35.6895,
      "lng": 139.6917
    }
    // ... 約100地点
  ],
  "records": {
    "2025": {
      "東京": {
        "bloom": "03-21",      // 開花日 (MM-DD)
        "fullBloom": "03-28"  // 満開日 (MM-DD)
      }
      // ... 各地点
    }
    // ... 1953年〜2025年
  }
}
```

### マーカー状態

| 状態 | 条件 | 色 |
|------|------|-----|
| waiting | 現在日付 < 開花日 | #aaaaaa（グレー） |
| blooming | 開花日 ≤ 現在日付 < 満開日 | #ffb7c5（薄ピンク） |
| fullBloom | 満開日 ≤ 現在日付 | #ff69b4（濃いピンク） |

## アニメーション仕様

| パラメータ | 値 |
|-----------|-----|
| 再生速度 | 1日/秒、3日/秒、7日/秒 |
| 再生範囲 | 1月1日〜5月31日 |
| 花びら最大数 | 200個 |
| 花びら生成 | 満開地点から2個/フレーム |

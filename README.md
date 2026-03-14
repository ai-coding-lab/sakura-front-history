# Sakura Front History / 桜前線ヒストリー

過去70年分（1953年〜2025年）の桜の開花日・満開日データを地図上にアニメーション表示し、桜前線の北上を可視化するWebアプリケーション。

A web application that visualizes cherry blossom front progression across Japan using 70 years of historical data (1953-2025).

## Features / 機能

- 日本地図上に約100地点の気象庁観測地点をマーカー表示
- 年を選択して桜前線の進行をアニメーション再生
- マーカーの色で開花状態を表示（未開花→開花→満開）
- 満開地点から桜吹雪エフェクト
- 再生速度の調整（1日/秒、3日/秒、7日/秒）
- レスポンシブ対応（縦長画面対応）

## Quick Start / クイックスタート

```bash
docker compose up -d
```

http://localhost:8888 でアクセス

## Data Source / データソース

- 気象庁「さくらの開花・満開データ」
  - https://www.data.jma.go.jp/sakura/data/

## Tech Stack / 技術スタック

- HTML / CSS / JavaScript (Vanilla)
- Leaflet.js (地図表示)
- 地理院タイル (地図タイル)
- Docker / nginx

## License

MIT

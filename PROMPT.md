# 要求仕様: 桜前線ヒストリー

## 概要

過去70年分（1953年〜）の桜の開花日・満開日データを地図上にアニメーション表示し、桜前線の北上を可視化するWebアプリを作成

## 目的

- 桜前線の季節的な動きを視覚的に体験
- 年ごとの開花時期の違いを比較
- 気象庁の公開データを活用したデータ可視化のデモ

## 機能要件

### 必須機能

1. 日本地図の表示
   - 都道府県の境界線を表示
   - 気象庁の観測地点（約60地点）をマーカー表示
   - ズーム・パン操作に対応

2. 桜前線のアニメーション表示
   - 年を選択して再生
   - 日付の進行に合わせてマーカーの色が変化
     - 未開花: グレー
     - 開花済み: ピンク
     - 満開: 濃いピンク / 桜色
   - 現在の日付を画面に表示

3. 年の選択
   - スライダーまたはドロップダウンで年を選択（1953〜2026）
   - 選択した年のデータを読み込み

4. 再生コントロール
   - 再生 / 一時停止
   - 再生速度の調整（1日/秒、3日/秒など）
   - リセット（3月1日に戻る）

### 追加機能（実装優先度順）

1. 年の比較モード
   - 2つの年を並べて同時再生
   - 開花時期の違いを視覚的に比較

2. 統計情報の表示
   - 平年値との差（早い/遅い）
   - 最も早く開花した地点
   - 全国の開花完了日

3. 地点別の時系列グラフ
   - クリックで地点を選択
   - 過去70年分の開花日をグラフ表示
   - 温暖化傾向の可視化

4. 桜吹雪エフェクト
   - 満開地点から花びらが舞う演出

## データソース

### 気象庁 さくらの開花・満開データ

- 開花日: https://www.data.jma.go.jp/sakura/data/sakura_kaika.html
- 満開日: https://www.data.jma.go.jp/sakura/data/sakura_mankai.html
- 過去データ: https://www.data.jma.go.jp/sakura/data/sakura003_00.html

### データ形式

気象庁のHTMLテーブルから以下の情報を抽出してJSONに変換:

```javascript
// 桜データの構造
const sakuraData = {
  stations: [
    { id: "tokyo", name: "東京", lat: 35.6895, lng: 139.6917 },
    { id: "osaka", name: "大阪", lat: 34.6937, lng: 135.5023 },
    // ... 約60地点
  ],
  records: {
    "2026": {
      "tokyo": { bloom: "03-21", fullBloom: "03-28" },
      "osaka": { bloom: "03-23", fullBloom: "03-30" },
      // ...
    },
    "2025": { /* ... */ },
    // ... 1953年まで
  }
};
```

### データ準備

1. 気象庁のHTMLをスクレイピングしてJSONに変換（事前処理）
2. 観測地点の緯度経度は別途用意（気象台の位置）
3. 静的JSONファイルとしてホスティング

## 非機能要件

- 対応ブラウザ: Chrome最新版
- レスポンシブ対応（縦長画面 9:16 を考慮）
- ホスト側の8888番ポートで接続

## 技術指定

### フロントエンド

- HTML / CSS / JavaScript（バニラJS）
- 地図ライブラリ: Leaflet.js
- アニメーション: requestAnimationFrame または setInterval

### 地図タイル

- OpenStreetMap または地理院タイル（淡色）
- 日本全体が見える初期表示

### マーカーの実装

```javascript
// カスタムマーカー（桜アイコン）
const sakuraIcon = L.divIcon({
  className: 'sakura-marker',
  html: '<div class="sakura-circle"></div>',
  iconSize: [20, 20]
});

// 状態に応じた色変更
function updateMarkerColor(marker, status) {
  const colors = {
    waiting: '#888888',    // 未開花
    blooming: '#FFB7C5',   // 開花
    fullBloom: '#FF69B4'   // 満開
  };
  marker.setStyle({ fillColor: colors[status] });
}
```

## UI/UXガイドライン

- 春らしい明るいテーマ（淡いピンク、白、緑）
- 桜のマーカーは視認性を確保（濃いピンク）
- コントロールパネルは画面下部に配置
- 現在再生中の日付を大きく表示
- 年の選択UIは直感的に操作できるスライダー推奨

## 参考

- 気象庁 さくらの開花: https://www.data.jma.go.jp/sakura/data/
- Leaflet.js: https://leafletjs.com/
- 桜前線の仕組み: https://ja.wikipedia.org/wiki/%E6%A1%9C%E5%89%8D%E7%B7%9A

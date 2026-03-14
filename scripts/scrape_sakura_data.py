#!/usr/bin/env python3
"""
Scrape cherry blossom data from Japan Meteorological Agency website
and convert to JSON format.
"""

import json
import re
import time
from urllib.request import urlopen

# Station coordinates (approximate locations of JMA observation points)
STATION_COORDS = {
    "稚内": {"lat": 45.4153, "lng": 141.6731},
    "留萌": {"lat": 43.9412, "lng": 141.6369},
    "旭川": {"lat": 43.7709, "lng": 142.3649},
    "網走": {"lat": 44.0206, "lng": 144.2736},
    "札幌": {"lat": 43.0621, "lng": 141.3544},
    "岩見沢": {"lat": 43.1961, "lng": 141.7758},
    "帯広": {"lat": 42.9170, "lng": 143.2044},
    "釧路": {"lat": 42.9850, "lng": 144.3814},
    "根室": {"lat": 43.3308, "lng": 145.5872},
    "室蘭": {"lat": 42.3150, "lng": 140.9739},
    "浦河": {"lat": 42.1647, "lng": 142.7658},
    "江差": {"lat": 41.8678, "lng": 140.1300},
    "函館": {"lat": 41.7686, "lng": 140.7289},
    "倶知安": {"lat": 42.9011, "lng": 140.7575},
    "紋別": {"lat": 44.3536, "lng": 143.3553},
    "広尾": {"lat": 42.2856, "lng": 143.3150},
    "青森": {"lat": 40.8244, "lng": 140.7400},
    "八戸": {"lat": 40.5122, "lng": 141.4886},
    "秋田": {"lat": 39.7186, "lng": 140.1025},
    "盛岡": {"lat": 39.7036, "lng": 141.1525},
    "宮古": {"lat": 39.6414, "lng": 141.9469},
    "酒田": {"lat": 38.9147, "lng": 139.8361},
    "山形": {"lat": 38.2553, "lng": 140.3397},
    "新庄": {"lat": 38.7633, "lng": 140.3031},
    "仙台": {"lat": 38.2682, "lng": 140.8694},
    "福島": {"lat": 37.7503, "lng": 140.4675},
    "白河": {"lat": 37.1247, "lng": 140.2119},
    "小名浜": {"lat": 36.9444, "lng": 140.9028},
    "輪島": {"lat": 37.3906, "lng": 136.8992},
    "相川": {"lat": 38.0317, "lng": 138.2444},
    "新潟": {"lat": 37.9022, "lng": 139.0236},
    "金沢": {"lat": 36.5944, "lng": 136.6256},
    "富山": {"lat": 36.6953, "lng": 137.2114},
    "長野": {"lat": 36.6513, "lng": 138.1810},
    "高田": {"lat": 37.1167, "lng": 138.2361},
    "宇都宮": {"lat": 36.5550, "lng": 139.8825},
    "福井": {"lat": 36.0653, "lng": 136.2217},
    "高山": {"lat": 36.1461, "lng": 137.2519},
    "松本": {"lat": 36.2380, "lng": 137.9719},
    "前橋": {"lat": 36.3906, "lng": 139.0603},
    "熊谷": {"lat": 36.1472, "lng": 139.3886},
    "水戸": {"lat": 36.3419, "lng": 140.4469},
    "敦賀": {"lat": 35.6453, "lng": 136.0556},
    "岐阜": {"lat": 35.4232, "lng": 136.7606},
    "名古屋": {"lat": 35.1815, "lng": 136.9066},
    "飯田": {"lat": 35.5147, "lng": 137.8219},
    "甲府": {"lat": 35.6642, "lng": 138.5683},
    "銚子": {"lat": 35.7347, "lng": 140.8267},
    "津": {"lat": 34.7303, "lng": 136.5086},
    "浜松": {"lat": 34.7108, "lng": 137.7261},
    "静岡": {"lat": 34.9756, "lng": 138.3828},
    "東京": {"lat": 35.6895, "lng": 139.6917},
    "尾鷲": {"lat": 34.0711, "lng": 136.1919},
    "横浜": {"lat": 35.4437, "lng": 139.6380},
    "館山": {"lat": 34.9994, "lng": 139.8675},
    "大島": {"lat": 34.7833, "lng": 139.3500},
    "三宅島": {"lat": 34.0789, "lng": 139.4806},
    "八丈島": {"lat": 33.1139, "lng": 139.7939},
    "西郷": {"lat": 36.2103, "lng": 133.3269},
    "松江": {"lat": 35.4722, "lng": 133.0506},
    "米子": {"lat": 35.4283, "lng": 133.3308},
    "鳥取": {"lat": 35.5011, "lng": 134.2351},
    "豊岡": {"lat": 35.5439, "lng": 134.8208},
    "舞鶴": {"lat": 35.4414, "lng": 135.3264},
    "浜田": {"lat": 34.8997, "lng": 132.0681},
    "京都": {"lat": 35.0116, "lng": 135.7681},
    "彦根": {"lat": 35.2764, "lng": 136.2519},
    "広島": {"lat": 34.3853, "lng": 132.4553},
    "呉": {"lat": 34.2492, "lng": 132.5653},
    "岡山": {"lat": 34.6617, "lng": 133.9350},
    "神戸": {"lat": 34.6913, "lng": 135.1830},
    "大阪": {"lat": 34.6937, "lng": 135.5023},
    "洲本": {"lat": 34.3500, "lng": 134.8917},
    "和歌山": {"lat": 34.2261, "lng": 135.1675},
    "潮岬": {"lat": 33.4386, "lng": 135.7561},
    "奈良": {"lat": 34.6851, "lng": 135.8328},
    "松山": {"lat": 33.8417, "lng": 132.7656},
    "高松": {"lat": 34.3403, "lng": 134.0433},
    "宇和島": {"lat": 33.2236, "lng": 132.5606},
    "多度津": {"lat": 34.2728, "lng": 133.7522},
    "高知": {"lat": 33.5597, "lng": 133.5311},
    "宿毛": {"lat": 32.9353, "lng": 132.7244},
    "徳島": {"lat": 34.0658, "lng": 134.5594},
    "下関": {"lat": 33.9508, "lng": 130.9422},
    "厳原": {"lat": 34.2019, "lng": 129.2878},
    "福岡": {"lat": 33.5903, "lng": 130.4017},
    "佐賀": {"lat": 33.2494, "lng": 130.2988},
    "大分": {"lat": 33.2382, "lng": 131.6126},
    "日田": {"lat": 33.3217, "lng": 130.9414},
    "福江": {"lat": 32.6883, "lng": 128.8419},
    "長崎": {"lat": 32.7503, "lng": 129.8777},
    "熊本": {"lat": 32.7898, "lng": 130.7417},
    "延岡": {"lat": 32.5822, "lng": 131.6628},
    "鹿児島": {"lat": 31.5969, "lng": 130.5571},
    "宮崎": {"lat": 31.9111, "lng": 131.4239},
    "屋久島": {"lat": 30.3869, "lng": 130.6586},
    "種子島": {"lat": 30.7269, "lng": 130.9978},
    "名瀬": {"lat": 28.3772, "lng": 129.4953},
    "与那国島": {"lat": 24.4683, "lng": 123.0028},
    "石垣島": {"lat": 24.3336, "lng": 124.1556},
    "宮古島": {"lat": 24.8056, "lng": 125.2811},
    "久米島": {"lat": 26.3383, "lng": 126.8006},
    "那覇": {"lat": 26.2124, "lng": 127.6809},
    "名護": {"lat": 26.5917, "lng": 127.9772},
    "西表島": {"lat": 24.3897, "lng": 123.7656},
    "南大東島": {"lat": 25.8294, "lng": 131.2328},
    "南大東": {"lat": 25.8294, "lng": 131.2328},
    "父島": {"lat": 27.0914, "lng": 142.1928},
}


def fetch_page(url):
    """Fetch HTML content from URL."""
    print(f"Fetching: {url}")
    try:
        with urlopen(url, timeout=30) as response:
            content = response.read()
            # Try different encodings
            for encoding in ['utf-8', 'shift_jis', 'euc-jp']:
                try:
                    return content.decode(encoding)
                except UnicodeDecodeError:
                    continue
            return content.decode('utf-8', errors='replace')
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def extract_pre_content(html):
    """Extract content from <pre> tags."""
    match = re.search(r'<pre>(.*?)</pre>', html, re.DOTALL)
    if match:
        return match.group(1)
    return ""


def parse_pre_data(pre_content, years):
    """Parse the pre-formatted data."""
    data = {}
    lines = pre_content.strip().split('\n')

    for line in lines:
        # Skip header lines
        if '地点名' in line or '月 日' in line or not line.strip():
            continue

        # Clean the line
        line = line.strip()
        if not line:
            continue

        # Check if line starts with a station name (Japanese characters)
        # Station names are at the beginning, followed by optional * and spaces
        match = re.match(r'^([^\s\d\-]+)\s*\*?\s+(.+)$', line)
        if not match:
            continue

        station_name = match.group(1).strip()
        data_part = match.group(2)

        # Skip if station name contains header-like text
        if '代替種目' in station_name or '平年値' in station_name:
            continue

        # Parse the date columns
        # Each date is in "M D" format (month day) or "-"
        # Split by multiple spaces or specific patterns
        # The pattern is: dates for each year, then 平年値, then 代替種目

        # Use regex to find all date patterns or dashes
        date_pattern = r'(\d+\s+\d+|-|欠測|\d+月\s*\d+日)'
        dates = re.findall(date_pattern, data_part)

        # We should have at least as many dates as years
        station_data = {}
        for i, date_str in enumerate(dates):
            if i >= len(years):
                break  # Past the year columns

            if date_str == '-' or date_str == '欠測':
                continue

            # Parse date
            date_str = date_str.replace('月', ' ').replace('日', '').strip()
            parts = date_str.split()
            if len(parts) >= 2:
                try:
                    month = int(parts[0])
                    day = int(parts[1].replace('#', ''))  # Remove # suffix
                    station_data[str(years[i])] = f"{month:02d}-{day:02d}"
                except ValueError:
                    continue

        if station_data:
            # Normalize station name
            station_name = station_name.replace('*', '').strip()
            data[station_name] = station_data

    return data


def parse_historical_page(html_content, start_year, end_year):
    """Parse historical data page and return station->year->date mapping."""
    if not html_content:
        return {}

    pre_content = extract_pre_content(html_content)
    if not pre_content:
        return {}

    years = list(range(start_year, end_year + 1))
    return parse_pre_data(pre_content, years)


def scrape_all_data():
    """Scrape all sakura data from JMA website."""
    base_url = "https://www.data.jma.go.jp/sakura/data/"

    # Page definitions: (filename_suffix, start_year, end_year)
    pages = [
        ("00", 1953, 1960),
        ("01", 1961, 1970),
        ("02", 1971, 1980),
        ("03", 1981, 1990),
        ("04", 1991, 2000),
        ("05", 2001, 2010),
        ("06", 2011, 2020),
        ("07", 2021, 2025),
    ]

    bloom_data = {}  # station -> year -> date
    full_bloom_data = {}

    for suffix, start_year, end_year in pages:
        # Bloom data
        bloom_url = f"{base_url}sakura003_{suffix}.html"
        html = fetch_page(bloom_url)
        if html:
            page_data = parse_historical_page(html, start_year, end_year)
            for station, years_data in page_data.items():
                if station not in bloom_data:
                    bloom_data[station] = {}
                bloom_data[station].update(years_data)
        time.sleep(0.5)  # Be polite to the server

        # Full bloom data
        full_bloom_url = f"{base_url}sakura004_{suffix}.html"
        html = fetch_page(full_bloom_url)
        if html:
            page_data = parse_historical_page(html, start_year, end_year)
            for station, years_data in page_data.items():
                if station not in full_bloom_data:
                    full_bloom_data[station] = {}
                full_bloom_data[station].update(years_data)
        time.sleep(0.5)

    return bloom_data, full_bloom_data


def build_json_structure(bloom_data, full_bloom_data):
    """Build the final JSON structure."""
    # Build stations list
    stations = []
    all_station_names = set(list(bloom_data.keys()) + list(full_bloom_data.keys()))

    for station_name in sorted(all_station_names):
        # Get coordinates
        coords = STATION_COORDS.get(station_name, None)
        if coords is None:
            print(f"Warning: No coordinates for station '{station_name}'")
            coords = {"lat": 35.0, "lng": 135.0}

        stations.append({
            "id": station_name,
            "name": station_name,
            "lat": coords["lat"],
            "lng": coords["lng"]
        })

    # Build records by year
    records = {}
    all_years = set()

    for station_name in bloom_data:
        all_years.update(bloom_data[station_name].keys())
    for station_name in full_bloom_data:
        all_years.update(full_bloom_data[station_name].keys())

    for year in sorted(all_years):
        year_data = {}
        for station in stations:
            station_name = station["id"]
            bloom = bloom_data.get(station_name, {}).get(year)
            full_bloom = full_bloom_data.get(station_name, {}).get(year)

            if bloom or full_bloom:
                year_data[station_name] = {}
                if bloom:
                    year_data[station_name]["bloom"] = bloom
                if full_bloom:
                    year_data[station_name]["fullBloom"] = full_bloom

        if year_data:
            records[year] = year_data

    return {
        "stations": stations,
        "records": records
    }


def main():
    print("Starting sakura data scraping...")

    bloom_data, full_bloom_data = scrape_all_data()

    print(f"\nScraped bloom data for {len(bloom_data)} stations")
    print(f"Scraped full bloom data for {len(full_bloom_data)} stations")

    result = build_json_structure(bloom_data, full_bloom_data)

    print(f"\nTotal stations: {len(result['stations'])}")
    print(f"Total years: {len(result['records'])}")

    # Save to file
    output_path = "/app/src/sakura-data.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\nData saved to {output_path}")

    # Print sample
    if result['records']:
        sample_year = list(result['records'].keys())[-1]
        print(f"\nSample data for {sample_year}:")
        sample = result['records'][sample_year]
        for station, data in list(sample.items())[:5]:
            print(f"  {station}: {data}")


if __name__ == "__main__":
    main()

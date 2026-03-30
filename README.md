# 📈 My First Data Engineering Project — US Stock Market

> Hello Guys, Welcome to My First DE Project!  
> In this project I will create an **extraction, storage and BI system** for stock data.  
> The project will focus on the **US stock market** — I will expand to other markets later. I hope you will accompany me! 🚀

---

## 📑 Table of Contents

- [A. Data Source And Design](#a-data-source-and-design)
  - [I. API Detail](#i-api-detail)
  - [II. Extract from JSON](#ii-extract-from-json)
  - [III. ERD](#iii-erd)
  - [IV. Star Schema](#iv-star-schema)
  - [V. ETL Architecture](#v-etl-architecture)

---

## A. Data Source And Design

### I. API Detail

Đầu tiên chúng ta hãy cùng xem qua các API được sử dụng trong dự án.

---

#### 1. 🏛️ sec-api.io

**Mục đích:** Truy xuất danh sách các công ty hiện đang có mặt trên các thị trường chứng khoán **NYSE, NASDAQ, NYSEMKT (AMEX)** và **BATS**.

| Thông tin | Chi tiết |
|---|---|
| Tần suất extract | Mỗi tháng |
| Số lần gọi mỗi đợt | 4 lần (NYSE, NASDAQ, NYSEMKT, BATS) |
| Giới hạn | ⚠️ Chỉ có **100 lần extract** |

**Tham số API:**

| Tham số | Mô tả |
|---|---|
| `exchange_name` | Tên của thị trường chứng khoán cần trích xuất |
| `api_key` | Khóa API để xác thực yêu cầu |

**Cấu trúc JSON trả về:**

| Thuộc tính | Mô tả |
|---|---|
| `name` | Tên công ty |
| `ticker` | Ký hiệu cổ phiếu (VD: `AAPL`, `MSFT`) |
| `cik` | Mã CIK do SEC cấp |
| `cusip` | Số định danh chứng khoán CUSIP |
| `exchange` | Sàn giao dịch (VD: `NASDAQ`) |
| `isDelisted` | Boolean — cổ phiếu có bị hủy niêm yết không |
| `category` | Loại cổ phiếu (VD: Cổ phiếu thường nội địa, ADR) |
| `sector` | Ngành (VD: Dịch vụ Tài chính, Chăm sóc sức khỏe) |
| `industry` | Ngành cụ thể (VD: Ngân hàng, Công nghệ sinh học) |
| `sic` | Mã phân loại ngành tiêu chuẩn SIC |
| `sicSector` | Mô tả ngành theo mã SIC |
| `sicIndustry` | Ngành cụ thể theo mã SIC |
| `famaSector` | Ngành theo mô hình Fama-French |
| `famaIndustry` | Ngành cụ thể theo mô hình Fama-French |
| `currency` | Đơn vị tiền tệ giao dịch (VD: `USD`, `EUR`) |
| `location` | Địa điểm trụ sở công ty |
| `id` | Định danh duy nhất của công ty |

**Kế hoạch tương lai:**
- Cập nhật thuộc tính `isDelisted` khi có thay đổi
- Thêm công ty mới khi được niêm yết trên sàn

---

#### 2. 🌍 Alpha Vantage API — Market Status

**Mục đích:** Truy xuất danh sách các thị trường chứng khoán trên toàn thế giới.

| Thông tin | Chi tiết |
|---|---|
| Tần suất extract | Mỗi tháng (có thể ít hơn vì dữ liệu ít thay đổi) |
| Chiến lược cập nhật | Overwrite toàn bộ |

**Tham số API:**

| Tham số | Giá trị |
|---|---|
| `function` | `MARKET_STATUS` |
| `apikey` | Khóa API xác thực |

**Cấu trúc JSON trả về:**

| Thuộc tính | Mô tả |
|---|---|
| `market_type` | Loại thị trường (VD: `Equity`) |
| `region` | Khu vực (VD: Hoa Kỳ, Canada, Vương quốc Anh) |
| `primary_exchanges` | Các sàn giao dịch chính của khu vực |
| `local_open` | Thời gian mở cửa địa phương |
| `local_close` | Thời gian đóng cửa địa phương |
| `current_status` | Trạng thái hiện tại *(bỏ qua)* |

---

#### 3. 📰 Alpha Vantage API — News Sentiment

**Mục đích:** Truy xuất tin tức thị trường và phân tích **sentiment** từ các nguồn tin tài chính hàng đầu toàn cầu.

| Thông tin | Chi tiết |
|---|---|
| Tần suất extract | Cuối mỗi ngày giao dịch |
| Phạm vi | Tất cả bài viết trong ngày tại thị trường Mỹ |
| Bắt đầu từ | Tháng 1 năm 2024 |

**Tham số API:**

| Tham số | Giá trị / Mô tả |
|---|---|
| `function` | `NEWS_SENTIMENT` |
| `tickers` | Mã cổ phiếu cần lọc (VD: `IBM`, `COIN,CRYPTO:BTC`) |
| `topics` | Chủ đề quan tâm (sử dụng tất cả — xem danh sách bên dưới) |
| `time_from` | Từ tháng 1/2024, định dạng `YYYYMMDDTHHMM` |
| `time_to` | Kết thúc phạm vi thời gian |
| `sort` | `LATEST` |
| `limit` | `1000` |
| `apikey` | Khóa API xác thực |

**Danh sách Topics được sử dụng:**

| Topic | Mã |
|---|---|
| Blockchain | `blockchain` |
| Earnings | `earnings` |
| IPO | `ipo` |
| Mergers & Acquisitions | `mergers_and_acquisitions` |
| Financial Markets | `financial_markets` |
| Economy - Fiscal Policy | `economy_fiscal` |
| Economy - Monetary Policy | `economy_monetary` |
| Economy - Macro | `economy_macro` |
| Energy & Transportation | `energy_transportation` |
| Finance | `finance` |
| Life Sciences | `life_sciences` |
| Manufacturing | `manufacturing` |
| Real Estate & Construction | `real_estate` |
| Retail & Wholesale | `retail_wholesale` |
| Technology | `technology` |

**Cấu trúc JSON trả về:**

| Thuộc tính | Mô tả |
|---|---|
| `title` | Tiêu đề bài viết |
| `url` | Đường dẫn bài viết |
| `time_published` | Thời gian xuất bản |
| `authors` | Tác giả |
| `summary` | Tóm tắt nội dung |
| `source` | Nguồn cung cấp |
| `source_domain` | Tên miền nguồn |
| `topics[].topic` | Chủ đề liên quan |
| `topics[].relevance_score` | Điểm liên quan đến chủ đề |
| `overall_sentiment_score` | Điểm sentiment tổng thể |
| `overall_sentiment_label` | Nhãn sentiment tổng thể |
| `ticker_sentiment[].ticker` | Mã cổ phiếu được đề cập |
| `ticker_sentiment[].relevance_score` | Độ liên quan với cổ phiếu |
| `ticker_sentiment[].ticker_sentiment_score` | Điểm sentiment của cổ phiếu |
| `ticker_sentiment[].ticker_sentiment_label` | Nhãn sentiment của cổ phiếu |

**Bảng phân loại Sentiment Score:**

| Score (x) | Label |
|---|---|
| x ≤ -0.35 | 🔴 Bearish |
| -0.35 < x ≤ -0.15 | 🟠 Somewhat-Bearish |
| -0.15 < x < 0.15 | ⚪ Neutral |
| 0.15 ≤ x < 0.35 | 🟡 Somewhat-Bullish |
| x ≥ 0.35 | 🟢 Bullish |

> **Relevance Score:** 0 < x ≤ 1 — điểm càng cao thì bài viết càng liên quan.

---

#### 4. 📊 Polygon

**Mục đích:** Truy xuất giá **OHLC** (Open, High, Low, Close) và khối lượng giao dịch hàng ngày của toàn bộ thị trường chứng khoán Mỹ.

| Thông tin | Chi tiết |
|---|---|
| Tần suất extract | Đầu mỗi ngày (dữ liệu hôm trước) |
| Phạm vi | Toàn bộ cổ phiếu đang giao dịch tại Mỹ |
| Giới hạn | ⚠️ **5 API calls/phút** (gói free) |

**Tham số API:**

| Tham số | Mô tả |
|---|---|
| `date` | Ngày cần truy xuất dữ liệu |
| `adjusted` | `true` (giá đã điều chỉnh) hoặc `false` (giá gốc) → **2 bảng giá** |
| `apikey` | Khóa API xác thực |

**Cấu trúc JSON trả về:**

| Thuộc tính | Mô tả |
|---|---|
| `T` | Mã cổ phiếu |
| `o` | Giá mở cửa |
| `h` | Giá cao nhất |
| `l` | Giá thấp nhất |
| `c` | Giá đóng cửa |
| `v` | Khối lượng giao dịch |

---

### II. Extract from JSON

#### 1. Extract

Dữ liệu từ các API được xử lý và insert vào **Data Staging** theo các bảng sau:

| Bảng | Các trường chính |
|---|---|
| **Bảng khu vực** | `region`, `local_open`, `local_close` |
| **Bảng thị trường** | `primary_exchanges`, `region` |
| **Bảng giao dịch hằng ngày** | `symbol`, `open`, `high`, `low`, `close`, `volume` |
| **Bảng thông tin công ty** | `name`, `ticker`, `exchange`, `isDelisted`, `category`, `sector`, `industry`, `sic`, `currency`, `location`, `id` |
| **Bảng bài báo** | `title`, `url`, `time_published`, `authors`, `summary`, `source`, `source_domain`, `overall_sentiment_score`, `overall_sentiment_label` |
| **Bảng topics** | `topic` |
| **Bảng bài báo ↔ topic** | `news`, `topic`, `relevance_score` |
| **Bảng bài báo ↔ cổ phiếu** | `news`, `ticker`, `relevance_score`, `ticker_sentiment_score`, `ticker_sentiment_label` |

---

#### 2. Estimate — Ước tính dữ liệu theo 4Vs

##### 📦 Volume (Khối lượng)

| Nguồn dữ liệu | Dung lượng/dòng | Số dòng/ngày | Dung lượng/ngày |
|---|---|---|---|
| Bảng giao dịch hằng ngày | ~0.1 KB | 10,400 | ~1,040 KB |
| Bảng bài báo + Fact Table | ~1.5 KB | 1,000 | ~15,000 KB |
| **Tổng** | | | **~15.66 MB/ngày** |

| Khoảng thời gian | Dung lượng ước tính |
|---|---|
| 1 ngày | ~15.66 MB |
| 1 tháng | ~469.92 MB |
| 1 năm | **~5.5 GB** |

##### ⚡ Velocity (Tốc độ)

- **Giao dịch cổ phiếu:** Hàng triệu giao dịch mỗi giây trên các sàn toàn cầu, cần xử lý gần thời gian thực.
- **Tin tức & dữ liệu tài chính:** Liên tục cập nhật — bài báo, báo cáo, phân tích, cần xử lý nhanh để hỗ trợ quyết định đầu tư.

##### 🎨 Variety (Đa dạng)

- **Dữ liệu giá:** OHLC theo thời gian thực và lịch sử, khối lượng giao dịch, biến động giá.
- **Dữ liệu thị trường:** Chỉ số (VNIndex, VIX,...), tin tức công ty, báo cáo tài chính, bài báo đa chủ đề.

##### ✅ Veracity (Tính chính xác)

Dữ liệu được lấy từ các tổ chức uy tín:

| Nguồn | Mô tả |
|---|---|
| **SEC EDGAR** | Hệ thống thu thập & truy xuất tài liệu điện tử của Ủy ban Chứng khoán Hoa Kỳ (SEC) |
| **Alpha Vantage** | Nhà cung cấp API hàng đầu cho dữ liệu cổ phiếu, FX và tiền điện tử |
| **Polygon.io** | Cung cấp dữ liệu thị trường tài chính, hợp tác với Google, Microsoft, Goldman Sachs, Morgan Stanley |

---

### III. ERD

> Cấu trúc CSDL của **Data Staging** — nơi dữ liệu được extract vào trước khi xử lý và đưa vào Data Warehouse.

*(Sơ đồ ERD sẽ được bổ sung tại đây)*

---

### IV. Star Schema

*(Sơ đồ Star Schema sẽ được bổ sung tại đây)*

---

### V. ETL Architecture

*(Sơ đồ kiến trúc ETL sẽ được bổ sung tại đây)*

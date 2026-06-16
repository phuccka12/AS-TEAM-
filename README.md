# 🚀 AI Pre-Launch Risk Discovery & Multi-Agent Collaboration Platform (AS-Team)

Hệ thống đánh giá rủi ro khởi nghiệp trước khi ra mắt (Pre-Launch) kết hợp mạng lưới Multi-Agent cộng tác thông qua nền tảng đám mây **Band.ai** và lõi xử lý ngôn ngữ lớn **Groq Llama 3.3 70B**.

---

## 📌 Tổng Quan Dự Án

Khi một dự án Startup chuẩn bị ra mắt, việc đánh giá trước các rủi ro (Risk Discovery) đóng vai trò sống còn. Hệ thống này tự động hóa quá trình phản biện ý tưởng khởi nghiệp bằng cách giả lập một ban hội đồng gồm các Agent chuyên gia liên thông thời gian thực:

1. **Price Agent**: Đánh giá về rủi ro giá cả, rào cản chi phí và tâm lý học định giá.
2. **Trust Agent**: Đánh giá về an toàn bảo mật thông tin, quyền riêng tư dữ liệu và tuân thủ pháp lý (GDPR/HIPAA).
3. **Challenger Agent**: Phản biện các giả định chủ quan của nhà sáng lập (Founder), rào cản hành vi người dùng.
4. **Analyst Agent**: Thư ký tổng hợp lịch sử hội thoại, chấm điểm độ sẵn sàng ra mắt (Launch Readiness %) và phân tích mức độ giải quyết rủi ro.

---

## 🛠️ Kiến Trúc Hệ Thống

```mermaid
graph TD
    A[Founder Frontend - React/Vite] <-->|REST API / HTTP| B[Risk Discovery Orchestrator - FastAPI]
    B <-->|Jaccard / KB Search| C[(Local Knowledge Base - local_kb.json)]

    %% Mạng lưới WebSocket Band.ai
    D[Band.ai Cloud Room] <-->|WebSocket Connection| E[run_websocket_agents.py - Python 3.11]
    E <-->|Evaluate & Reevaluate| B

    %% Trí tuệ nhân tạo
    B <-->|Groq API - Llama 3.3 70B| F[Groq Cloud]
    B <-->|Fallback API - Gemini 1.5 Flash| G[Gemini AI Studio]
```

---

## 💻 Công Nghệ Sử Dụng

- **Frontend**: React.js, Vite, Vanilla CSS.
- **Backend Core**: FastAPI (Python 3.10/3.11).
- **Multi-Agent Runtime**: `thenvoi-sdk` (Đòi hỏi Python >=3.11).
- **Cognitive Engine**: Groq Cloud API (Llama 3.3 70B), Google GenAI SDK (Gemini 1.5 Flash - dự phòng).

---

## ⚙️ Hướng Dẫn Cài Đặt & Chạy Dự Án

### 1. Chuẩn Bị Môi Trường

- Cài đặt **Node.js** (để chạy Frontend).
- Cài đặt **Python 3.11** (để chạy WebSocket Agent SDK của Band).

---

### 2. Thiết Lập Backend (FastAPI & WebSocket Agents)

#### Bước A: Cài đặt thư viện & Tạo Môi trường ảo Python 3.11

Di chuyển vào thư mục `backend`, tạo môi trường ảo với Python 3.11:

- **Trên Windows PowerShell:**

  ```powershell
  cd backend
  C:\Users\admin\AppData\Local\Programs\Python\Python311\python.exe -m venv venv311
  ```

- **Trên macOS / zsh:**
  ```bash
  cd backend
  python3.11 -m venv venv311
  ```

Kích hoạt môi trường ảo vừa tạo:

- **Trên Windows PowerShell:**

  ```powershell
  .\venv311\Scripts\Activate.ps1
  ```

- **Trên macOS / zsh:**
  ```bash
  source venv311/bin/activate
  ```

Cài đặt tất cả dependencies từ `requirements.txt`:

```bash
pip install -r requirements.txt
```

#### Bước B: Cấu hình file `.env`

Tạo/mở file `backend/.env` và điền đầy đủ các thông tin chìa khóa:

```env
# 1. API Keys trí tuệ nhân tạo
GROQ_API_KEY=gsk_your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# 2. Định danh & Token của 4 con Agent lấy trên Band.ai
PRICE_AGENT_ID=your-price-agent-uuid-on-band
PRICE_AGENT_TOKEN=band_a_1781508509_xxxx

TRUST_AGENT_ID=your-trust-agent-uuid-on-band
TRUST_AGENT_TOKEN=band_a_1781508530_xxxx

CHALLENGER_AGENT_ID=your-challenger-agent-uuid-on-band
CHALLENGER_AGENT_TOKEN=band_a_1781508549_xxxx

ANALYST_AGENT_ID=your-analyst-agent-uuid-on-band
ANALYST_AGENT_TOKEN=band_a_1781508443_xxxx
```

#### Bước C: Khởi chạy Backend & Agents

1. **Chạy API Core (FastAPI)**:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
2. **Chạy Mạng Lưới Agent WebSocket (Luôn lắng nghe)**:
   Mở một Terminal khác (hãy nhớ kích hoạt `venv311`), di chuyển vào thư mục `backend` và chạy:
   ```bash
   python run_websocket_agents.py
   ```

---

### 3. Thiết Lập Frontend (React / Vite)

Di chuyển vào thư mục `frontend`:

```bash
cd ../frontend
npm install
npm run dev
```

Truy cập ứng dụng tại địa chỉ: **`http://localhost:5173`**.

---

## 🔄 Quy Trình Tranh Biện & Đánh Giá Ý Tưởng

1. **Submit Pitch**: Người dùng nhập thông tin startup và ý tưởng sản phẩm tại Frontend.
2. **Round 1 (Phản biện đầu vào)**:
   - Orchestrator đối chiếu thông tin với `local_kb.json` thông qua giải thuật Jaccard.
   - Sinh ra 3 Objection chính và kích hoạt 3 Agents (Price, Trust, Challenger).
   - Các Agent nhận tín hiệu và phản hồi lập luận lên phòng chat đám mây Band.ai.
3. **Round 2 (Founder Giải Trình)**:
   - Nhà sáng lập nhập phương án giải quyết trực tiếp trên giao diện Dashboard.
   - Các Agent tiến hành đánh giá lại (Reevaluate) dựa trên lập luận mới.
4. **Analyst Synthesis**:
   - **Analyst Agent** tổng hợp lịch sử tranh biện, tính toán phần trăm khắc phục rủi ro và cập nhật điểm trạng thái sẵn sàng Launch.

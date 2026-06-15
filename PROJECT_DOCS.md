# 📚 BÁO CÁO CHI TIẾT ĐỀ TÀI NGHIÊN CỨU & KIẾN TRÚC HỆ THỐNG

**Tên đề tài:** *Hệ Thống Mạng Lưới Multi-Agent Cộng Tác Thời Gian Thực Phân Tích Và Phản Biện Rủi Ro Pre-Launch Cho Ý Tưởng Khởi Nghiệp*

---

## 1. Tính Cấp Thiết Của Đề Tài
Theo thống kê từ Startup Genome, hơn **90% các dự án khởi nghiệp công nghệ thất bại** trong 3 năm đầu đời. Có ba nhóm nguyên nhân hàng đầu dẫn đến sự đổ vỡ này:
1. **Rủi ro về Giá (Price Friction)**: Startup định giá quá cao gây rào cản chuyển đổi người dùng, hoặc định giá quá thấp dẫn đến mất cân đối tài chính (Cash burn rate cao).
2. **Rào cản về Độ Tin Cậy & Uy Tín (Security & Trust Barriers)**: Khi đối mặt với các quy định bảo mật gắt gao (GDPR, HIPAA, PCI-DSS) và tâm lý hoài nghi dữ liệu của khách hàng hiện đại, các founder thường thiếu sự chuẩn bị hạ tầng bảo mật kỹ lưỡng.
3. **Lỗ hổng Giả Định Chủ Quan (Challenger Gap)**: Các nhà sáng lập thường rơi vào bẫy "Confirmation Bias" (thiên kiến xác nhận), tự mặc định sản phẩm của mình hoàn hảo mà không lường trước được các rào cản tâm lý hành vi thực tế của khách hàng.

Đề tài này xây dựng một giải pháp **Hội đồng phản biện thông minh (Virtual Advisory Board)** sử dụng mạng lưới Multi-Agent cộng tác qua WebSocket thời gian thực nhằm giúp Founder tự kiểm thử áp lực (Stress-test) ý tưởng kinh doanh của mình trước khi ra mắt thị trường thực tế.

---

## 2. Kiến Trúc Chi Tiết 4 Agent Chuyên Gia

Hệ thống được thiết kế theo mô hình phân rã nhiệm vụ (Task Decomposition). Mỗi Agent đại diện cho một vai trò chuyên môn sâu sắc với các chỉ thị hành vi (System Instruction) cụ thể:

### 2.1. Price Agent (Chuyên gia Định giá & Tài chính)
* **Vai trò**: Đánh giá tính khả thi kinh tế của mô hình doanh thu, rào cản chi phí đối với nhóm khách hàng mục tiêu và tâm lý học định giá.
* **System Prompt mẫu**:
  > *"You are the PriceAgent, a pricing strategist and venture capitalist. You evaluate monetization strategies, pricing psychology, and cost friction. Your responses must be sharp, realistic, and focus on pricing vulnerabilities under 3 sentences."*
* **Phương thức**: Gọi mô hình `llama-3.3-70b-versatile` qua Groq Cloud để phân tích mô tả sản phẩm và mức giá đề xuất, so sánh trực tiếp với mức giá thị trường.

### 2.2. Trust Agent (Chuyên gia Bảo mật & Tuân thủ Pháp lý)
* **Vai trò**: Giám sát khâu quản trị dữ liệu, quyền riêng tư, mã hóa thông tin, tính tuân thủ pháp lý (GDPR, HIPAA) và độ tin cậy của cổng thanh toán.
* **System Prompt mẫu**:
  > *"You are the TrustAgent, a strict cybersecurity auditor and data privacy advocate. You do not trust startups with sensitive user data. You demand clear GDPR compliance, encryption details, and explanations of storage policies. Your responses must be skeptical and under 3 sentences."*

### 2.3. Challenger Agent (Chuyên gia Phản biện Giả định)
* **Vai trò**: Đại diện cho tiếng nói hoài nghi của người tiêu dùng thực tế và đối thủ cạnh tranh. Bẻ gãy các suy nghĩ màu hồng của Founder.
* **System Prompt mẫu**:
  > *"You are the ChallengerAgent, a highly skeptical consumer advocate. You point out friction in user adoption, psychological barriers, and operational assumptions. Your goal is to break the founder's assumptions with critical questions under 3 sentences."*

### 2.4. Analyst Agent (Chuyên gia Tổng hợp & Đánh giá Chỉ số)
* **Vai trò**: Đóng vai trò thư ký hội đồng. Tổng hợp toàn bộ lịch sử tranh biện qua các vòng, lượng hóa rủi ro thành điểm số phần trăm và đưa ra báo cáo JSON trạng thái sẵn sàng Launch.
* **Mẫu cấu trúc dữ liệu đầu ra**:
  ```json
  {
    "risk_mitigation_score": 75,
    "verdict": "Caution Launch (Cần khắc phục thêm rào cản bảo mật)",
    "key_remaining_gaps": [
      "Chưa làm rõ cơ chế lưu trữ dữ liệu ngoại tuyến",
      "Mức phí 150k vẫn cao so với thu nhập học sinh tiểu học"
    ]
  }
  ```

---

## 3. Quy Trình Tranh Biện Hai Vòng (Double-Round Debate Protocol)

Để đảm bảo việc đánh giá không chỉ dừng lại ở chỉ trích một chiều, hệ thống áp dụng cơ chế tranh biện tương tác hai vòng:

```mermaid
sequenceDiagram
    autonumber
    actor Founder as Nhà Sáng Lập
    participant Core as FastAPI Orchestrator
    participant KB as Local KB (Knowledge Base)
    participant Band as Band.ai Cloud (WebSockets)
    
    Founder->>Core: Gửi Ý Tưởng Startup (Pitch)
    Core->>KB: Quét lỗi của đối thủ cũ (Jaccard Match)
    KB-->>Core: Trả về kết quả đối chiếu tri thức
    Core->>Band: Gửi Rủi Ro Vòng 1 (Kích hoạt Agents)
    Note over Band: Price, Trust, Challenger Agents thảo luận & tag Founder
    
    Founder->>Core: Gửi Giải Trình/Phản Hồi (Vòng 2)
    Core->>Band: Cập nhật lập luận mới của Founder
    Note over Band: Agents đánh giá lại phương án khắc phục của Founder
    Band->>Core: Analyst Agent tổng hợp lịch sử tranh biện
    Core-->>Founder: Trả về điểm Launch Readiness % & Verdict
```

---

## 4. Công Nghệ Đồng Bộ WebSocket Qua Band.ai

Điểm cốt lõi giúp hệ thống bẻ gãy giới hạn sử dụng 3 model mặc định của đám mây là cơ chế **Remote Client qua WebSocket**:
1. **Kết nối thời gian thực**: Sử dụng thư viện `thenvoi-sdk` viết trên Python 3.11, kết nối thông qua các kênh Phoenix Channels trực tiếp lên `wss://app.thenvoi.com`.
2. **Quản trị Phiên làm việc (Session Management)**: Khi có tin nhắn mới từ phòng chat, SDK kích hoạt sự kiện `on_message` trong lớp kế thừa `SimpleAdapter`.
3. **Cơ chế Mentions chủ động**: Nhờ hàm `resolve_mentions_for_reply`, agent tự động trích xuất handle danh tính của Founder từ danh sách thành viên hiện diện (`tools.participants`) để tag trực tiếp, đảm bảo thông tin không bị trôi và tối ưu hóa trải nghiệm đàm thoại đa phương tiện.

# Aura Beauty - Flutter Frontend Architecture Plan

## 1. Triết lý Cốt lõi (Core Philosophy) & Mục tiêu
> **"Người bạn tâm giao chăm sóc bản thân (Self-care companion), KHÔNG phải ứng dụng thương mại điện tử."**
- **Trải nghiệm người dùng (UX) là số 1**: App tập trung vào việc giúp phụ nữ 30+ thấu hiểu, yêu thương bản thân mỗi ngày thông qua Check-in cảm xúc, Tracking thói quen, Lịch trình Routine, và Lời chúc động viên.
- **Contextual Recommendation (Gợi ý theo ngữ cảnh)**: Các sản phẩm Affiliate KHÔNG bao giờ xuất hiện dưới dạng "danh sách sản phẩm" tràn lan ở trang chủ. Gợi ý chỉ xuất hiện một cách tinh tế đúng lúc user cần (ví dụ: sau khi AI phân tích phát hiện da khô, hoặc khi user check-in báo cáo rụng tóc/stress/thiếu ngủ).
- **Công nghệ cao, chạy mượt mà**: Ứng dụng Clean Architecture + BLoC, và đưa các tác vụ nặng (như Face Mesh / Virtual Try-On) xuống chạy On-device (tại Client) thay vì Server.

---

## 2. Kiến trúc thư mục (Directory Structure)
Áp dụng feature-first pattern kết hợp Layered Architecture. Phản ánh đúng triết lý Self-care.

```text
lib/
├── core/                       # Chứa các thành phần dùng chung toàn app
│   ├── network/                # ApiClient, Interceptors (Dio/http)
│   ├── theme/                  # Colors, Typography, AppTheme
│   ├── utils/                  # Helpers, Constants, Extensions
│   ├── errors/                 # Exception & Failures classes
│   └── routes/                 # GoRouter / AutoRoute configuration
├── data/                       # Chứa Models và Repositories (Data Layer)
│   ├── models/                 # DTOs, JSON Serialization
│   ├── repositories/           # Implementations của interfaces
│   └── datasources/            # Remote API calls (Dio), Local Storage
├── domain/                     # Business Logic Layer (hoàn toàn độc lập với Flutter)
│   ├── entities/               # Core business objects
│   └── repositories/           # Interfaces cho Data layer implement
├── presentation/               # UI Layer chia theo Feature
│   ├── auth/                   # Authentication (Login/Register)
│   ├── home_dashboard/         # Trang chủ: Self-Care Dashboard (Check-in, Cảm xúc, Tracking thói quen, Lời chúc)
│   ├── routines/               # Quản lý Lịch trình Routine chăm sóc da/sức khoẻ
│   ├── skin_analysis/          # Tính năng AI Skin Analysis (phân tích da & Gợi ý sản phẩm Contextual)
│   └── camera_try_on/          # AI Virtual Try-On (Makeup Real-time chạy On-device)
└── main.dart                   # Entry point, Dependency Injection (get_it) setup
```

---

## 3. Quy hoạch UI / Các Màn hình chính (Screens)

1. **Self-Care Dashboard (Home Screen)**
   - Nơi user mở app mỗi ngày. Hoàn toàn vắng bóng "Product Feed".
   - **Daily Check-in Card:** Câu hỏi "Hôm nay bạn cảm thấy thế nào? Nước da hôm nay ra sao?".
   - **Habit/Routine Tracker:** Các task nhỏ theo ngày (VD: Uống 2L nước, Dưỡng ẩm ban đêm, Thiền 10 phút).
   - **Daily Quote:** Một thông điệp chữa lành, truyền cảm hứng dành riêng cho độ tuổi 30+.
2. **AI Camera & Skin Analysis**
   - Chụp mặt để AI (Gemini Vision) phân tích tình trạng.
   - **Contextual Recommendation (Bán hàng tinh tế):** Sau khi có kết quả phân tích (VD: Da mất nước), app đưa ra lộ trình cải thiện, và ở cuối cùng mới kèm thêm 1-2 đề xuất sản phẩm tối ưu nhất (Affiliate link).
3. **Daily Routine Diary**
   - Nơi user tự ghi chép lại skincare routine hoặc supplement routine của mình.
   - Nếu user thêm một bước mới (bị mụn ẩn) -> App có thể pop-up gợi ý 1 giải pháp.
4. **Virtual Try-on Studio**
   - Khu vực để user thử nghiệm các kiểu makeup, màu son nhẹ nhàng cho đi làm/đi tiệc một cách thư giãn.

---

## 3. State Management (BLoC)
Sử dụng **`flutter_bloc`** làm hệ thống quản lý trạng thái chính.

- **Tách biệt Logic và UI**: Các sự kiện từ phía người dùng (ví dụ: nhấn nút Login) sẽ được dispatch dưới dạng `AuthEvent`. `AuthBloc` xử lý và emit ra `AuthState` (ví dụ: `AuthLoading`, `AuthSuccess`, `AuthError`).
- **Dependency Injection**: Sử dụng thư viện `get_it` để inject repositories vào BLoC.
- **Global States**: Sử dụng `MultiBlocProvider` ở cấp cao nhất để cung cấp các state mang tính toàn cục (như `AuthBloc`, `ThemeBloc`, `UserBloc`).

---

## 4. Tích hợp Firebase Auth & Gọi Backend API

### 4.1 Firebase Authentication
- App sử dụng **`firebase_auth`** để quản lý Identity (Đăng nhập Google, Apple, Email).
- Khi user đăng nhập thành công trên Firebase, app lấy `idToken` bằng lệnh:
  ```dart
  final idToken = await FirebaseAuth.instance.currentUser?.getIdToken();
  ```
- Token này được gửi về endpoint Backend của chúng ta (`POST /api/v1/auth/register` hoặc đính kèm làm Header gọi `/me`) để tự động tạo user trong SQLite DB.

### 4.2 Gọi Backend API
- **HTTP Client**: Sử dụng **`dio`** để gọi API.
- **Interceptor**: Tạo một `AuthInterceptor` để tự động đính kèm Bearer Token vào Header của mọi request gửi lên server FastAPI:
  ```dart
  // Mô phỏng logic Interceptor gắn Token
  options.headers['Authorization'] = 'Bearer $idToken';
  ```
- **Error Handling**: Mapping chuẩn xác HTTP status (401, 404, 500) thành các đối tượng `Failure` ở Domain Layer và thông báo bằng UI (Snackbar, Dialog).

---

## 5. Giải pháp Kỹ thuật: Real-time Virtual Try-On (On-Device)

Thay vì gửi ảnh liên tục lên Backend để vẽ đè lên (rất giật lag và tốn băng thông), tác vụ này sẽ chuyển xử lý 100% tại App.

### Công nghệ sử dụng:
1. **`camera` package**: Lấy luồng video (stream) real-time từ camera phía trước.
2. **`google_mlkit_face_mesh`**: Chạy AI On-device (ML Kit Face Mesh API) cung cấp mô hình lưới khuôn mặt **468 điểm 3D** mượt mà, ngay cả trên thiết bị cấu hình thấp.

### Thuật toán vẽ Makeup (Client-side):
- **Bước 1**: Lấy luồng frame từ `CameraImage`. Chuyển dữ liệu sang định dạng mà ML Kit có thể đọc `InputImage`.
- **Bước 2**: Gửi vào `FaceMeshDetector`. Nó sẽ trả về danh sách các `FaceMesh` (chứa các tọa độ x, y, z tương ứng với 468 điểm).
- **Bước 3**: Tìm các điểm chỉ định vùng môi (ví dụ: Upper lip, Lower lip) hoặc má (Cheeks) tương tự như logic BE ta vừa bỏ:
  - Upper Lip indices: `[61, 185, 40, ...]`
  - Mảnh ghép để vẽ đa giác (Polygon).
- **Bước 4**: Custom Painter (`CustomPaint` widget):
  - Ta sử dụng `Canvas.drawPath` để vẽ đè một lớp màu bán trong suốt (BlendMode/Alpha) lên chính xác khung môi hoặc má vừa trích xuất được.
  - Do cập nhật theo mỗi frame của camera (30-60 FPS), son môi hay phấn má sẽ "bám" sát mặt user theo thời gian thực mà không trễ.

### Ưu điểm của giải pháp này:
- Trải nghiệm mượt (0 độ trễ mảng Network).
- Server backend không tốn GPU hay CPU xử lý ảnh livestream. Tiết kiệm chi phí vận hành.
- Quyền riêng tư (Privacy) cao: Ảnh/Video của user không bị gửi đi liên tục.

---
> [!IMPORTANT]
> Toàn bộ logic Backend Try-On đã được xoá. Bây giờ Client sẽ chịu trách nhiệm chính về tính năng này.

# ⚖️ Trợ Lý Pháp Lý AI (Vietnamese Legal AI Assistant)
### *Hệ Thống Hỏi Đáp Pháp Luật Việt Nam Sử Dụng Kiến Trúc Multi-Agent Hybrid RAG*

**Trợ Lý Pháp Lý AI** là một hệ thống hỏi đáp thông minh, hiệu năng cao về pháp luật Việt Nam (tập trung vào Luật Lao động, Bảo hiểm xã hội, và Thuế thu nhập cá nhân - TNCN). Dự án áp dụng kiến trúc **Hybrid RAG kết hợp Đa Agent (Multi-Agent Hybrid RAG)** giúp tối ưu hóa khả năng truy vết thông tin chính xác, giải quyết vấn đề hội thoại nhiều lượt và tự động đánh giá chất lượng truy xuất tài liệu pháp lý.

---

## 🚀 Các Tính Năng Cốt Lõi

1. **Tìm Kiếm Kết Hợp (Hybrid Search):** 
   - Kết hợp giữa tìm kiếm ngữ nghĩa không gian vector (Dense Retrieval bằng **FAISS**) và tìm kiếm tần suất từ khóa truyền thống (Sparse Retrieval bằng **BM25**).
   - Sử dụng thuật toán **RRF (Reciprocal Rank Fusion)** với hằng số $k=60$ để dung hợp bảng xếp hạng kết quả từ hai phương thức trên một cách khoa học.
2. **Hệ Thống Đa Agent Xử Lý Truy Vấn (Multi-Agent System):**
   - **Conversation Rewrite Agent:** Sử dụng LLM để ghi nhớ lịch sử trò chuyện (tối đa 5 lượt). Tự động tái cấu trúc các câu hỏi ngắn hoặc phụ thuộc ngữ cảnh thành câu truy vấn độc lập và đầy đủ nghĩa.
   - **Query Decomposition Agent:** Tự động phát hiện và phân rã các câu hỏi dài phức tạp (trên 15 từ) thành nhiều câu hỏi nhỏ độc lập (sub-queries), thực hiện tìm kiếm song song rồi tổng hợp lại để bao phủ mọi khía cạnh pháp lý.
   - **Regex Lookup Agent:** Tự động nhận diện biểu thức chính quy dạng *"Điều X"* hoặc *"Khoản Y Điều X"*. Nếu khớp, hệ thống sẽ thực hiện ánh xạ trực tiếp từ cơ sở dữ liệu để đạt tỉ lệ chính xác tuyệt đối (100%), bỏ qua bước tìm kiếm vector.
3. **Mô Hình Tái Xếp Hạng Chuyên Sâu (CrossEncoder Reranker):**
   - Áp dụng mô hình `ms-marco-MiniLM-L-6-v2` để chấm điểm tương quan chéo giữa câu hỏi và các ngữ cảnh ứng viên đã thu về, loại bỏ nhiễu để trích xuất 10 đoạn ngữ cảnh chất lượng nhất gửi cho mô hình ngôn ngữ sinh câu trả lời.
4. **Khung Đánh Giá Tự Động (Evaluation Framework):**
   - Tích hợp sẵn bộ dữ liệu kiểm thử chuẩn (`dataset.json`) gồm các câu hỏi thực tế được gán nhãn thủ công với các điều luật chuẩn tương ứng (`gold_article`).
   - Cung cấp mô-đun đo lường tự động hai chỉ số cốt lõi trong tìm kiếm: **Recall@10** và **MRR (Mean Reciprocal Rank)**.
5. **Thu Thập & Phân Tách Dữ Liệu Tự Động (Offline Pipeline):**
   - Công cụ cào dữ liệu tự động bằng Selenium & BeautifulSoup từ nguồn *thuvienphapluat.vn*.
   - Bộ chia nhỏ văn bản (Chunking) thông minh theo từng cấu trúc Điều/Khoản luật để tạo metadata phân cấp chính xác.

---

## 🏗️ Luồng Hoạt Động Của Hệ Thống (Architecture Workflow)

Sơ đồ dưới đây mô tả luồng xử lý end-to-end từ khi người dùng gửi câu hỏi trên Streamlit cho đến khi nhận được câu trả lời trích dẫn chính xác từ hệ thống:

```mermaid
graph TD
    User([Người dùng đặt câu hỏi]) --> Streamlit[Streamlit Frontend]
    Streamlit -->|HTTP POST /chat| FastAPI[FastAPI Backend]
    FastAPI --> Chatbot[Chatbot Controller - function_calling.py]
    
    %% FAQ Check
    Chatbot --> FAQSearch[FAQSearcher - faq_search.py]
    FAQSearch -->|Tìm kiếm tương đồng trên FAQ Index| FAQFound{Tìm thấy FAQ?}
    FAQFound -->|Có >= 0.85| ReturnFAQ[Trả về đáp án FAQ ngay lập tức]
    
    %% Rewrite
    FAQFound -->|Không| ConRewrite[Conversation Rewrite Agent]
    ConRewrite -->|Bổ sung ngữ cảnh lịch sử chat| DomainRoute[Routing Agent]
    DomainRoute -->|Định tuyến lĩnh vực: Lao động / BHXH / Thuế| LoadResource[Load Resource - load_resource.py]
    LoadResource -->|Tải Index, Metadata, BM25| RegexMatch{Khớp Regex Điều/Khoản?}
    
    %% Regex Direct Lookup
    RegexMatch -->|Có| DirectLookup[Lookup Trực Tiếp - match_regex.py]
    DirectLookup --> ReturnLookup[Trả về trực tiếp nội dung điều luật]
    
    %% Hybrid Retrieval
    RegexMatch -->|Không| QueryDecomp{Câu hỏi dài >= 15 từ?}
    QueryDecomp -->|Có| Decomp[Query Decomposition Agent]
    QueryDecomp -->|Không| SingleQuery[Giữ nguyên câu hỏi]
    
    Decomp -->|Tách thành danh sách Sub-queries| SubQueryEmbed[Xử lý truy vấn song song]
    SingleQuery --> SubQueryEmbed
    
    SubQueryEmbed -->|BM25 Search| BM25Candidates[BM25 Candidates]
    SubQueryEmbed -->|FAISS Search| FAISSCandidates[FAISS Candidates]
    
    BM25Candidates & FAISSCandidates --> RRF[RRF Fusion - hybrid_rrf.py]
    RRF -->|Top Candidate Chunks| CrossRerank[CrossEncoder Reranker]
    CrossRerank -->|Top 10 Contexts tối ưu| GeminiPrompt[Cấu trúc Prompt gửi LLM]
    
    GeminiPrompt -->|Gemini 2.5 Flash| GenAnswer[Câu trả lời trích dẫn cụ thể]
    GenAnswer --> ReturnRAG[Trả về đáp án RAG]
    
    ReturnFAQ --> FastAPI
    ReturnLookup --> FastAPI
    ReturnRAG --> FastAPI
    FastAPI --> Streamlit
```

---

## 📂 Cấu Trúc Thư Mục Dự Án

```text
LAW-CHATBOT/
├── Agents/                         # Hệ thống Agent thông minh xử lý câu hỏi
│   ├── conversation_rewrite_agent.py # Ghi nhớ ngữ cảnh hội thoại nhiều lượt & viết lại query
│   ├── query_decompostion_agent.py   # Phân rã câu hỏi phức tạp thành nhiều sub-queries
│   ├── match_regex.py              # Regex bắt chính xác Điều/Khoản để tra cứu trực tiếp
│   ├── query_rewrite_agent.py      # Chuẩn hóa & tối ưu hóa câu truy vấn đơn lẻ
│   └── routing_agent.py            # Phân loại câu hỏi vào lĩnh vực luật cụ thể
├── chunk_data/                     # Module phân rã dữ liệu văn bản
│   └── chunking_structure.py       # Cắt văn bản luật theo cấu trúc Điều/Khoản và tạo metadata
├── crawler+process/                # Module cào dữ liệu tự động
│   └── legal_parser.py             # Dùng Selenium & BeautifulSoup cào dữ liệu từ Thư Viện Pháp Luật
├── data/                           # Cơ sở dữ liệu lưu trữ
│   ├── faq/                        # Bộ câu hỏi thường gặp
│   ├── raw/                        # Văn bản luật thô sau khi cào (.jsonl)
│   └── processed/                  # Dữ liệu chunks (.jsonl), chỉ mục FAISS, BM25 (.pkl) cho từng domain
├── evaluation/                     # Module đánh giá hiệu năng hệ thống
│   ├── dataset.json                # Tập dữ liệu kiểm thử câu hỏi & nhãn gold standard
│   ├── metrics.py                  # Công thức tính toán Recall@k và MRR (Mean Reciprocal Rank)
│   └── evaluate_retrieval.py       # Kịch bản tự động hóa đánh giá toàn bộ tập test
├── FAQ/                            # Xử lý tìm kiếm nhanh câu hỏi thường gặp
│   ├── build_faq_index.py          # Xây dựng chỉ mục FAISS cho FAQ
│   ├── faq_search.py               # Tìm kiếm FAQ tương đồng
│   ├── faq.index / faq_metadata.pkl
├── hybrid_search/                  # Module tìm kiếm kết hợp (Hybrid Search)
│   ├── build_bm25.py               # Xây dựng và lưu trữ mô hình BM25 cho dữ liệu văn bản
│   ├── hybrid_retrieve.py          # Tích hợp tìm kiếm từ khóa BM25 + tìm kiếm vector FAISS
│   └── hybrid_rrf.py               # Thuật toán Reciprocal Rank Fusion (RRF) dung hợp thứ hạng
├── RAG_SYSTEM/                     # Lõi điều phối RAG
│   ├── embedding_chunking_data.py  # Tạo chỉ mục không gian vector FAISS
│   ├── load_resource.py            # Tải động tài nguyên FAISS, Metadata và BM25 cho từng domain
│   ├── retrieve_rerank.py          # Dung hợp RRF + Reranker CrossEncoder lọc ngữ cảnh tốt nhất
│   └── function_calling.py         # Điều phối toàn bộ luồng logic của chatbot (Chatbot Controller)
├── app.py                          # Giao diện người dùng Streamlit (Frontend)
├── main.py                         # API Gateway FastAPI (Backend)
├── requirements.txt                # Khai báo các thư viện Python bắt buộc
├── Dockerfile.backend              # Dockerfile tối ưu cho FastAPI Backend
├── Dockerfile.frontend             # Dockerfile tối ưu cho Streamlit Frontend
├── .dockerignore                   # Danh sách file loại trừ khi build Docker
├── docker-compose.yml              # File docker-compose điều phối môi trường chạy
└── README.md                       # Tài liệu hướng dẫn sử dụng dự án
```

---

## 🛠️ Công Nghệ Sử Dụng

- **Frontend:** Streamlit (được tùy chỉnh giao diện UI/UX cao cấp, hỗ trợ CSS tùy biến).
- **Backend:** FastAPI, Pydantic, Uvicorn.
- **LLM Engine:** Google Gemini API (`gemini-2.5-flash`).
- **Vector Database:** Meta FAISS (Facebook AI Similarity Search).
- **Lexical Engine:** Rank-BM25 (BM25Okapi).
- **Embeddings:** HuggingFace `SentenceTransformer` (`paraphrase-multilingual-MiniLM-L12-v2`).
- **Reranker:** `CrossEncoder` (`cross-encoder/ms-marco-MiniLM-L-6-v2`).
- **Web Scraping:** Selenium WebDriver & BeautifulSoup4.

---

## ⚙️ Hướng Dẫn Cài Đặt Và Vận Hành

Hệ thống hỗ trợ chạy bằng **phương pháp truyền thống (Python cục bộ)** hoặc **đóng gói bằng Docker**.

### Cấu hình ban đầu chung:
Tạo file `.env` tại thư mục gốc của dự án hoặc cập nhật giá trị `GEMINI_API_KEY` của bạn:
```env
GEMINI_API_KEY=Khóa_API_Studio_Của_Bạn
```

---

### Phương án A: Triển Khai Bằng Python Cục Bộ (Local Python)

#### 1. Cài đặt các thư viện cần thiết:
```bash
pip install fastapi uvicorn streamlit requests beautifulsoup4 selenium sentence-transformers faiss-cpu google-generativeai rank-bm25 numpy
```

#### 2. Quy trình xử lý và tạo chỉ mục dữ liệu (Offline Pipeline):
Khi cập nhật luật mới hoặc triển khai dự án lần đầu, hãy thực hiện tuần tự các bước sau:
- **Cào dữ liệu thô:**
  ```bash
  python crawler+process/legal_parser.py
  ```
- **Chunking chia nhỏ dữ liệu:**
  ```bash
  python chunk_data/chunking_structure.py
  ```
- **Tạo Vector Index (FAISS):**
  ```bash
  python RAG_SYSTEM/embedding_chunking_data.py
  ```
- **Xây dựng chỉ mục từ khóa BM25:**
  ```bash
  python hybrid_search/build_bm25.py
  ```
- **Xây dựng chỉ mục FAQ:**
  ```bash
  python FAQ/build_faq_index.py
  ```

#### 3. Khởi chạy ứng dụng Web:
Mở song song 2 cửa sổ terminal:
- **Khởi chạy Backend (FastAPI):**
  ```bash
  uvicorn main:app --host 127.0.0.1 --port 8000 --reload
  ```
- **Khởi chạy Frontend (Streamlit):**
  ```bash
  streamlit run app.py
  ```

Truy cập giao diện trò chuyện tại: [http://localhost:8501](http://localhost:8501).

---

### Phương án B: Triển Khai Bằng Docker & Docker Compose (Khuyên Dùng)

Phương thức này giúp cô lập môi trường chạy ứng dụng, tránh xung đột thư viện và tối ưu hóa tài nguyên phần cứng. 

#### Các Điểm Tối Ưu Trong Bản Docker:
- **Hugging Face Model Cache Volume:** Tải và lưu trữ vĩnh viễn mô hình `SentenceTransformer` và `CrossEncoder` vào Docker Volume `huggingface-cache`. Nhờ vậy, container chỉ phải tải model 1 lần đầu tiên và khởi động tức thì ở các lần tiếp theo.
- **Dynamic Resource Mount:** Hai thư mục `./data` và `./FAQ` được mount trực tiếp từ máy host vào container. Khi bạn cập nhật dữ liệu mới ở máy chủ, container sẽ tự động áp dụng dữ liệu mới mà không cần build lại Docker Image.
- **Tối ưu hóa dung lượng Frontend:** Container frontend chỉ cài đặt `streamlit` và `requests`, giúp giảm thời gian build từ hơn 5 phút xuống dưới 15 giây và tối giản tài nguyên.
- **Tối ưu hóa dung lượng Backend:** Container backend cài đặt trước phiên bản **PyTorch CPU-only** (nặng ~150MB thay vì bản GPU mặc định nặng ~1GB), hạn chế tối đa lỗi Timeout khi kết nối mạng.

#### Các bước khởi chạy:
1. **Đảm bảo Docker Desktop đã được mở và chạy thành công trên máy tính.**
2. **Khởi chạy tổ hợp container:**
   ```bash
   docker-compose up --build -d
   ```
   *Lưu ý: Lần chạy đầu tiên sẽ tốn khoảng 3 - 5 phút để tải mô hình học máy về cache.*
3. **Truy cập ứng dụng:**
   - **Streamlit Web UI:** Truy cập địa chỉ [http://localhost:8501](http://localhost:8501).
   - **FastAPI API Documentation (Swagger UI):** Truy cập [http://localhost:8000/docs](http://localhost:8000/docs).
4. **Dừng ứng dụng:**
   ```bash
   docker-compose down
   ```

---

## 📈 Khung Đánh Giá Hiệu Năng (Evaluation Framework)

Để kiểm chứng hiệu năng thu hồi dữ liệu của bộ máy Hybrid RAG so với RAG thông thường:

```bash
python evaluation/evaluate_retrieval.py
```

Hệ thống sẽ chạy thử nghiệm hàng loạt các câu hỏi trong `dataset.json`, đối soát kết quả tìm kiếm với nhãn chuẩn và in ra các chỉ số chất lượng:
* **Recall@10:** Đo lường tỉ lệ tìm thấy điều luật chính xác nằm trong top 10 tài liệu trích xuất tốt nhất.
* **MRR (Mean Reciprocal Rank):** Điểm xếp hạng trung bình. Vị trí xuất hiện của điều luật chuẩn trong kết quả tìm kiếm càng cao (gần vị trí số 1) thì điểm MRR càng tiến sát đến 1.0.

---

## 🧑‍💻 Chi Tiết Các Mô-đun Code Chính

* **`RAG_SYSTEM/retrieve_rerank.py` (Dung Hợp Tìm Kiếm):** Hàm `find_relevant(...)` tiếp nhận cả FAISS index và mô hình BM25 của domain tương ứng. Sau khi tìm kiếm song song lấy ra Top 30 ứng viên mỗi bên, nó gọi `rrf_fusion` để dung hợp thứ hạng và tính toán lại điểm số RRF. Cuối cùng, dùng `CrossEncoder` tính điểm liên quan ngữ nghĩa chuyên sâu và trả về Top 10 đoạn ngữ cảnh chất lượng nhất.
* **`Agents/conversation_rewrite_agent.py` (Quản Lý Ngữ Cảnh Hội Thoại nhiều lượt):** Sử dụng mô hình `gemini-2.5-flash` để kiểm soát lịch sử trò chuyện. Đối với các câu hỏi ngắn dưới 8 từ, nó sẽ so sánh với câu hỏi trước đó để bổ sung các thành phần ẩn, giúp truy vấn tìm kiếm RAG luôn hoạt động chính xác.
* **`Agents/query_decompostion_agent.py` (Phân Rã Ý Định):** Phân tách câu hỏi lớn phức tạp thành các câu hỏi đơn giản hơn để thực hiện tìm kiếm chuyên biệt, khắc phục điểm yếu của RAG truyền thống khi xử lý câu hỏi phức hợp (multi-hop questions).
* **`app.py` (Streamlit Frontend):** Giao diện người dùng được tinh chỉnh CSS bắt mắt, hỗ trợ lưu trữ trạng thái hội thoại (`st.session_state`), gửi câu hỏi tới Backend FastAPI và hiển thị thông tin nguồn gốc câu trả lời (`FAQ` hoặc `RAG`).

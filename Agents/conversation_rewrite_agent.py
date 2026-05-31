import google.generativeai as genai


class ConversationRewriteAgent:

    def __init__(self):

        self.history = []

        self.model = genai.GenerativeModel(
            "gemini-2.5-flash"
        )

    def rewrite(self, query):

        query = query.strip()

        # Query đầy đủ rồi
        if len(query.split()) > 8:

            self.history.append(query)

            return query

        # Query đầu tiên
        if len(self.history) == 0:

            self.history.append(query)

            return query

        last_question = self.history[-1]

        prompt = f"""
                Bạn là chuyên gia tối ưu truy vấn cho hệ thống tìm kiếm văn bản pháp luật.

                Previous Question:
                {last_question}

                Current Question:
                {query}

                Nhiệm vụ:

                1. Nếu Current Question phụ thuộc ngữ cảnh của Previous Question,
                hãy bổ sung ngữ cảnh cần thiết để câu hỏi trở nên độc lập.

                2. Nếu Current Question đã đầy đủ ý nghĩa,
                giữ nguyên nội dung và chỉ sửa lỗi chính tả hoặc diễn đạt ngắn gọn hơn.

                3. Giữ nguyên:
                - Điều luật
                - Khoản
                - Chương
                - Tên luật
                - Thuật ngữ pháp lý
                - Số liệu, ngày tháng, tỷ lệ phần trăm

                4. Không được thêm thông tin mới.

                5. Không được giải thích.

                6. Kết quả phải là một câu hỏi duy nhất tối ưu cho tìm kiếm văn bản pháp luật.

                Chỉ trả về câu hỏi đã viết lại.
                """

        response = self.model.generate_content(prompt,
                                               generation_config={"temperature": 0.1})

        rewritten = response.text.strip()

        self.history.append(rewritten)
        self.history = self.history[-5:]
        return rewritten
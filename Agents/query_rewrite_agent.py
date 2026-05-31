import google.generativeai as genai

class QueryRewriteAgent:

    def __init__(self):

        self.model = genai.GenerativeModel("gemini-2.5-flash")

    def rewrite(self, query):

        prompt = f"""
Bạn là Query Rewrite Agent cho hệ thống tìm kiếm luật.

Nhiệm vụ:
- Giữ nguyên ý nghĩa câu hỏi.
- Giữ lại mọi thuật ngữ pháp lý.
- Không thêm thông tin mới.
- Không diễn giải dài dòng.
- Trả về duy nhất câu query đã chuẩn hóa.

Question:
{query}
"""

        response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.1
                }
            )

        return response.text.strip()


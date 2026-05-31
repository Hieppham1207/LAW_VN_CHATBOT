import google.generativeai as genai


class QueryDecompositionAgent:

    def __init__(self):

        self.model = genai.GenerativeModel(
            "gemini-2.5-flash"
        )

    def decompose(self, query):

        prompt = f"""
        Bạn là chuyên gia phân tích câu hỏi pháp luật.

        Câu hỏi:
        {query}

        Nếu câu hỏi có nhiều ý,
        hãy tách thành nhiều câu hỏi nhỏ.

        Nếu chỉ có 1 ý,
        trả lại nguyên câu hỏi.

        Chỉ trả về danh sách câu hỏi.
        Mỗi câu trên một dòng.
        """

        response = self.model.generate_content(
            prompt
        )

        sub_queries = [
            q.strip("-• ")
            for q in response.text.split("\n")
            if q.strip()
        ]

        return sub_queries
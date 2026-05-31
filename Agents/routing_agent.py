class RoutingAgent:

    def __init__(self):

        self.domain_keywords = {

            "labor_law": [
                "hợp đồng",
                "thử việc",
                "người lao động",
                "sa thải",
                "nghỉ việc",
                "lao động"
            ],

            "social_insurance": [
                "bhxh",
                "bảo hiểm xã hội",
                "ốm đau",
                "hưu trí",
                "trợ cấp"
            ],

            "tax": [
                "thuế",
                "thu nhập cá nhân",
                "khấu trừ",
                "tax"
            ]
        }

    def route(self, query):

        query = query.lower()

        scores = {}

        # =========================
        # COUNT KEYWORD MATCHES
        # =========================

        for domain, keywords in self.domain_keywords.items():

            score = 0

            for keyword in keywords:

                if keyword in query:

                    score += 1

            scores[domain] = score

        # =========================
        # SELECT BEST DOMAIN
        # =========================

        best_domain = max(
            scores,
            key=scores.get
        )

        # fallback
        if scores[best_domain] == 0:

            return "labor_law"

        return best_domain

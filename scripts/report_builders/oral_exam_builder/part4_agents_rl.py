# -*- coding: utf-8 -*-
"""
Part 4: Intelligent Agents and Multi-Agent Systems (Questions 29 - 38)
Phong cách: Định nghĩa trực quan rõ ràng (Agent là gì, MAS, Blackboard, RL, MDP...)
kèm cơ chế thật trong diabetes_multi_agent_system.py & diabetes_safe_dqn_rl.py.
"""

QUESTIONS_PART4 = [
    {
        "id": 29,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "What is an Intelligent Agent? Explain the concepts of environment, perception, state, action, goal, and decision-making.",
        "question_vi": "Tác tử thông minh (Intelligent Agent) là gì? Giải thích các khái niệm môi trường, tri giác (perception), trạng thái (state), hành động (action), mục tiêu (goal) và cơ chế ra quyết định.",
        "theory": {
            "points": [
                ("Định nghĩa Tác tử thông minh (Intelligent Agent là gì?)",
                 "Khác với một đoạn code bị động bấm nút mới chạy đúng 1 việc cố định, **Tác tử thông minh** là một thực thể phần mềm **có tính tự chủ**: nó biết tự **quan sát hoàn cảnh xung quanh**, **suy nghĩ đánh giá tình hình** để **chọn hành động hợp lý nhất** nhằm đạt mục tiêu đề ra (như một bác sĩ chuyên khoa ảo tự biết khi nào cần cấp cứu, khi nào cần hỏi thêm xét nghiệm)."),
                ("Giải thích 6 khái niệm nền tảng gắn ngay với dự án",
                 "• **Môi trường (Environment):** Là thế giới xung quanh mà tác tử đang hoạt động — ở đây gồm hồ sơ sinh hóa bệnh nhân, câu hỏi chat/giọng nói, đồ thị Neo4j và nguồn dữ liệu món ăn Wikipedia.\n"
                 "• **Tri giác / Nhận thức (Perception):** Cách tác tử 'nhìn/nghe' thông tin từ môi trường qua cảm biến hay dữ liệu vào (ví dụ `extract_metrics_from_chat()` đọc số đường huyết từ câu chat hay Web Speech API nghe giọng nói).\n"
                 "• **Trạng thái (State):** Tấm ảnh chụp tóm tắt tình hình hiện tại bên trong đầu tác tử — ví dụ vector `17` con số liên tục trong `build_orchestrator_state()` cho biết có cấp cứu không, xác suất bệnh bao nhiêu, thiếu xét nghiệm hay không.\n"
                 "• **Hành động (Action):** Những việc tác tử có thể làm để tác động ra ngoài (như bật cảnh báo đỏ 115, gọi GraphRAG, yêu cầu hỏi thêm HbA1c, hay chọn phác đồ điều trị).\n"
                 "• **Mục tiêu (Goal):** Đích nhắm tới — an toàn tính mạng tuyệt đối (`0%` sai sót cấp cứu/chống chỉ định), chẩn đoán chính xác và tư vấn ngắn gọn tiết kiệm I/O.\n"
                 "• **Cơ chế ra quyết định (Decision-Making):** Bộ não chuyển từ State sang Action tốt nhất (kết hợp Luật y khoa cứng, MoE Transformer và Safe Dueling DDQN).")
            ],
            "oral_cheat_sheet": "Intelligent Agent là thực thể tự chủ biết tự quan sát môi trường (Perception) để cập nhật bức tranh tình hình (State), từ đó dùng bộ não ra quyết định (Decision-making) chọn Hành động (Action) tối ưu đạt Mục tiêu (Goal). Trong đồ án, các tác tử quan sát chỉ số sinh hóa và câu hỏi để tự chọn cảnh báo, chẩn đoán hay hỏi thêm xét nghiệm."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py & diabetes_safe_dqn_rl.py",
            "component": "Các lớp Agent có hàm `.run()` riêng + `build_orchestrator_state()`",
            "snippet": """# Chu trình Perception -> State -> Decision -> Action trong hệ thống:
# 1. Perception: TriageSafetyAgent.run(glucose, medication, egfr, symptoms)
# 2. Diagnosis State: DiagnosticAgent.run(patient_data, user_query) -> xác suất & tỷ lệ thiếu
# 3. Decision & Action: DiabetesRLAgent.select_orchestrator_action(...) -> chọn 1 trong 6 Action""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 61–200 để chỉ từng Agent nhận đầu vào từ môi trường bệnh nhân rồi tự trả hành động."
        }
    },
    {
        "id": 30,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "Describe the general architecture of an Intelligent Agent. What are the roles of the agent's input, internal processing, knowledge, decision mechanism, and output?",
        "question_vi": "Mô tả kiến trúc tổng quát của một Tác tử thông minh gồm: đầu vào (input), xử lý nội bộ, kho tri thức (knowledge), cơ chế ra quyết định và đầu ra (output).",
        "theory": {
            "points": [
                ("Kiến trúc 5 khối cấu thành bên trong một Intelligent Agent",
                 "1. **Đầu vào (Input / Percept Interface):** Cổng tiếp nhận thông tin thô từ người dùng hoặc tác tử khác và định dạng lại (ví dụ `DiagnosticAgent` nhận hồ sơ `patient_data` và câu chat tự nhiên).\n"
                 "2. **Xử lý nội bộ (Internal Processing):** Tiền xử lý, trích xuất đặc trưng và tạo biểu diễn trạng thái (ví dụ `_prepare_moe_inputs()` điền khuyết, chuẩn hóa `14` chỉ số, tạo `missing mask` và mã hóa `48` chiều văn bản).\n"
                 "3. **Kho tri thức (Knowledge Base / Memory):** Bộ nhớ dài hạn giúp tác tử hiểu biết — gồm trọng số mạng `.pt` đã huấn luyện, bộ chuẩn hóa `.pkl`, 7 luật an toàn `DiabetesRuleEngine`, đồ thị Neo4j Aura và 233 chunks CDC/ADA.\n"
                 "4. **Cơ chế ra quyết định (Decision Mechanism):** Bộ suy luận chọn hành động phù hợp nhất từ tri thức + trạng thái hiện tại (chạy mạng MoE V2, chọn Q-value cao nhất sau lớp mặt nạ an toàn `-1e9`, hoặc thuật toán lọc thực đơn theo bệnh nền).\n"
                 "5. **Đầu ra (Output / Actuator):** Kết quả có cấu trúc ghi lên bảng trạng thái chung (JSON `risk_probability`, `complication_score`, `router_gates`) để giao tiếp với tác tử khác hoặc hiển thị lên Web/đọc giọng nói.")
            ],
            "oral_cheat_sheet": "Bên trong một Agent chuẩn có 5 khối nối tiếp: Input tiếp nhận dữ liệu -> Internal Processing chuẩn hóa và mã hóa trạng thái -> Knowledge Base chứa trọng số, tập luật hoặc đồ thị -> Decision Mechanism suy luận ra phương án tối ưu -> Output xuất kết quả/hành động ra môi trường."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py",
            "component": "class DiagnosticAgent (dòng 140–368) thể hiện đủ 5 khối",
            "snippet": """class DiagnosticAgent:  # scripts/diabetes_multi_agent_system.py (dòng 140-368)
    def __init__(self):
        # Knowledge: Nạp diabetes_moe_transformer.pt + scaler bundle .pkl
    def _prepare_moe_inputs(self, patient_data, user_query):
        # Input + Internal Processing: Tạo tensor 14 số, missing mask & 48D text
    def run(self, patient_data, user_query=""):
        # Decision + Output: Suy luận MoE -> {risk_probability, complication_score, router_gates}""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 140–368 để chỉ lần lượt cả 5 khối gói gọn ngay trong lớp `DiagnosticAgent`."
        }
    },
    {
        "id": 31,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "Distinguish a single-agent system from a Multi-Agent System (MAS). What problems can be solved more effectively through multiple cooperating agents?",
        "question_vi": "Phân biệt hệ đơn tác tử (Single-Agent) và Hệ đa tác tử (Multi-Agent System - MAS). Những bài toán nào được giải quyết hiệu quả hơn nhờ nhiều tác tử cộng tác?",
        "theory": {
            "points": [
                ("Định nghĩa & Phân biệt Single-Agent vs Multi-Agent (MAS)",
                 "• **Hệ Đơn tác tử (Single-Agent):** Giống một bác sĩ tư làm tất cả mọi khâu từ đo huyết áp, đọc X-quang, tra dược thư tới lên thực đơn. Dễ viết lúc đầu, nhưng khi bài toán phình to sẽ cực kỳ rối rắm, khó sửa lỗi và **không có người kiểm tra chéo** nếu tác tử đó mắc ảo giác.\n"
                 "• **Hệ Đa tác tử (Multi-Agent System - MAS):** Là một **'ê-kíp chuyên gia'** gồm nhiều tác tử độc lập, mỗi tác tử chỉ tinh thông đúng một mảng chuyên môn, cùng phối hợp trao đổi thông tin qua trạng thái dùng chung để hoàn thành mục tiêu lớn."),
                ("4 loại bài toán mà MAS giải quyết vượt trội hơn hẳn",
                 "1. **Bài toán đòi hỏi an toàn sinh mạng (Safety-Critical như Y tế):** Bắt buộc tách riêng `TriageSafetyAgent` (dùng hệ luật cứng không bao giờ đoán bừa) độc lập với `DiagnosticAgent` (Deep Learning xác suất) để kiểm soát chéo.\n"
                 "2. **Bài toán cần kết hợp nhiều kỹ thuật AI khác nhau:** Một chỗ cần Transformer (`MoE V2`), chỗ khác cần Deep RL (`Safe DDQN`), chỗ khác cần truy vấn đồ thị (`Neo4j`), chỗ khác cần gọi Web sống (`Wikipedia`/`OpenFoodFacts`).\n"
                 "3. **Bài toán cần tiết kiệm chi phí/độ trễ:** Không phải câu nào cũng cần kéo Neo4j tốn thời gian; `DiabetesRLAgent` giúp bật/tắt đúng tác tử cần thiết (`skipped_by_rl`).\n"
                 "4. **Hệ thống cần mở rộng tính năng liên tục:** Nhóm dễ dàng ghép thêm `NutritionLookupAgent` & `MenuCrawlerAgent` cho Web App mà không cần viết lại lõi chẩn đoán.")
            ],
            "oral_cheat_sheet": "Single-Agent chỉ có 1 bộ não ôm đồm mọi việc nên dễ quá tải và không có phản biện chéo. Multi-Agent giống một ê-kíp bác sĩ chuyên khoa: Triage lo cấp cứu, Diagnostic lo chạy Deep Learning, Knowledge tra Neo4j/RAG, Nutrition tính thực đơn, RL điều phối — nhờ vậy an toàn hơn, chuyên sâu hơn, tối ưu độ trễ và dễ mở rộng."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py",
            "component": "Hệ 8 Tác tử (6 Tác tử lâm sàng cốt lõi + 2 Tác tử dinh dưỡng live)",
            "snippet": """# DiabetesMultiAgentCoordinator.__init__ (dòng 2027-2039) liên kết 6 chuyên gia lâm sàng:
self.triage_agent = TriageSafetyAgent()
self.diagnostic_agent = DiagnosticAgent()
self.knowledge_agent = ClinicalKnowledgeAgent()
self.nutrition_agent = LifestyleNutritionAgent()
self.rl_agent = DiabetesRLAgent()
# Cộng 2 tác tử tiện ích hàng ngày: NutritionLookupAgent (L756) & MenuCrawlerAgent (L1262)""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 2027–2040 để chứng minh kiến trúc tách rõ từng chuyên gia thay vì viết dồn vào một khối."
        }
    },
    {
        "id": 32,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "Explain the architecture of a Multi-Agent System. Describe agent roles, communication, coordination, cooperation, and task allocation.",
        "question_vi": "Giải thích kiến trúc một Hệ đa tác tử: vai trò từng tác tử, giao tiếp, điều phối (coordination), hợp tác (cooperation) và phân công nhiệm vụ (task allocation).",
        "theory": {
            "points": [
                ("1. Vai trò (Agent Roles) — Ai lo việc nấy",
                 "Dự án chia thành **8 vai trò rõ ràng**: `TriageSafetyAgent` (gác cổng cấp cứu & chống chỉ định), `DiagnosticAgent` (chẩn đoán MoE V2), `DiabetesRLAgent` (chiến lược điều phối & phác đồ), `ClinicalKnowledgeAgent` (Neo4j + HybridRAG), `LifestyleNutritionAgent` (BMR/TDEE/Low-GI), `NutritionLookupAgent` (tra cứu món live 0-key), `MenuCrawlerAgent` (thực đơn 7 ngày) và `DiabetesMultiAgentCoordinator` (trưởng nhóm)."),
                ("2. Giao tiếp (Communication) — Nói chuyện qua 'Bảng đen dùng chung'",
                 "Các tác tử trao đổi kết quả có cấu trúc (dictionary/JSON) thông qua không gian trạng thái dùng chung (**Blackboard Pattern**) nằm trong hàm `consult()` — giúp tác tử chạy sau đọc được ngay kết quả của tác tử chạy trước."),
                ("3. Điều phối & Phân công nhiệm vụ (Coordination & Task Allocation)",
                 "Thay vì gọi mọi tác tử một cách máy móc, Coordinator chuyển trạng thái sang `DiabetesRLAgent` quyết định chiến lược (`rl_action_name`): nếu cần bằng chứng sâu mới gọi `ClinicalKnowledgeAgent`; nếu thiếu xét nghiệm nhiều sẽ kích hoạt hỏi bổ sung."),
                ("4. Hợp tác (Cooperation)",
                 "Khi có ca phức tạp (ví dụ `eGFR = 25`), `TriageSafetyAgent` báo động chống chỉ định, `DiabetesRLAgent` khóa hành động Metformin (`MASKED_UNSAFE`), còn `ClinicalKnowledgeAgent` trích dẫn chứng lý do từ Neo4j -> Coordinator ghép tất cả thành một lời khuyên thống nhất an toàn.")
            ],
            "oral_cheat_sheet": "Kiến trúc MAS vận hành qua 4 yếu tố: (1) Agent Roles phân vai rành mạch cho 8 tác tử; (2) Communication qua Bảng đen dùng chung Blackboard chứa trạng thái phiên khám; (3) Coordination & Task Allocation do Coordinator phối hợp Safe DDQN chỉ định đúng tác tử cần chạy; (4) Cooperation hợp lực ghép bằng chứng nhiều góc nhìn thành tư vấn cuối."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py",
            "component": "DiabetesMultiAgentCoordinator.consult() (dòng 2041–2150)",
            "snippet": """# Phân công nhiệm vụ thông minh theo quyết định RL trong consult() (dòng 2123-2149):
if rl_action_name in ("QUERY_NEO4J_GRAPHRAG", "ORCHESTRATE_HYBRID_RESPONSE"):
    knowledge_res = self.knowledge_agent.run(user_query, patient_data=patient_data)
else:
    knowledge_res = {"skipped_by_rl": True, ...}   # Không tốn I/O Neo4j khi không cần""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 2075–2150 chỉ từng bước đọc-ghi trạng thái dùng chung và điều kiện kích hoạt tác tử tri thức."
        }
    },
    {
        "id": 33,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "What is the difference between centralized, decentralized, and hierarchical multi-agent architectures? Discuss the advantages and disadvantages of each architecture.",
        "question_vi": "Phân biệt kiến trúc đa tác tử tập trung (centralized), phi tập trung (decentralized) và phân cấp (hierarchical). Phân tích ưu, nhược điểm của từng mô hình.",
        "theory": {
            "points": [
                ("1. Kiến trúc Tập trung (Centralized) — 'Một ông chủ sai từng việc nhỏ'",
                 "• **Cơ chế:** Có 1 bộ điều khiển duy nhất nắm hết dữ liệu và chỉ đạo tuần tự từng bước.\n"
                 "• **Ưu điểm:** Dễ viết, dễ kiểm soát đồng bộ. **Nhược điểm:** Cục trung tâm bị phình to quá tải (cổ chai) và nếu bộ não chính lỗi là sập toàn bộ."),
                ("2. Kiến trúc Phi tập trung (Decentralized) — 'Mọi người tự bàn bạc ngang hàng'",
                 "• **Cơ chế:** Không có sếp tổng; các tác tử ngang hàng tự nhắn tin thương lượng/bỏ phiếu với nhau.\n"
                 "• **Ưu điểm:** Rất linh hoạt, hỏng 1 nút vẫn chạy tiếp. **Nhược điểm:** Dễ cãi nhau/xung đột ý kiến, khó bảo đảm tính an toàn tuyệt đối (cực rủi ro trong y khoa)."),
                ("3. Kiến trúc Phân cấp (Hierarchical) — Mô hình của dự án",
                 "• **Cơ chế:** Chia thành 2–3 cấp rõ ràng như một bệnh viện: Cấp chiến lược ở trên (`DiabetesMultiAgentCoordinator` + `DiabetesRLAgent`) vạch đường hướng và giám sát an toàn; cấp chuyên môn ở dưới (`Triage`, `Diagnostic`, `Knowledge`, `Nutrition`, `NutritionLookup`, `MenuCrawler`) tự chủ toàn bộ thuật toán bên trong.\n"
                 "• **Ưu/Nhược:** Giữ được kỷ luật **an toàn y khoa 0% vi phạm** từ trên xuống, đồng thời giữ mã nguồn gọn gàng dễ thay thế từng chuyên gia (nhược điểm là vẫn cần Coordinator điều hành thông suốt).")
            ],
            "oral_cheat_sheet": "Tập trung dễ kiểm soát nhưng dễ quá tải 1 điểm; Phi tập trung chịu lỗi tốt nhưng dễ xung đột quyết định nguy hiểm cho y tế; Phân cấp (mô hình dự án chọn) chia tầng Coordinator+RL điều hành chiến lược ở trên và các tác tử chuyên môn tự xử lý bên dưới, vừa đảm bảo kỷ luật an toàn y khoa vừa dễ mở rộng."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py & figures/arch_6_agents_minh_hoa.png",
            "component": "Phân tầng: Coordinator + Safe RL (Trên) -> 4 Agents lâm sàng + 2 Agents dinh dưỡng (Dưới)",
            "snippet": """# Tầng điều phối cấp cao: DiabetesMultiAgentCoordinator + DiabetesRLAgent (Safe DDQN)
# Tầng tác tử chuyên môn: TriageSafety | Diagnostic (MoE) | ClinicalKnowledge | LifestyleNutrition
# Tầng tiện ích Web Live: NutritionLookupAgent | MenuCrawlerAgent""",
            "demo_guide": "Mở ảnh `figures/arch_6_agents_minh_hoa.png` chỉ trực quan hai tầng điều phối trên và tác tử thực thi dưới, khớp với `scripts/diabetes_multi_agent_system.py`."
        }
    },
    {
        "id": 34,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "Explain how agents can communicate and exchange information. Describe message-based communication, shared knowledge, and task delegation.",
        "question_vi": "Giải thích cách các tác tử giao tiếp và trao đổi thông tin: truyền tin nhắn (message-based), tri thức dùng chung (shared knowledge / blackboard) và ủy quyền nhiệm vụ (task delegation).",
        "theory": {
            "points": [
                ("1. Giao tiếp qua thông điệp (Message-Based Communication)",
                 "Tác tử này gửi một **gói tin chuẩn hóa** (như JSON qua HTTP `POST /api/consult` với định dạng Pydantic `ConsultRequest` / `PatientPayload`, hay dictionary tham số tường minh) cho tác tử kia để yêu cầu xử lý và nhận gói tin trả về."),
                ("2. Tri thức dùng chung (Shared Knowledge / Blackboard Pattern)",
                 "Tưởng tượng có một **'tấm bảng trắng'** ở giữa phòng họp: `TriageSafetyAgent` chạy xong viết ngay `is_emergency` lên bảng; `DiagnosticAgent` chạy xong ghi `risk_probability` và `router_gates` lên bảng. Tác tử `DiabetesRLAgent` chỉ việc đọc tổng hợp mọi số liệu trên bảng đó để quyết định, tránh phải hỏi đi hỏi lại gây trùng lặp."),
                ("3. Ủy quyền nhiệm vụ (Task Delegation)",
                 "Khi một tác tử nhận việc vượt ngoài chuyên môn của mình, nó sẽ **giao khoán phần việc đó** cho đúng tác tử sở trường kèm đủ tham số đầu vào — ví dụ Coordinator giao `ClinicalKnowledgeAgent.run()` khi cần dẫn chứng y văn, hay FastAPI `/api/diabetes/food-lookup` giao thẳng cho `NutritionLookupAgent.lookup()`.")
            ],
            "oral_cheat_sheet": "Các tác tử giao tiếp theo 3 cách: Gửi gói tin nhắn chuẩn (JSON/Pydantic); Ghi kết quả lên Bảng tri thức dùng chung (Blackboard) để các tác tử khác cùng đọc tránh tính lặp; và Ủy quyền đúng việc cho đúng tác tử sở trường (như Coordinator giao tra cứu đồ thị cho ClinicalKnowledgeAgent)."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py & backend/main.py",
            "component": "Shared Blackboard flow trong consult() & Pydantic Message Schema",
            "snippet": """# Ghi nhận Shared Blackboard trong consult() (L2075-2125):
triage_res = self.triage_agent.run(glucose, medication, egfr, symptoms)
diag_res   = self.diagnostic_agent.run(patient_data, user_query)
rl_decision = self.rl_agent.select_orchestrator_action(
    is_emergency=triage_res["is_emergency"],       # Đọc từ Triage
    moe_prob=diag_res["risk_probability"],         # Đọc từ Diagnostic
    router_gates=diag_res.get("router_gates"), ...
)""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 2075–2125 chỉ cách `rl_agent` đọc chéo đầu ra của cả `triage_agent` và `diagnostic_agent`."
        }
    },
    {
        "id": 35,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "What is Reinforcement Learning? Explain the concepts of state, action, reward, policy, and environment. How can an agent learn through interaction?",
        "question_vi": "Học tăng cường (Reinforcement Learning) là gì? Giải thích trạng thái, hành động, phần thưởng, chính sách (policy) và môi trường. Cách tác tử học thông qua tương tác.",
        "theory": {
            "points": [
                ("Định nghĩa Học tăng cường (Reinforcement Learning là gì?)",
                 "Học tăng cường là cách dạy máy tính **tự học cách ra quyết định tối ưu thông qua tương tác thử-sai** với môi trường (giống tập chơi game hoặc huấn luyện chó con: làm đúng thưởng kẹo, làm sai trừ điểm). Không ai đưa sẵn đáp án đúng ở từng tình huống, tác tử tự thử nghiệm nhiều lần để rút ra đường đi đem lại **tổng phần thưởng lâu dài cao nhất**."),
                ("Giải thích 5 khái niệm cốt lõi gắn với dự án",
                 "• **Môi trường (Environment):** Thế giới mô phỏng phản hồi lại tác tử (`ClinicalOrchestratorEnv` 600 tập hội thoại & `ClinicalTreatmentEnv` 900 tập theo dõi 6 lần tái khám).\n"
                 "• **Trạng thái (State s):** Thông tin tình hình hiện tại gửi cho tác tử (vector `17` chiều ở Orchestrator, `8` chiều ở Treatment).\n"
                 "• **Hành động (Action a):** Quyết định tác tử chọn (`6` hành động điều phối hoặc `5` phác đồ điều trị).\n"
                 "• **Phần thưởng (Reward r):** Điểm chấm ngay sau hành động — cộng điểm khi hỏi thêm xét nghiệm thiếu hoặc giảm HbA1c về `< 7%`, **phạt nặng (-35 điểm)** nếu bỏ qua cấp cứu hay kê sai thuốc chống chỉ định.\n"
                 "• **Chính sách (Policy π):** 'Chiến thuật' riêng của tác tử quy định khi gặp trạng thái `s` thì nên chọn hành động `a` nào (lưu trong mạng `SafeDuelingDQN`)."),
                ("Cách tác tử tự học qua tương tác (Offline mô phỏng + Online phản hồi người dùng)",
                 "Mỗi bước thử trong môi trường, tác tử lưu kinh nghiệm `(s, a, r, s', done)` vào bộ nhớ `ReplayBuffer` (`40.000` mẫu) rồi lấy ra học bằng công thức Bellman Double DQN. Ngoài ra khi chạy Web thật, mỗi lần người dùng bấm nút **👍 Hữu ích / 👎 Chưa đúng**, hàm `record_online_feedback()` chạy 1 bước học trực tuyến để tinh chỉnh ngay mạng Q-network.")
            ],
            "oral_cheat_sheet": "Học tăng cường là học qua thử-sai với Môi trường: nhìn Trạng thái s, Policy chọn Hành động a, nhận Điểm thưởng/phạt r rồi rút kinh nghiệm để tối đa hóa tổng điểm lâu dài. Nhóm em huấn luyện Safe Dueling DDQN trên ReplayBuffer 40.000 mẫu của 2 môi trường mô phỏng và cho học trực tuyến thêm khi người dùng bấm 👍/👎."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_safe_dqn_rl.py & train_safe_dqn_rl.py",
            "component": "ClinicalOrchestratorEnv, ClinicalTreatmentEnv & train_dueling_double_dqn()",
            "snippet": """# Vòng lặp học qua kinh nghiệm Double DQN (train_safe_dqn_rl.py, dòng 115-135):
next_actions = policy_net(s_next, mask_next).argmax(dim=1, keepdim=True)
next_q = target_net(s_next, mask_next).gather(1, next_actions).squeeze(1)
td_target = r + gamma * next_q * (1.0 - done)
loss = F.smooth_l1_loss(policy_net(s).gather(1, a.unsqueeze(1)).squeeze(1), td_target)""",
            "demo_guide": "Mở scripts/train_safe_dqn_rl.py dòng 73–145 chỉ cách mạng rút mẫu từ `ReplayBuffer` để học, và mở scripts/diabetes_rl_agent.py dòng 257–275 chỉ học trực tuyến khi bấm 👍/👎."
        }
    },
    {
        "id": 36,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "Describe the Markov Decision Process (MDP). Explain the state space, action space, transition probability, reward function, and policy.",
        "question_vi": "Mô tả Tiến trình quyết định Markov (MDP): không gian trạng thái, không gian hành động, xác suất chuyển trạng thái, hàm phần thưởng và chính sách.",
        "theory": {
            "points": [
                ("Định nghĩa MDP (Markov Decision Process là gì?)",
                 "**MDP** là mô hình toán học chuẩn hóa bài toán ra quyết định nhiều bước liên tiếp, dựa trên **Tính chất Markov**: *tương lai chỉ phụ thuộc hoàn toàn vào trạng thái hiện tại `s_t` và hành động `a_t`, không cần lôi lại toàn bộ lịch sử xa lắc phía trước* (vì mọi thông tin cần thiết đã được gói gọn trong `s_t`)."),
                ("5 thành phần (S, A, P, R, γ) áp dụng vào `diabetes_safe_dqn_rl.py`",
                 "• **Không gian trạng thái (State Space S):** Toàn bộ các tình huống có thể gặp. Nhóm nâng cấp từ bảng 16 ô rời rạc cũ lên không gian số thực liên tục `17` chiều (cho điều phối) và `8` chiều (cho phác đồ điều trị).\n"
                 "• **Không gian hành động (Action Space A):** Tập các lựa chọn cho phép (`6` hành động điều phối `ORCH_ACTIONS`; `5` phác đồ `TREAT_ACTIONS`).\n"
                 "• **Xác suất chuyển trạng thái P(s'|s, a):** Quy luật cho biết sau khi làm hành động `a` (ví dụ đổi phác đồ hoặc hỏi thêm HbA1c), trạng thái bệnh nhân bước tới `s'` sẽ biến đổi thế nào ở lần tái khám tiếp theo.\n"
                 "• **Hàm phần thưởng (Reward Function R):** Thang điểm thưởng/phạt (thưởng giảm HbA1c, phạt hạ đường huyết hay phạm chống chỉ định).\n"
                 "• **Chính sách (Policy π) & Hệ số chiết khấu γ:** Quy tắc chọn hành động tối ưu sao cho tổng phần thưởng quy về hiện tại `G_t = r_t + γ·r_{t+1} + γ²·r_{t+2} + ...` đạt lớn nhất (dự án dùng mạng `SafeDuelingDQN` tách `Q(s,a) = V(s) + (A(s,a) - mean(A))`).")
            ],
            "oral_cheat_sheet": "MDP là khung toán học mô tả việc ra quyết định tuần tự gồm bộ 5 thành phần (S, A, P, R, γ), thỏa mãn tính chất Markov nghĩa là tương lai chỉ phụ thuộc trạng thái hiện tại và hành động vừa chọn. Trong dự án, nhóm dùng không gian trạng thái liên tục 17D/8D giải bằng mạng Safe Dueling Double DQN tách V(s) và Advantage."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_safe_dqn_rl.py",
            "component": "SafeDuelingDQN.forward() (dòng 164–203) & ClinicalTreatmentEnv",
            "snippet": """# Dueling DQN tách Value V(s) và Advantage A(s, a) + Safety Masking (L196-203):
def forward(self, state: torch.Tensor, action_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
    h = self.backbone(state)
    v = self.value_head(h)          # Giá trị nền của trạng thái hiện tại V(s)
    a = self.adv_head(h)            # Lợi thế tương đối của từng hành động A(s, a)
    q = v + (a - a.mean(dim=-1, keepdim=True))
    if action_mask is not None:
        q = q.masked_fill(action_mask < 0.5, -1e9)  # Chặn tuyệt đối hành động nguy hiểm
    return q""",
            "demo_guide": "Mở scripts/diabetes_safe_dqn_rl.py dòng 51–203 chỉ hàm tạo không gian trạng thái 17D (`build_orchestrator_state`) và phương trình Dueling `v + (a - a.mean)`."
        }
    },
    {
        "id": 37,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "What are the differences between an AI agent and a traditional software component? Discuss autonomy, goal-directed behavior, reasoning, tool usage, and interaction with other agents.",
        "question_vi": "Sự khác biệt giữa Tác tử AI (AI Agent) và một thành phần phần mềm truyền thống? Phân tích theo 5 khía cạnh: tự chủ, hướng mục tiêu, suy luận, dùng công cụ và tương tác đa tác tử.",
        "theory": {
            "points": [
                ("Điểm khác biệt cốt lõi: 'Làm theo kịch bản viết sẵn' vs 'Tự biết xoay xở theo mục tiêu'",
                 "Một hàm phần mềm hay thư viện truyền thống luôn chạy cứng nhắc đúng những bước lập trình viên viết sẵn. Ngược lại, **AI Agent** hành xử chủ động như một trợ lý thực thụ qua **5 tiêu chí** sau:"),
                ("Phân tích theo 5 khía cạnh thực tế trong dự án",
                 "1. **Tính tự chủ (Autonomy):** Phần mềm thường đợi lệnh cứng; `DiabetesRLAgent` tự đánh giá mức độ thiếu xét nghiệm (`missing_labs_ratio >= 20%`) để tự chủ động chọn hành động hỏi thêm bệnh nhân trước khi chẩn đoán sâu.\n"
                 "2. **Hành vi hướng mục tiêu (Goal-Directed):** Không chỉ xử lý 1 phép tính rời rạc, tác tử tối ưu mục tiêu tổng thể nhiều bước (như kiểm soát `HbA1c` sau 6 lần khám hay lập thực đơn 7 ngày phù hợp đồng thời nhiều bệnh nền).\n"
                 "3. **Khả năng suy luận (Reasoning):** Kết hợp nhiều phương thức suy luận — Attention trên 14 chỉ số + text ở `MoE V2`, suy luận bắc cầu Neo4j và phân rã 2-pass nguyên liệu món ăn (`_estimate_by_ingredients`).\n"
                 "4. **Chủ động sử dụng công cụ (Dynamic Tool Usage):** `NutritionLookupAgent` tự chọn công cụ ngoài gọi trực tiếp Wikipedia VI API hoặc OpenFoodFacts API tùy loại món ăn thay vì bó buộc bảng tĩnh.\n"
                 "5. **Tương tác & Phản biện với tác tử khác (Multi-Agent Interaction):** Biết nhường quyền ưu tiên cho `TriageSafetyAgent` khi gặp cấp cứu và chia sẻ ngữ cảnh qua Blackboard.")
            ],
            "oral_cheat_sheet": "Phần mềm truyền thống chạy thụ động theo lệnh viết cứng; AI Agent khác ở 5 điểm: Tự chủ đánh giá hoàn cảnh để tự chọn nhánh đi; Hành động hướng mục tiêu dài hạn; Có năng lực suy luận AI/đồ thị; Tự động gọi công cụ bên ngoài (như Wikipedia/OpenFoodFacts/Neo4j); và Biết phối hợp, phản biện với các Agent khác."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_multi_agent_system.py",
            "component": "NutritionLookupAgent gọi Tool sống (L756–1146) & ClinicalKnowledgeAgent (L370–570)",
            "snippet": """# Agent chủ động chọn & gọi 3 tầng công cụ (NutritionLookupAgent.lookup, L1020-1100):
# - Tầng 1: Khớp 14 món chuẩn khi không kèm cách chế biến đặc biệt
# - Tầng 2: Tự động gọi API sống Wikipedia Tiếng Việt & OpenFoodFacts (không cache JSON)
# - Tầng 3: Tự phân rã nguyên liệu 2-pass có dấu + guardrail hạ đồ chiên rán xuống Vàng""",
            "demo_guide": "Mở scripts/diabetes_multi_agent_system.py dòng 756–1146 (`NutritionLookupAgent`) để minh họa một Agent tự biết chọn công cụ phù hợp cho từng món ăn người dùng gõ tự do."
        }
    },
    {
        "id": 38,
        "category": "4. Intelligent Agents and Multi-Agent Systems",
        "question_en": "Explain the main challenges in developing a Multi-Agent System. Discuss coordination, communication, conflicting decisions, reliability, security, and performance evaluation.",
        "question_vi": "Phân tích các thách thức chính khi phát triển Hệ đa tác tử: điều phối, giao tiếp, xung đột quyết định, độ tin cậy, bảo mật an toàn và đánh giá hiệu năng.",
        "theory": {
            "points": [
                ("1. Điều phối & Độ trễ (Coordination & Latency)",
                 "Gọi tất cả mọi tác tử cho mọi câu hỏi sẽ làm hệ thống chậm vô ích. -> *Giải pháp:* `DiabetesRLAgent` học bỏ qua bước truy vấn Neo4j (`skipped_by_rl = True`) khi câu hỏi không cần bằng chứng đồ thị."),
                ("2. Đồng bộ giao tiếp (Communication & Schema Mismatch)",
                 "Khi nhiều module trao đổi dữ liệu rất dễ lệch tên biến hoặc nhiễu ngữ cảnh (như nhóm từng phát hiện & sửa lỗi lệch khóa `eGFR`/`BMI` hay nhiễu text câu dài trong `MoE V2` — Sự cố 3 mục 6.7). -> *Giải pháp:* Chuẩn hóa khóa Pydantic và bộ trích xuất từ khóa chuẩn."),
                ("3. Xung đột quyết định (Conflicting Decisions) — Thách thức lớn nhất trong Y tế",
                 "*Tình huống xung đột:* Mạng RL hoặc mô hình học sâu có thể đề xuất phác đồ `Metformin`, nhưng chỉ số thận bệnh nhân đang suy nặng `eGFR = 25 < 30` hoặc đường huyết tụt `< 54` cần cấp cứu.\n"
                 "• *Cách đồ án giải quyết triệt để:* Dùng **Rào cản An toàn 2 tầng**: `TriageSafetyAgent` (7 luật cứng) + **Clinical Action Masking** (`q.masked_fill(mask < 0.5, -1e9)` gán giá trị âm vô cực để chặn cứng hành động phạm luật -> đạt **0,0% vi phạm an toàn**)."),
                ("4. Độ tin cậy & Bảo mật (Reliability & Security)",
                 "• Nếu Neo4j Aura Cloud hoặc Wikipedia mất mạng -> fallback sang `diabetes_triplets.json` và bộ phân tích nguyên liệu nội bộ.\n"
                 "• Chặn lệnh sửa/xóa Cypher (`WRITE_CYPHER_PATTERN`) trên REST API công khai."),
                ("5. Đánh giá hiệu năng tổng thể (Performance Evaluation)",
                 "Phải đo tách biệt từng lớp (MoE V2, Safe Deep RL, Hybrid GraphRAG, và kiểm thử thực tế Web/Voice) mới biết khâu nào yếu để sửa đúng chỗ.")
            ],
            "oral_cheat_sheet": "6 thách thức lớn khi xây MAS: Điều phối tránh tốn thời gian gọi thừa (RL bỏ qua bước không cần); Giao tiếp dễ lệch khóa; Xung đột quyết định (đồ án giải quyết bằng Safety Rule + Action Masking gán -1e9 để ưu tiên an toàn tuyệt đối 0% vi phạm); Độ tin cậy khi mất mạng (fallback JSON cục bộ); Bảo mật chặn Cypher ghi; và Đánh giá tách bạch từng tầng."
        },
        "code": {
            "file_path": "baitaptieuluan/scripts/diabetes_rule_engine.py & diabetes_safe_dqn_rl.py",
            "component": "Xử lý xung đột an toàn: compute_treatment_action_mask() & DiabetesRuleEngine",
            "snippet": """# Giải quyết xung đột quyết định ưu tiên an toàn tuyệt đối (diabetes_safe_dqn_rl.py, L111-135):
def compute_treatment_action_mask(glucose, hba1c, egfr, has_dka_history=False):
    mask = np.ones(len(TREAT_ACTIONS), dtype=np.float32)
    if glucose < 70.0 or glucose >= 300.0:
        mask[:] = 0.0; mask[4] = 1.0   # Ép bắt buộc cấp cứu EMERGENCY_STABILIZATION
        return mask
    if egfr < 30.0:
        mask[1] = 0.0; mask[2] = 0.0   # Khóa tuyệt đối Metformin không cho RL chọn nhầm""",
            "demo_guide": "Mở scripts/diabetes_safe_dqn_rl.py dòng 51–135 & scripts/diabetes_rule_engine.py dòng 32–126 để chứng minh mọi xung đột luôn đặt an toàn bệnh nhân lên số 1."
        }
    }
]

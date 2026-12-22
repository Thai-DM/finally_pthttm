# scripts/report_parts/references.py

def add_references(builder):
    add_h1 = builder['add_h1']
    add_p = builder['add_p']

    add_h1("TÀI LIỆU THAM KHẢO")

    refs = [
        "Russell, S., & Norvig, P. (2020). Artificial Intelligence: A Modern Approach (4th ed.). Pearson Education. ISBN: 978-0134610993.",
        "Goodfellow, I., Bengio, Y., & Courville, A. (2016). Deep Learning. MIT Press. http://www.deeplearningbook.org/.",
        "Bishop, C. M. (2006). Pattern Recognition and Machine Learning. Springer. ISBN: 978-0387310732.",
        "LeCun, Y., Bottou, L., Bengio, Y., & Haffner, P. (1998). Gradient-based learning applied to document recognition. Proceedings of the IEEE, 86(11), 2278-2324.",
        "Hochreiter, S., & Schmidhuber, J. (1997). Long Short-Term Memory. Neural Computation, 9(8), 1735-1780. https://doi.org/10.1162/neco.1997.9.8.1735.",
        "Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. Advances in Neural Information Processing Systems (NeurIPS 2012), 25, 1097-1105.",
        "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems (NeurIPS 2017), 30.",
        "Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. Nature, 323(6088), 533-536.",
        "UCI Machine Learning Repository: Breast Cancer Wisconsin (Diagnostic), Wine Quality, SMS Spam Collection Datasets. https://archive.ics.uci.edu/.",
        "Yann LeCun's MNIST Database of Handwritten Digits. http://yann.lecun.com/exdb/mnist/.",
        "Max Planck Institute for Biogeochemistry: Jena Climate Weather Dataset. https://www.bgc-jena.mpg.de/wetter/.",
        "Bordes, A., Usunier, N., Garcia-Duran, A., Weston, J., & Yakhnenko, O. (2013). Translating embeddings for modeling multi-relational data. Advances in Neural Information Processing Systems (NeurIPS 2013), 26.",
        "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., ... & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive nlp tasks. Advances in Neural Information Processing Systems (NeurIPS 2020), 33, 9459-9474.",
        "Edge, D., Trinh, H., Cheng, N., Bradley, J., Chao, A., Mody, A., ... & Larson, J. (2024). From local to global: A graph rag approach to query-focused summarization. Microsoft Research Technical Report.",
        "American Diabetes Association (ADA). (2024). Standards of Care in Diabetes—2024. Diabetes Care, 47(Suppl. 1), S1-S343.",
        "Bộ Y tế Việt Nam. (2020). Hướng dẫn chẩn đoán và điều trị đái tháo đường típ 2 (Ban hành kèm Quyết định số 5481/QĐ-BYT).",
        "World Gold Council. (2024). Gold Demand Trends Q1-Q4 2024: Central Bank Buying and Macro Drivers. https://www.gold.org/.",
        "Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. International Conference on Learning Representations (ICLR 2023).",
        "Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. Advances in Neural Information Processing Systems (NeurIPS 2023).",
        "Wang, L., Ma, C., Feng, X., Zhang, Z., Yang, H., Zhang, J., ... & Ji, H. (2024). A Survey on Large Language Model based Autonomous Agents. Frontiers of Computer Science.",
        "Wu, Q., Bansal, G., Zhang, J., Wu, Y., Li, B., Zhu, E., ... & Wang, C. (2023). AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation. Microsoft Research."
    ]

    for idx, ref in enumerate(refs, 1):
        add_p(f"[{idx}] {ref}", space_before=2, space_after=3)


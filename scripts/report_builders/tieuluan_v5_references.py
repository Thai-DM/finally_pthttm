# -*- coding: utf-8 -*-
"""
Module: tieuluan_v5_references.py
Xây dựng Danh mục Tài liệu Tham khảo chuẩn IEEE cho phiên bản V6 FINAL:
Bổ sung đầy đủ các công trình khoa học về Bệnh Tiểu đường, Reinforcement Learning, Multi-Agent Systems và Pima Dataset.
"""

from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

COLOR_TEXT = RGBColor(0x1F, 0x29, 0x37)
COLOR_HEADING_1 = RGBColor(0x1E, 0x3A, 0x8A)

REFERENCES_DATA = [
    "[1] S. Russell and P. Norvig, Artificial Intelligence: A Modern Approach, 4th ed. Hoboken, NJ: Pearson Education, 2020.",
    "[2] I. Goodfellow, Y. Bengio, and A. Courville, Deep Learning. Cambridge, MA: MIT Press, 2016.",
    "[3] C. M. Bishop, Pattern Recognition and Machine Learning. New York, NY: Springer, 2006.",
    "[4] Y. LeCun, L. Bottou, Y. Bengio, and P. Haffner, \"Gradient-based learning applied to document recognition,\" Proceedings of the IEEE, vol. 86, no. 11, pp. 2278-2324, Nov. 1998.",
    "[5] S. Hochreiter and J. Schmidhuber, \"Long short-term memory,\" Neural Computation, vol. 9, no. 8, pp. 1735-1780, Nov. 1997.",
    "[6] A. Krizhevsky, I. Sutskever, and G. E. Hinton, \"ImageNet classification with deep convolutional neural networks,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 25, 2012, pp. 1097-1105.",
    "[7] A. Vaswani et al., \"Attention is all you need,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017, pp. 5998-6008.",
    "[8] K. He, X. Zhang, S. Ren, and J. Sun, \"Deep residual learning for image recognition,\" in IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 2016, pp. 770-778.",
    "[9] W. H. Wolberg, W. N. Street, and O. L. Mangasarian, \"Breast Cancer Wisconsin (Diagnostic) Data Set,\" UCI Machine Learning Repository, 1995.",
    "[10] P. Cortez, A. Cerdeira, F. Almeida, T. Matos, and J. Reis, \"Modeling wine preferences by data mining from physicochemical properties,\" Decision Support Systems, vol. 47, no. 4, pp. 547-553, 2009.",
    "[11] H. Xiao, K. Rasul, and R. Vollgraf, \"Fashion-MNIST: a novel image dataset for benchmarking machine learning algorithms,\" arXiv preprint arXiv:1708.07747, 2017.",
    "[12] T. A. Almeida, J. M. G. Hidalgo, and A. Yamakami, \"Contributions to the study of SMS spam filtering: new collection and results,\" in ACM Symposium on Document Engineering (DocEng), 2011, pp. 259-262.",
    "[13] K. Simonyan and A. Zisserman, \"Very deep convolutional networks for large-scale image recognition,\" in International Conference on Learning Representations (ICLR), 2015.",
    "[14] K. Cho et al., \"Learning phrase representations using RNN encoder-decoder for statistical machine translation,\" in Conference on Empirical Methods in Natural Language Processing (EMNLP), 2014, pp. 1724-1734.",
    "[15] F. Chollet, Deep Learning with Python, 2nd ed. Shelter Island, NY: Manning Publications, 2021.",
    "[16] A. Paszke et al., \"PyTorch: An imperative style, high-performance deep learning library,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 32, 2019, pp. 8024-8035.",
    "[17] T. Mikolov, K. Chen, G. Corrado, and J. Dean, \"Efficient estimation of word representations in vector space,\" in International Conference on Learning Representations (ICLR) Workshop, 2013.",
    "[18] A. Bordes, N. Usunier, A. Garcia-Duran, J. Weston, and O. Yakhnenko, \"Translating embeddings for modeling multi-relational data,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 26, 2013, pp. 2787-2795.",
    "[19] P. Lewis et al., \"Retrieval-augmented generation for knowledge-intensive NLP tasks,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, 2020, pp. 9459-9474.",
    "[20] D. Edge et al., \"From local to global: A graph RAG approach to query-focused summarization,\" arXiv preprint arXiv:2404.16130, Apr. 2024.",
    "[21] Max Planck Institute for Biogeochemistry, \"Jena Climate Dataset (2009-2016),\" Weather Station Jena-Saalaue Meteorological Data, 2016. [Online]. Available: https://www.bgc-jena.mpg.de/wetter/",
    "[22] American Diabetes Association (ADA), \"Standards of Care in Diabetes—2024,\" Diabetes Care, vol. 47, no. Suppl. 1, pp. S1-S343, Jan. 2024.",
    "[23] R. S. Sutton and A. G. Barto, Reinforcement Learning: An Introduction, 2nd ed. Cambridge, MA: MIT Press, 2018.",
    "[24] M. Wooldridge, An Introduction to MultiAgent Systems, 2nd ed. Chichester, UK: John Wiley & Sons, 2009.",
    "[25] J. W. Smith, J. E. Everhart, W. C. Dickson, W. C. Knowler, and R. S. Johannes, \"Using the ADAP learning algorithm to forecast the onset of diabetes mellitus,\" in Proc. Annu. Symp. Comput. Appl. Med. Care, 1988, pp. 261-265.",
    "[26] B. Strack, J. P. DeShazo, C. Gennings, J. L. Olmo, S. Ventura, K. J. Cios, and J. N. Clore, \"Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records,\" BioMed Research International, vol. 2014, Article ID 781670, 2014. [Kaggle Dataset: https://www.kaggle.com/datasets/brandao/diabetes].",
    "[27] Kaggle & National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK), \"Pima Indians Diabetes Database,\" Kaggle Datasets, 2016. [Online]. Available: https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database."
]

def build_references_v5(enricher):
    enricher.add_h1("TÀI LIỆU THAM KHẢO")
    for ref_text in REFERENCES_DATA:
        p = enricher.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(ref_text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11)
        run.font.color.rgb = COLOR_TEXT
        enricher.collected_elements.append(p._p)

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2023/4/29 15:45
@Author  : alexanderwu
@File    : read_document.py
"""

# import docx  # 注释掉非关键库导入


def read_docx(file_path: str) -> list:
    """Open a docx file"""
    # doc = docx.Document(file_path)  # 注释掉docx依赖
    
    # 简化版本：返回空列表或提示信息
    print(f"Warning: docx reading is disabled. File: {file_path}")
    return ["docx reading is disabled to reduce dependencies"]

    # # Create an empty list to store paragraph contents
    # paragraphs_list = []
    # 
    # # Iterate through the paragraphs in the document and add their content to the list
    # for paragraph in doc.paragraphs:
    #     paragraphs_list.append(paragraph.text)
    # 
    # return paragraphs_list

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2026/1/15
@File    : simple_rag.py
@Desc    : 简单的RAG检索系统，不依赖复杂外部库
"""

import json
import os
from pathlib import Path
from typing import List, Optional


class SimpleRAG:
    """简单的RAG检索系统，基于关键词匹配"""
    
    def __init__(self, knowledge_base_path: str):
        """
        初始化RAG系统
        
        Args:
            knowledge_base_path: 知识库文件路径（支持.txt或.json格式）
        """
        self.knowledge_base_path = Path(knowledge_base_path)
        self.documents = []
        self.enabled = False
        
        if self.knowledge_base_path.exists():
            self._load_knowledge_base()
            self.enabled = True
        else:
            print(f"Warning: Knowledge base not found at {knowledge_base_path}")
    
    def _load_knowledge_base(self):
        """加载知识库"""
        try:
            if self.knowledge_base_path.suffix == '.json':
                with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.documents = data
                    elif isinstance(data, dict) and 'documents' in data:
                        self.documents = data['documents']
                    else:
                        self.documents = [data]
            else:  # .txt or other text files
                with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 按段落分割
                    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
                    self.documents = paragraphs
            
            print(f"Loaded {len(self.documents)} documents from {self.knowledge_base_path}")
        except Exception as e:
            print(f"Error loading knowledge base: {e}")
            self.documents = []
            self.enabled = False
    
    def retrieve(self, query: str, top_k: int = 3) -> List[str]:
        """
        检索相关文档
        
        Args:
            query: 查询文本
            top_k: 返回top k个最相关的文档
            
        Returns:
            相关文档列表
        """
        if not self.enabled or not self.documents:
            return []
        
        # 简单的关键词匹配评分
        query_lower = query.lower()
        # 对中文和英文都进行分词
        query_words = set()
        # 英文分词
        for word in query_lower.split():
            if word:
                query_words.add(word)
        # 中文字符级别匹配
        for char in query_lower:
            if '\u4e00' <= char <= '\u9fff':  # 中文字符范围
                query_words.add(char)
        
        scored_docs = []
        for doc in self.documents:
            if isinstance(doc, dict):
                # 如果是字典格式，提取文本内容
                doc_text = doc.get('content', '') or doc.get('text', '') or str(doc)
            else:
                doc_text = str(doc)
            
            doc_lower = doc_text.lower()
            
            # 计算匹配分数
            score = 0
            # 完整匹配
            if query_lower in doc_lower:
                score += 20
            
            # 关键词匹配（英文）
            doc_words = set(doc_lower.split())
            common_words = query_words & doc_words
            score += len(common_words) * 2
            
            # 中文字符匹配
            for char in query_lower:
                if '\u4e00' <= char <= '\u9fff' and char in doc_lower:
                    score += 1
            
            if score > 0:
                scored_docs.append((score, doc_text))
        
        # 按分数排序并返回top k
        scored_docs.sort(reverse=True, key=lambda x: x[0])
        return [doc for score, doc in scored_docs[:top_k]]
    
    def get_context(self, query: str, top_k: int = 3) -> str:
        """
        获取检索到的上下文文本
        
        Args:
            query: 查询文本
            top_k: 返回top k个最相关的文档
            
        Returns:
            格式化的上下文文本
        """
        if not self.enabled:
            return ""
        
        docs = self.retrieve(query, top_k)
        if not docs:
            return ""
        
        context = "\n\n=== 相关知识库内容 ===\n"
        for i, doc in enumerate(docs, 1):
            context += f"\n[知识{i}]\n{doc}\n"
        context += "\n=== 知识库内容结束 ===\n"
        
        return context


class RoleRAGManager:
    """角色RAG管理器"""
    
    # 默认知识库路径配置
    DEFAULT_KNOWLEDGE_BASE_DIR = Path("knowledge_base")
    
    # 角色到知识库文件的映射
    ROLE_KNOWLEDGE_MAP = {
        "ProductManager": "product_manager.txt",
        "Architect": "architect.txt",
        "Engineer": "engineer.txt",
        "Engineer2": "engineer.txt",
        "QaEngineer": "qa_engineer.txt",
        "DataAnalyst": "data_analyst.txt",
        "TeamLeader": "team_leader.txt",
    }
    
    def __init__(self, knowledge_base_dir: Optional[str] = None):
        """
        初始化RAG管理器
        
        Args:
            knowledge_base_dir: 知识库目录路径
        """
        if knowledge_base_dir:
            self.knowledge_base_dir = Path(knowledge_base_dir)
        else:
            self.knowledge_base_dir = self.DEFAULT_KNOWLEDGE_BASE_DIR
        
        self.rag_instances = {}
    
    def get_rag_for_role(self, role_name: str) -> Optional[SimpleRAG]:
        """
        获取角色对应的RAG实例
        
        Args:
            role_name: 角色名称
            
        Returns:
            RAG实例，如果不存在则返回None
        """
        if role_name in self.rag_instances:
            return self.rag_instances[role_name]
        
        # 查找对应的知识库文件
        kb_file = self.ROLE_KNOWLEDGE_MAP.get(role_name)
        if not kb_file:
            return None
        
        kb_path = self.knowledge_base_dir / kb_file
        rag = SimpleRAG(str(kb_path))
        
        if rag.enabled:
            self.rag_instances[role_name] = rag
            return rag
        
        return None

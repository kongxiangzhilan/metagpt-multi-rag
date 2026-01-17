#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试RAG功能
"""

from metagpt.rag.simple_rag import SimpleRAG, RoleRAGManager


def test_simple_rag():
    """测试SimpleRAG基本功能"""
    print("=" * 50)
    print("测试SimpleRAG基本功能")
    print("=" * 50)
    
    # 测试产品经理知识库
    rag = SimpleRAG("knowledge_base/product_manager.txt")
    
    if rag.enabled:
        print(f"✓ 知识库加载成功，共 {len(rag.documents)} 个文档")
        
        # 测试检索
        query = "如何编写PRD文档"
        print(f"\n查询: {query}")
        results = rag.retrieve(query, top_k=2)
        print(f"检索到 {len(results)} 个相关文档:")
        for i, doc in enumerate(results, 1):
            print(f"\n文档 {i}:")
            print(doc[:200] + "..." if len(doc) > 200 else doc)
        
        # 测试获取上下文
        context = rag.get_context(query, top_k=2)
        print(f"\n格式化上下文长度: {len(context)} 字符")
    else:
        print("✗ 知识库加载失败")


def test_role_rag_manager():
    """测试RoleRAGManager"""
    print("\n" + "=" * 50)
    print("测试RoleRAGManager")
    print("=" * 50)
    
    manager = RoleRAGManager()
    
    # 测试不同角色的RAG
    roles = ["ProductManager", "Architect", "Engineer", "QaEngineer", "DataAnalyst", "TeamLeader"]
    
    for role in roles:
        rag = manager.get_rag_for_role(role)
        if rag and rag.enabled:
            print(f"✓ {role}: 知识库已加载 ({len(rag.documents)} 个文档)")
        else:
            print(f"✗ {role}: 知识库未找到")


def test_retrieval_quality():
    """测试检索质量"""
    print("\n" + "=" * 50)
    print("测试检索质量")
    print("=" * 50)
    
    test_cases = [
        ("ProductManager", "用户故事怎么写", "product_manager.txt"),
        ("Architect", "微服务架构的优点", "architect.txt"),
        ("Engineer", "Python代码规范", "engineer.txt"),
        ("QaEngineer", "如何设计测试用例", "qa_engineer.txt"),
    ]
    
    for role, query, kb_file in test_cases:
        print(f"\n角色: {role}")
        print(f"查询: {query}")
        
        rag = SimpleRAG(f"knowledge_base/{kb_file}")
        if rag.enabled:
            results = rag.retrieve(query, top_k=1)
            if results:
                print(f"✓ 检索成功")
                print(f"相关内容: {results[0][:150]}...")
            else:
                print(f"✗ 未检索到相关内容")
        else:
            print(f"✗ 知识库未加载")


if __name__ == "__main__":
    test_simple_rag()
    test_role_rag_manager()
    test_retrieval_quality()
    
    print("\n" + "=" * 50)
    print("测试完成！")
    print("=" * 50)

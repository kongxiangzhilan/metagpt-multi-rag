#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Expert Knowledge Binding模块
"""

from metagpt.expert_knowledge_binding import (
    ExpertKnowledgeManager, ExpertProfile, ExpertiseLevel,
    KnowledgeItem, KnowledgeType, FailureCase, SuccessCase
)


def test_expert_registration():
    """测试专家注册功能"""
    print("=" * 50)
    print("测试专家注册功能")
    print("=" * 50)
    
    manager = ExpertKnowledgeManager()
    
    # 创建测试专家
    expert = ExpertProfile(
        expert_id="test_pm_001",
        name="测试产品经理",
        role="ProductManager",
        expertise_level=ExpertiseLevel.SENIOR,
        domains=["产品管理", "用户体验"],
        years_of_experience=5,
        specializations=["B2B产品", "数据分析"],
        working_style={"approach": "data_driven"},
        preferences={"documentation": "detailed"}
    )
    
    # 注册专家
    success = manager.register_expert(expert)
    print(f"专家注册: {'成功' if success else '失败'}")
    
    # 验证注册结果
    retrieved_kb = manager.get_expert_for_role("ProductManager")
    if retrieved_kb:
        print(f"✓ 成功获取专家: {retrieved_kb.expert_profile.name}")
        print(f"  角色: {retrieved_kb.expert_profile.role}")
        print(f"  专业水平: {retrieved_kb.expert_profile.expertise_level}")
        print(f"  专业领域: {', '.join(retrieved_kb.expert_profile.domains)}")
    else:
        print("✗ 未能获取专家")
    
    return manager


def test_knowledge_management():
    """测试知识管理功能"""
    print("\n" + "=" * 50)
    print("测试知识管理功能")
    print("=" * 50)
    
    manager = test_expert_registration()
    kb = manager.get_expert_for_role("ProductManager")
    
    if not kb:
        print("✗ 无法获取专家知识库")
        return
    
    # 添加知识条目
    knowledge_item = KnowledgeItem(
        id="test_knowledge_001",
        title="用户故事编写技巧",
        content="用户故事应该遵循INVEST原则：Independent, Negotiable, Valuable, Estimable, Small, Testable",
        knowledge_type=KnowledgeType.BEST_PRACTICE,
        domain="产品管理",
        tags=["用户故事", "需求分析", "敏捷开发"],
        confidence_score=0.9
    )
    
    success = kb.add_knowledge_item(knowledge_item)
    print(f"添加知识条目: {'成功' if success else '失败'}")
    
    # 添加失败案例
    failure_case = FailureCase(
        case_id="test_failure_001",
        title="需求变更频繁导致项目延期",
        description="由于需求变更管理不当，项目延期3个月",
        context={"project_type": "电商平台", "team_size": 8},
        root_causes=["需求不明确", "变更流程缺失"],
        warning_signs=["频繁的需求讨论", "开发进度缓慢"],
        lessons_learned=["建立变更管理流程", "需求冻结机制"],
        prevention_strategies=["需求评审", "变更影响评估"],
        severity=4,
        frequency=3,
        domain="产品管理",
        tags=["需求变更", "项目管理"]
    )
    
    success = kb.add_failure_case(failure_case)
    print(f"添加失败案例: {'成功' if success else '失败'}")
    
    # 添加成功案例
    success_case = SuccessCase(
        case_id="test_success_001",
        title="敏捷开发成功交付",
        description="采用敏捷开发方法，按时高质量交付产品",
        context={"methodology": "scrum", "team_size": 6},
        key_factors=["清晰的用户故事", "定期回顾"],
        best_practices=["每日站会", "迭代规划"],
        reusable_patterns=["Scrum框架", "用户故事模板"],
        metrics={"velocity": 25.0, "quality": 4.5},
        domain="产品管理",
        tags=["敏捷开发", "项目成功"]
    )
    
    success = kb.add_success_case(success_case)
    print(f"添加成功案例: {'成功' if success else '失败'}")
    
    # 显示统计信息
    stats = kb.get_knowledge_statistics()
    print(f"\n知识库统计:")
    print(f"  知识条目: {stats['knowledge_counts']['total_items']}")
    print(f"  失败案例: {stats['knowledge_counts']['failure_cases']}")
    print(f"  成功案例: {stats['knowledge_counts']['success_cases']}")
    
    return kb


def test_knowledge_search():
    """测试知识搜索功能"""
    print("\n" + "=" * 50)
    print("测试知识搜索功能")
    print("=" * 50)
    
    kb = test_knowledge_management()
    
    # 搜索知识条目
    print("搜索查询: '用户故事'")
    knowledge_results = kb.search_knowledge("用户故事", top_k=3)
    print(f"找到 {len(knowledge_results)} 个知识条目:")
    for item in knowledge_results:
        print(f"  - {item.title} ({item.knowledge_type.value})")
    
    # 搜索失败案例
    print("\n搜索失败案例: '需求变更'")
    failure_results = kb.search_failure_cases("需求变更", top_k=3)
    print(f"找到 {len(failure_results)} 个失败案例:")
    for case in failure_results:
        print(f"  - {case.title} (严重程度: {case.severity}/5)")
    
    # 搜索成功案例
    print("\n搜索成功案例: '敏捷开发'")
    success_results = kb.search_success_cases("敏捷开发", top_k=3)
    print(f"找到 {len(success_results)} 个成功案例:")
    for case in success_results:
        print(f"  - {case.title}")


def test_expert_recommendations():
    """测试专家建议功能"""
    print("\n" + "=" * 50)
    print("测试专家建议功能")
    print("=" * 50)
    
    kb = test_knowledge_management()
    
    # 获取专家建议
    context = {
        "task": "编写用户故事",
        "project_type": "电商平台",
        "team_size": 6,
        "methodology": "敏捷开发"
    }
    
    recommendations = kb.get_expert_recommendations(context, "需求分析")
    
    print("专家建议:")
    
    if recommendations["best_practices"]:
        print("\n最佳实践:")
        for practice in recommendations["best_practices"]:
            print(f"  - {practice['title']} (置信度: {practice['confidence']:.2f})")
    
    if recommendations["warnings"]:
        print("\n注意事项:")
        for warning in recommendations["warnings"]:
            print(f"  - {warning['title']}")
    
    if recommendations["relevant_cases"]["failure"]:
        print("\n相关失败案例:")
        for case in recommendations["relevant_cases"]["failure"]:
            print(f"  - {case['title']} (严重程度: {case['severity']}/5)")
            print(f"    预防策略: {', '.join(case['prevention_strategies'][:2])}")
    
    if recommendations["relevant_cases"]["success"]:
        print("\n相关成功案例:")
        for case in recommendations["relevant_cases"]["success"]:
            print(f"  - {case['title']}")
            print(f"    关键因素: {', '.join(case['key_factors'][:2])}")
    
    if recommendations["suggestions"]:
        print("\n个性化建议:")
        for suggestion in recommendations["suggestions"]:
            print(f"  - {suggestion}")


def test_knowledge_effectiveness():
    """测试知识有效性跟踪"""
    print("\n" + "=" * 50)
    print("测试知识有效性跟踪")
    print("=" * 50)
    
    kb = test_knowledge_management()
    
    # 模拟知识使用和反馈
    knowledge_id = "test_knowledge_001"
    
    print(f"模拟知识使用: {knowledge_id}")
    
    # 模拟几次成功使用
    for i in range(3):
        kb.update_knowledge_effectiveness(knowledge_id, success=True)
        print(f"  使用 {i+1}: 成功")
    
    # 模拟一次失败使用
    kb.update_knowledge_effectiveness(knowledge_id, success=False)
    print("  使用 4: 失败")
    
    # 检查更新后的统计
    if knowledge_id in kb.knowledge_items:
        item = kb.knowledge_items[knowledge_id]
        print(f"\n知识条目统计:")
        print(f"  使用次数: {item.usage_count}")
        print(f"  成功率: {item.success_rate:.2f}")
        print(f"  最后更新: {item.updated_at}")


def test_persistence():
    """测试持久化功能"""
    print("\n" + "=" * 50)
    print("测试持久化功能")
    print("=" * 50)
    
    kb = test_knowledge_management()
    
    # 保存知识库
    success = kb.save_knowledge_base("test_expert_kb.json")
    print(f"保存知识库: {'成功' if success else '失败'}")
    
    # 创建新的知识库实例并加载
    new_kb = kb.__class__(kb.expert_profile, "test_expert_kb.json")
    
    print(f"加载知识库:")
    print(f"  专家姓名: {new_kb.expert_profile.name}")
    print(f"  知识条目: {len(new_kb.knowledge_items)}")
    print(f"  失败案例: {len(new_kb.failure_cases)}")
    print(f"  成功案例: {len(new_kb.success_cases)}")


def test_template_creation():
    """测试模板创建功能"""
    print("\n" + "=" * 50)
    print("测试模板创建功能")
    print("=" * 50)
    
    manager = ExpertKnowledgeManager()
    
    # 从模板创建不同角色的专家
    roles = ["ProductManager", "Architect", "Engineer", "QaEngineer"]
    
    for role in roles:
        expert_id = manager.create_expert_from_template(
            role=role,
            expert_name=f"模板{role}",
            expertise_level=ExpertiseLevel.SENIOR
        )
        
        if expert_id:
            print(f"✓ 创建 {role} 专家: {expert_id}")
            kb = manager.get_expert_by_id(expert_id)
            if kb:
                print(f"  专业领域: {', '.join(kb.expert_profile.domains)}")
                print(f"  专业特长: {', '.join(kb.expert_profile.specializations)}")
        else:
            print(f"✗ 创建 {role} 专家失败")
    
    # 显示系统统计
    stats = manager.get_system_statistics()
    print(f"\n系统统计:")
    print(f"  总专家数: {stats['total_experts']}")
    print(f"  按角色分布: {stats['experts_by_role']}")
    print(f"  按专业水平分布: {stats['expertise_levels']}")


def main():
    """主测试函数"""
    print("Expert Knowledge Binding 模块测试")
    print("=" * 60)
    
    try:
        test_expert_registration()
        test_knowledge_management()
        test_knowledge_search()
        test_expert_recommendations()
        test_knowledge_effectiveness()
        test_persistence()
        test_template_creation()
        
        print("\n" + "=" * 60)
        print("✓ 所有测试完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
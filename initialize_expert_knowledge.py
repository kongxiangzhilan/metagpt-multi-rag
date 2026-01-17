#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
初始化专家知识库示例数据
"""

from metagpt.expert_knowledge_binding import (
    ExpertKnowledgeManager, ExpertProfile, ExpertiseLevel,
    KnowledgeItem, KnowledgeType, FailureCase, SuccessCase
)


def create_sample_experts():
    """创建示例专家"""
    manager = ExpertKnowledgeManager()
    
    # 创建产品经理专家
    pm_expert = ExpertProfile(
        expert_id="pm_alice_chen",
        name="Alice Chen",
        role="ProductManager",
        expertise_level=ExpertiseLevel.SENIOR,
        domains=["产品管理", "用户体验", "数据分析", "市场研究"],
        years_of_experience=8,
        specializations=["B2B产品", "SaaS平台", "用户增长", "产品策略"],
        working_style={
            "communication": "数据驱动",
            "decision_making": "用户导向",
            "planning": "敏捷迭代"
        },
        preferences={
            "documentation": "详细的PRD文档",
            "user_research": "定量+定性结合",
            "feature_prioritization": "RICE模型"
        },
        bio="Alice是一位资深产品经理，在SaaS和B2B产品领域有丰富经验，擅长通过数据分析驱动产品决策。"
    )
    
    # 创建架构师专家
    arch_expert = ExpertProfile(
        expert_id="arch_bob_wang",
        name="Bob Wang",
        role="Architect",
        expertise_level=ExpertiseLevel.EXPERT,
        domains=["系统架构", "微服务", "分布式系统", "性能优化"],
        years_of_experience=12,
        specializations=["云原生架构", "高并发系统", "数据架构", "安全架构"],
        working_style={
            "approach": "系统性思考",
            "documentation": "架构图+文档",
            "technology_selection": "稳定性优先"
        },
        preferences={
            "architecture_pattern": "微服务+事件驱动",
            "database": "读写分离+分库分表",
            "caching": "多层缓存策略"
        },
        bio="Bob是一位资深系统架构师，专注于大规模分布式系统设计，在电商和金融领域有丰富的架构经验。"
    )
    
    # 创建工程师专家
    eng_expert = ExpertProfile(
        expert_id="eng_carol_li",
        name="Carol Li",
        role="Engineer",
        expertise_level=ExpertiseLevel.SENIOR,
        domains=["全栈开发", "代码质量", "DevOps", "性能优化"],
        years_of_experience=6,
        specializations=["React/Node.js", "Python/Django", "Docker/K8s", "CI/CD"],
        working_style={
            "coding_style": "Clean Code",
            "testing": "TDD",
            "code_review": "严格审查"
        },
        preferences={
            "frontend": "React + TypeScript",
            "backend": "Python + FastAPI",
            "database": "PostgreSQL",
            "deployment": "容器化部署"
        },
        bio="Carol是一位全栈工程师，注重代码质量和工程实践，在Web应用开发和DevOps方面经验丰富。"
    )
    
    # 注册专家
    manager.register_expert(pm_expert)
    manager.register_expert(arch_expert)
    manager.register_expert(eng_expert)
    
    return manager


def add_sample_knowledge(manager: ExpertKnowledgeManager):
    """添加示例知识"""
    
    # 为产品经理添加知识
    pm_kb = manager.get_expert_for_role("ProductManager")
    if pm_kb:
        # 添加最佳实践
        pm_kb.add_knowledge_item(KnowledgeItem(
            id="pm_prd_best_practice",
            title="PRD文档编写最佳实践",
            content="""
PRD文档应该包含以下核心要素：
1. 产品概述：清晰的产品定位和价值主张
2. 用户画像：目标用户群体和使用场景
3. 功能需求：详细的功能描述和用户故事
4. 非功能需求：性能、安全、兼容性要求
5. 验收标准：明确的测试和验收条件
6. 优先级排序：基于业务价值和技术复杂度

关键原则：
- 保持文档的可读性和可维护性
- 使用用户故事格式描述需求
- 包含必要的原型图和流程图
- 定期更新和版本控制
            """,
            knowledge_type=KnowledgeType.BEST_PRACTICE,
            domain="产品管理",
            tags=["PRD", "文档", "需求分析"],
            confidence_score=0.95
        ))
        
        # 添加失败案例
        pm_kb.add_failure_case(FailureCase(
            case_id="pm_failure_vague_requirements",
            title="需求描述模糊导致开发返工",
            description="在某个电商项目中，由于PRD中的搜索功能需求描述过于模糊，开发团队对需求理解不一致，导致开发完成后与预期不符，需要大量返工。",
            context={
                "project_type": "电商平台",
                "team_size": 8,
                "timeline": "紧急项目",
                "stakeholders": ["产品", "开发", "测试", "运营"]
            },
            root_causes=[
                "需求描述缺乏具体的用户场景",
                "没有提供详细的交互流程",
                "缺少边界条件和异常处理说明",
                "验收标准不明确"
            ],
            warning_signs=[
                "开发团队频繁询问需求细节",
                "不同开发人员对需求理解不一致",
                "缺少原型图或线框图",
                "验收标准过于简单"
            ],
            lessons_learned=[
                "需求描述必须包含具体的用户场景",
                "提供详细的交互流程图",
                "明确边界条件和异常处理",
                "制定详细的验收标准"
            ],
            prevention_strategies=[
                "使用用户故事模板",
                "提供原型图和流程图",
                "与开发团队进行需求评审",
                "建立需求变更管理流程"
            ],
            severity=4,
            frequency=3,
            domain="产品管理",
            tags=["需求分析", "沟通", "返工"]
        ))
        
        # 添加成功案例
        pm_kb.add_success_case(SuccessCase(
            case_id="pm_success_user_story_driven",
            title="用户故事驱动的敏捷开发成功案例",
            description="在某个在线教育平台项目中，采用用户故事驱动的开发方式，通过详细的用户故事和验收标准，实现了高质量的产品交付。",
            context={
                "project_type": "在线教育平台",
                "team_size": 12,
                "development_method": "敏捷开发",
                "duration": "6个月"
            },
            key_factors=[
                "详细的用户故事编写",
                "明确的验收标准",
                "定期的用户反馈收集",
                "跨团队协作良好"
            ],
            best_practices=[
                "使用标准的用户故事模板",
                "每个故事都有明确的验收标准",
                "定期进行用户故事评审",
                "建立用户反馈循环"
            ],
            reusable_patterns=[
                "用户故事模板",
                "验收标准检查清单",
                "用户反馈收集流程"
            ],
            metrics={
                "需求变更率": 0.15,
                "用户满意度": 4.2,
                "按时交付率": 0.95,
                "缺陷率": 0.08
            },
            domain="产品管理",
            tags=["用户故事", "敏捷开发", "质量交付"]
        ))
    
    # 为架构师添加知识
    arch_kb = manager.get_expert_for_role("Architect")
    if arch_kb:
        # 添加反模式
        arch_kb.add_knowledge_item(KnowledgeItem(
            id="arch_antipattern_monolith",
            title="单体架构的常见陷阱",
            content="""
单体架构在以下情况下容易出现问题：

1. 代码耦合度过高
   - 模块间依赖复杂
   - 难以独立测试和部署
   - 技术债务累积

2. 数据库设计问题
   - 所有模块共享同一个数据库
   - 数据模型混乱
   - 性能瓶颈难以解决

3. 团队协作困难
   - 多个团队修改同一代码库
   - 代码冲突频繁
   - 发布协调复杂

避免策略：
- 采用模块化设计
- 明确模块边界
- 使用领域驱动设计
- 考虑微服务拆分时机
            """,
            knowledge_type=KnowledgeType.ANTI_PATTERN,
            domain="系统架构",
            tags=["单体架构", "微服务", "模块化"],
            confidence_score=0.9
        ))
        
        # 添加失败案例
        arch_kb.add_failure_case(FailureCase(
            case_id="arch_failure_premature_microservices",
            title="过早微服务化导致的复杂性爆炸",
            description="某创业公司在产品初期就采用了微服务架构，由于业务边界不清晰，导致服务拆分不合理，系统复杂度急剧增加，开发效率严重下降。",
            context={
                "company_stage": "创业公司",
                "team_size": 5,
                "business_maturity": "早期",
                "technical_debt": "高"
            },
            root_causes=[
                "业务边界不清晰",
                "团队规模不足以支撑微服务",
                "缺乏微服务治理经验",
                "过度设计"
            ],
            warning_signs=[
                "服务数量超过团队规模",
                "服务间调用关系复杂",
                "部署和监控困难",
                "开发效率下降"
            ],
            lessons_learned=[
                "先从单体架构开始",
                "等业务边界清晰后再拆分",
                "团队规模要匹配架构复杂度",
                "渐进式架构演进"
            ],
            prevention_strategies=[
                "采用模块化单体架构",
                "建立清晰的业务边界",
                "投资基础设施和工具",
                "培养团队微服务能力"
            ],
            severity=5,
            frequency=2,
            domain="系统架构",
            tags=["微服务", "过度设计", "复杂性"]
        ))
    
    # 为工程师添加知识
    eng_kb = manager.get_expert_for_role("Engineer")
    if eng_kb:
        # 添加最佳实践
        eng_kb.add_knowledge_item(KnowledgeItem(
            id="eng_code_review_best_practice",
            title="代码审查最佳实践",
            content="""
有效的代码审查应该关注以下方面：

1. 代码质量
   - 代码可读性和可维护性
   - 命名规范和注释质量
   - 代码结构和设计模式

2. 功能正确性
   - 业务逻辑实现是否正确
   - 边界条件处理
   - 错误处理机制

3. 性能和安全
   - 潜在的性能问题
   - 安全漏洞检查
   - 资源使用优化

4. 测试覆盖
   - 单元测试完整性
   - 测试用例质量
   - 集成测试考虑

审查流程：
- 小批量提交，便于审查
- 提供清晰的提交说明
- 及时响应审查意见
- 建设性的反馈文化
            """,
            knowledge_type=KnowledgeType.BEST_PRACTICE,
            domain="软件开发",
            tags=["代码审查", "质量保证", "团队协作"],
            confidence_score=0.92
        ))


def main():
    """主函数"""
    print("=" * 60)
    print("初始化专家知识库")
    print("=" * 60)
    
    # 创建专家
    print("创建示例专家...")
    manager = create_sample_experts()
    
    # 添加知识
    print("添加示例知识...")
    add_sample_knowledge(manager)
    
    # 保存知识库
    print("保存知识库...")
    manager.save_all_knowledge_bases()
    
    # 显示统计信息
    print("\n" + "=" * 40)
    print("专家知识库统计")
    print("=" * 40)
    
    experts = manager.list_experts()
    for expert in experts:
        print(f"\n专家: {expert['name']} ({expert['role']})")
        print(f"  专业水平: {expert['expertise_level']}")
        print(f"  专业领域: {', '.join(expert['domains'])}")
        print(f"  知识条目: {expert['knowledge_count']}")
        print(f"  成功案例: {expert['success_cases']}")
        print(f"  失败案例: {expert['failure_cases']}")
    
    # 测试知识检索
    print("\n" + "=" * 40)
    print("测试知识检索")
    print("=" * 40)
    
    # 测试产品经理知识检索
    pm_kb = manager.get_expert_for_role("ProductManager")
    if pm_kb:
        print("\n产品经理专家建议 - 查询: 'PRD文档编写'")
        recommendations = pm_kb.get_expert_recommendations(
            context={"task": "编写PRD文档", "project_type": "电商平台"},
            task_type="文档编写"
        )
        
        if recommendations["best_practices"]:
            print("最佳实践:")
            for practice in recommendations["best_practices"]:
                print(f"  - {practice['title']} (置信度: {practice['confidence']:.2f})")
        
        if recommendations["warnings"]:
            print("注意事项:")
            for warning in recommendations["warnings"]:
                print(f"  - {warning['title']}")
        
        if recommendations["relevant_cases"]["failure"]:
            print("相关失败案例:")
            for case in recommendations["relevant_cases"]["failure"]:
                print(f"  - {case['title']} (严重程度: {case['severity']}/5)")
    
    # 测试架构师知识检索
    arch_kb = manager.get_expert_for_role("Architect")
    if arch_kb:
        print("\n架构师专家建议 - 查询: '微服务架构设计'")
        recommendations = arch_kb.get_expert_recommendations(
            context={"task": "设计微服务架构", "team_size": 5},
            task_type="架构设计"
        )
        
        if recommendations["warnings"]:
            print("架构警告:")
            for warning in recommendations["warnings"]:
                print(f"  - {warning['title']}")
        
        if recommendations["relevant_cases"]["failure"]:
            print("相关失败案例:")
            for case in recommendations["relevant_cases"]["failure"]:
                print(f"  - {case['title']}")
                print(f"    根本原因: {', '.join(case['root_causes'][:2])}")
    
    print("\n" + "=" * 60)
    print("专家知识库初始化完成！")
    print("知识库文件保存在: expert_knowledge/ 目录")
    print("=" * 60)


if __name__ == "__main__":
    main()
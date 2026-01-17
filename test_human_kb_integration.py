#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Human-KB One-to-One架构的完整集成
"""

import json
from pathlib import Path

from metagpt.human_machine_meeting import HumanMachineMeeting
from metagpt.expert_knowledge_binding import ExpertKnowledgeManager
from metagpt.enhanced_role import ExpertRole, ExpertRoleFactory


def test_complete_workflow():
    """测试完整的工作流程"""
    print("=" * 70)
    print("Human-KB One-to-One 架构完整测试")
    print("=" * 70)
    
    # 第一步：人机会议 - 高带宽初始化
    print("\n🤖 第一步：人机会议 - 高带宽初始化")
    print("-" * 50)
    
    meeting = HumanMachineMeeting("integration_test_session")
    
    # 模拟完整的会议流程
    initial_input = "开发一个智能客服系统，需要支持自然语言处理、知识库搜索、人工转接等功能"
    
    print(f"用户输入: {initial_input}")
    response = meeting.start_meeting(initial_input)
    print(f"系统响应: {response['message']}")
    
    # 模拟多轮对话
    conversation_rounds = [
        "这个系统主要解决客服效率低下的问题，目标用户是企业客服部门，预期6个月内完成",
        "核心功能包括：1.智能问答 2.知识库管理 3.对话路由 4.数据分析，性能要求响应时间<2秒",
        "需要产品经理、AI工程师、后端工程师、前端工程师、测试工程师参与项目",
        "主要任务：需求分析、算法开发、系统架构设计、前后端开发、测试部署",
        "以上理解正确，项目规划合理，可以开始执行"
    ]
    
    for i, user_input in enumerate(conversation_rounds):
        print(f"\n轮次 {i+1}: {user_input[:50]}...")
        response = meeting.process_response(user_input)
        
        if response.get('status') == 'completed':
            print("✅ 人机会议完成！")
            break
        elif 'phase_completed' in response:
            print(f"✅ 完成阶段: {response['phase_completed']}")
    
    # 获取高密度上下文
    if response.get('status') == 'completed':
        high_density_context = response['high_density_context']
        print(f"\n📊 收集信息统计:")
        print(f"  - 角色需求: {len(high_density_context['role_requirements'])}个")
        print(f"  - 任务定义: {len(high_density_context['task_definitions'])}个")
        print(f"  - 对话轮次: {high_density_context['metadata']['meeting_duration']}")
    
    # 第二步：专家知识绑定
    print("\n🧠 第二步：专家知识绑定")
    print("-" * 50)
    
    # 初始化专家知识管理器
    expert_manager = ExpertKnowledgeManager()
    
    # 从模板创建专家（模拟已有专家知识库）
    expert_roles = ["ProductManager", "Architect", "Engineer"]
    created_experts = []
    
    for role in expert_roles:
        expert_id = expert_manager.create_expert_from_template(
            role=role,
            expert_name=f"资深{role}专家",
            expertise_level="senior"
        )
        if expert_id:
            created_experts.append((role, expert_id))
            print(f"✅ 创建专家: {role} -> {expert_id}")
    
    # 第三步：创建专家角色团队
    print("\n👥 第三步：创建专家角色团队")
    print("-" * 50)
    
    role_factory = ExpertRoleFactory(expert_manager)
    
    # 模拟角色类（简化版）
    class MockProductManager(ExpertRole):
        def __init__(self, **kwargs):
            super().__init__(
                profile="ProductManager",
                goal="负责产品需求分析和管理",
                **kwargs
            )
    
    class MockArchitect(ExpertRole):
        def __init__(self, **kwargs):
            super().__init__(
                profile="Architect", 
                goal="负责系统架构设计",
                **kwargs
            )
    
    class MockEngineer(ExpertRole):
        def __init__(self, **kwargs):
            super().__init__(
                profile="Engineer",
                goal="负责系统开发实现", 
                **kwargs
            )
    
    # 创建专家角色实例
    expert_team = []
    role_classes = {
        "ProductManager": MockProductManager,
        "Architect": MockArchitect, 
        "Engineer": MockEngineer
    }
    
    for role_name, expert_id in created_experts:
        if role_name in role_classes:
            expert_role = role_factory.create_expert_role(
                role_class=role_classes[role_name],
                meeting_context=high_density_context if 'high_density_context' in locals() else {},
                expert_id=expert_id
            )
            expert_team.append(expert_role)
            print(f"✅ 创建专家角色: {role_name}")
    
    # 第四步：测试专家知识应用
    print("\n🔍 第四步：测试专家知识应用")
    print("-" * 50)
    
    for expert_role in expert_team:
        print(f"\n测试角色: {expert_role.profile}")
        
        # 构建任务上下文
        task_context = {
            "project_type": "智能客服系统",
            "phase": "需求分析",
            "team_size": 5,
            "timeline": "6个月"
        }
        
        # 获取专家建议
        recommendations = expert_role.get_expert_recommendations(
            task_context, 
            task_type="系统设计"
        )
        
        print(f"  专家绑定状态: {'✅' if expert_role.expert_knowledge_base else '❌'}")
        
        if expert_role.expert_knowledge_base:
            expert_name = expert_role.expert_knowledge_base.expert_profile.name
            print(f"  绑定专家: {expert_name}")
            
            # 显示建议统计
            best_practices_count = len(recommendations.get("best_practices", []))
            warnings_count = len(recommendations.get("warnings", []))
            failure_cases_count = len(recommendations.get("relevant_cases", {}).get("failure", []))
            success_cases_count = len(recommendations.get("relevant_cases", {}).get("success", []))
            
            print(f"  最佳实践: {best_practices_count}个")
            print(f"  警告信息: {warnings_count}个") 
            print(f"  失败案例: {failure_cases_count}个")
            print(f"  成功案例: {success_cases_count}个")
        
        # 测试失败案例检查
        planned_action = f"为{expert_role.profile}设计{task_context['project_type']}的解决方案"
        failure_warnings = expert_role.check_against_failure_cases(planned_action, task_context)
        
        if failure_warnings:
            print(f"  ⚠️  发现 {len(failure_warnings)} 个潜在风险")
            for warning in failure_warnings[:1]:  # 只显示第一个
                print(f"    - {warning['case_title']} (相似度: {warning['similarity_score']:.2f})")
        else:
            print(f"  ✅ 未发现明显风险")
    
    # 第五步：模拟协作执行
    print("\n🚀 第五步：模拟协作执行")
    print("-" * 50)
    
    # 模拟任务执行和知识应用
    for i, expert_role in enumerate(expert_team):
        print(f"\n{expert_role.profile} 执行任务...")
        
        # 模拟任务上下文
        task_contexts = [
            {"task": "需求分析", "complexity": "medium"},
            {"task": "架构设计", "complexity": "high"}, 
            {"task": "代码实现", "complexity": "medium"}
        ]
        
        if i < len(task_contexts):
            context = task_contexts[i]
            
            # 获取专家建议
            recommendations = expert_role.get_expert_recommendations(context)
            
            # 模拟知识应用效果
            success = True  # 模拟成功
            
            # 提供反馈（如果有具体的知识ID）
            for practice in recommendations.get("best_practices", []):
                if "id" in practice:
                    expert_role.provide_knowledge_feedback(practice["id"], success)
            
            print(f"  任务: {context['task']}")
            print(f"  应用建议: {len(recommendations.get('best_practices', []))}个")
            print(f"  执行结果: {'✅ 成功' if success else '❌ 失败'}")
    
    # 第六步：统计和总结
    print("\n📈 第六步：统计和总结")
    print("-" * 50)
    
    print("\n专家团队统计:")
    for expert_role in expert_team:
        stats = expert_role.get_expert_statistics()
        print(f"\n{expert_role.profile}:")
        print(f"  专家绑定: {'是' if stats['expert_bound'] else '否'}")
        if stats['expert_bound']:
            print(f"  专家姓名: {stats.get('expert_name', 'N/A')}")
            print(f"  专业水平: {stats.get('expert_level', 'N/A')}")
            print(f"  知识条目: {stats.get('total_knowledge_items', 0)}个")
        print(f"  知识使用次数: {stats['knowledge_usage_count']}")
        print(f"  应用建议次数: {stats['recommendations_applied']}")
    
    # 系统整体统计
    system_stats = expert_manager.get_system_statistics()
    print(f"\n系统整体统计:")
    print(f"  注册专家: {system_stats['total_experts']}位")
    print(f"  知识条目总数: {system_stats['total_knowledge_items']}个")
    print(f"  成功案例: {system_stats['total_success_cases']}个")
    print(f"  失败案例: {system_stats['total_failure_cases']}个")
    
    print("\n" + "=" * 70)
    print("🎉 Human-KB One-to-One 架构测试完成！")
    print("=" * 70)
    
    # 保存测试结果
    test_results = {
        "meeting_completed": response.get('status') == 'completed' if 'response' in locals() else False,
        "experts_created": len(created_experts),
        "expert_roles_created": len(expert_team),
        "system_statistics": system_stats,
        "role_statistics": [expert_role.get_expert_statistics() for expert_role in expert_team]
    }
    
    with open("integration_test_results.json", "w", encoding="utf-8") as f:
        json.dump(test_results, f, ensure_ascii=False, indent=2)
    
    print(f"📄 测试结果已保存到: integration_test_results.json")
    
    return test_results


def test_conflict_resolution():
    """测试冲突解决机制"""
    print("\n" + "=" * 50)
    print("测试冲突解决机制")
    print("=" * 50)
    
    # 创建专家管理器和角色
    expert_manager = ExpertKnowledgeManager()
    expert_id = expert_manager.create_expert_from_template("Architect", "测试架构师")
    
    if not expert_id:
        print("❌ 无法创建测试专家")
        return
    
    # 创建专家角色
    role_factory = ExpertRoleFactory(expert_manager)
    
    class TestArchitect(ExpertRole):
        def __init__(self, **kwargs):
            super().__init__(profile="Architect", goal="测试架构设计", **kwargs)
    
    expert_role = role_factory.create_expert_role(
        role_class=TestArchitect,
        expert_id=expert_id
    )
    
    # 测试场景：计划采用微服务架构
    planned_action = "为小团队项目设计微服务架构"
    context = {
        "team_size": 3,
        "project_stage": "初期",
        "business_complexity": "简单"
    }
    
    print(f"计划行动: {planned_action}")
    print(f"项目上下文: {context}")
    
    # 检查冲突
    warnings = expert_role.check_against_failure_cases(planned_action, context)
    
    if warnings:
        print(f"\n⚠️  发现 {len(warnings)} 个潜在冲突:")
        for warning in warnings:
            print(f"\n冲突案例: {warning['case_title']}")
            print(f"相似度: {warning['similarity_score']:.2f}")
            print(f"严重程度: {warning['severity']}/5")
            print(f"根本原因: {', '.join(warning['root_causes'][:2])}")
            print(f"预防策略: {', '.join(warning['prevention_strategies'][:2])}")
    else:
        print("✅ 未发现明显冲突")
    
    # 获取替代建议
    recommendations = expert_role.get_expert_recommendations(context, "架构设计")
    
    if recommendations.get("best_practices"):
        print(f"\n💡 专家建议:")
        for practice in recommendations["best_practices"][:2]:
            print(f"  - {practice['title']}")


if __name__ == "__main__":
    # 运行完整测试
    test_results = test_complete_workflow()
    
    # 运行冲突解决测试
    test_conflict_resolution()
    
    print(f"\n🏁 所有测试完成！")
    print(f"详细结果请查看: integration_test_results.json")
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Human-Machine Meeting模块
"""

import json
from metagpt.human_machine_meeting import HumanMachineMeeting, MeetingPhase


def test_meeting_flow():
    """测试完整的会议流程"""
    print("=" * 60)
    print("Human-Machine Meeting 测试")
    print("=" * 60)
    
    # 初始化会议
    meeting = HumanMachineMeeting()
    
    # 模拟用户输入
    initial_input = "我想开发一个在线教育平台，主要面向K12学生，需要包含视频课程、在线作业、学习进度跟踪等功能"
    
    print(f"用户初始输入: {initial_input}")
    print("-" * 60)
    
    # 开始会议
    response = meeting.start_meeting(initial_input)
    print(f"阶段: {response['phase']}")
    print(f"进度: {response['progress']['progress_percentage']:.1f}%")
    print(f"问题: {response['question']}")
    print()
    
    # 模拟多轮对话
    test_responses = [
        # 初始化阶段回答
        "这个平台主要解决传统教育资源分配不均的问题，让优质教育资源能够触达更多学生。主要利益相关者包括学生、家长、老师和学校管理者。预期在6个月内完成MVP版本。",
        "项目的核心目标是提高学习效率和教学质量，预算控制在100万以内，需要支持至少1000个并发用户。",
        
        # 需求收集阶段回答
        "核心功能按优先级排序：1.视频播放和管理 2.作业系统 3.学习进度跟踪 4.师生互动 5.数据分析报告。性能要求是视频加载时间不超过3秒，系统可用性99.9%。",
        "需要集成第三方支付系统、视频CDN服务、消息推送服务。用户主要是6-18岁学生和他们的老师。成功标准是用户活跃度达到70%，课程完成率超过80%。",
        
        # 角色定义阶段回答
        "需要产品经理负责需求管理，架构师设计系统架构，前端工程师开发用户界面，后端工程师开发API，测试工程师保证质量，数据分析师分析用户行为。",
        "产品经理需要有教育行业经验，架构师要熟悉高并发系统设计，工程师要有相关技术栈经验。",
        
        # 任务分解阶段回答
        "主要任务包括：需求分析和原型设计、系统架构设计、数据库设计、用户认证系统开发、视频管理系统开发、作业系统开发、前端界面开发、API开发、测试和部署。",
        "任务依赖关系：需求分析→架构设计→数据库设计→后端开发→前端开发→集成测试→部署上线。关键路径是视频系统和用户系统的开发。",
        
        # 验证阶段回答
        "理解基本准确，但需要补充移动端适配的需求，还有数据安全和隐私保护的要求。角色分工合理，任务分解也比较完整。",
        "还需要考虑系统的扩展性，以及后期运营和维护的人员配置。"
    ]
    
    # 逐个处理回答
    for i, user_response in enumerate(test_responses):
        print(f"用户回答 {i+1}: {user_response}")
        print("-" * 40)
        
        response = meeting.process_response(user_response)
        
        print(f"当前阶段: {response.get('phase', 'unknown')}")
        print(f"进度: {response.get('progress', {}).get('progress_percentage', 0):.1f}%")
        
        if 'phase_completed' in response:
            print(f"✓ 完成阶段: {response['phase_completed']}")
        
        if response.get('status') == 'completed':
            print("🎉 会议完成!")
            print(f"会议总结: {response['meeting_summary']}")
            print("\n高密度上下文:")
            print(json.dumps(response['high_density_context'], ensure_ascii=False, indent=2))
            break
        else:
            print(f"下一个问题: {response.get('question', '无')}")
        
        print()
    
    # 显示最终状态
    status = meeting.get_meeting_status()
    print("\n" + "=" * 60)
    print("最终会议状态:")
    print(f"会话ID: {status['session_id']}")
    print(f"当前阶段: {status['current_phase']}")
    print(f"是否完成: {status['is_completed']}")
    print(f"上下文摘要: {json.dumps(status['context_summary'], ensure_ascii=False, indent=2)}")


def test_meeting_persistence():
    """测试会议持久化功能"""
    print("\n" + "=" * 60)
    print("测试会议持久化")
    print("=" * 60)
    
    # 创建一个会议并进行一些交互
    meeting1 = HumanMachineMeeting("test_session_123")
    response1 = meeting1.start_meeting("开发一个电商网站")
    meeting1.process_response("这是一个B2C电商平台，主要销售电子产品")
    
    print(f"原始会议状态: {meeting1.current_phase}")
    
    # 保存会议记录（在process_response中自动保存）
    meeting1._save_meeting_record()
    
    # 加载会议
    meeting2 = HumanMachineMeeting.load_meeting("test_session_123")
    
    if meeting2:
        print(f"加载的会议状态: {meeting2.current_phase}")
        print(f"对话历史长度: {len(meeting2.conversation_history)}")
        print("✓ 会议持久化测试成功")
    else:
        print("✗ 会议加载失败")


def test_context_extraction():
    """测试上下文提取功能"""
    print("\n" + "=" * 60)
    print("测试上下文提取")
    print("=" * 60)
    
    meeting = HumanMachineMeeting()
    
    # 测试不同类型的信息提取
    test_inputs = [
        "项目名称叫做智能客服系统，主要目标是提高客户服务效率",
        "核心功能包括自动回复、人工转接、知识库搜索，性能要求响应时间小于1秒",
        "需要产品经理、AI工程师、后端开发工程师、前端工程师参与",
        "主要任务有需求分析、算法开发、接口设计、前端开发、测试部署"
    ]
    
    meeting.start_meeting("开发智能客服系统")
    
    for input_text in test_inputs:
        meeting.process_response(input_text)
    
    # 检查提取的信息
    print("提取的项目信息:")
    print(f"- 项目名称: {meeting.meeting_context.project_name}")
    print(f"- 业务目标: {meeting.meeting_context.business_goals}")
    print(f"- 技术需求: {meeting.meeting_context.technical_requirements}")
    
    print(f"\n识别的角色 ({len(meeting.role_requirements)}个):")
    for role_name, role_req in meeting.role_requirements.items():
        print(f"- {role_name}: {role_req.responsibilities}")
    
    print(f"\n识别的任务 ({len(meeting.task_definitions)}个):")
    for task_id, task_def in meeting.task_definitions.items():
        print(f"- {task_def.task_name}")


if __name__ == "__main__":
    test_meeting_flow()
    test_meeting_persistence()
    test_context_extraction()
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
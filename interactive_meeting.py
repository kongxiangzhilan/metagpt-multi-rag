#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
交互式Human-Machine Meeting CLI工具
"""

import sys
import json
from typing import Optional
from metagpt.human_machine_meeting import HumanMachineMeeting


class InteractiveMeeting:
    """交互式会议CLI"""
    
    def __init__(self):
        self.meeting: Optional[HumanMachineMeeting] = None
    
    def start(self):
        """启动交互式会议"""
        print("=" * 70)
        print("🤖 欢迎使用 Human-Machine Meeting 系统")
        print("=" * 70)
        print("这是一个高带宽初始化系统，通过深度对话来收集项目需求")
        print("输入 'quit' 或 'exit' 退出，输入 'help' 查看帮助")
        print("=" * 70)
        
        while True:
            try:
                choice = input("\n请选择操作:\n1. 开始新会议\n2. 继续已有会议\n3. 查看会议状态\n4. 帮助\n5. 退出\n\n请输入选项 (1-5): ").strip()
                
                if choice == '1':
                    self.start_new_meeting()
                elif choice == '2':
                    self.continue_meeting()
                elif choice == '3':
                    self.show_meeting_status()
                elif choice == '4':
                    self.show_help()
                elif choice == '5' or choice.lower() in ['quit', 'exit']:
                    print("👋 感谢使用 Human-Machine Meeting 系统！")
                    break
                else:
                    print("❌ 无效选项，请输入 1-5")
                    
            except KeyboardInterrupt:
                print("\n\n👋 感谢使用 Human-Machine Meeting 系统！")
                break
            except Exception as e:
                print(f"❌ 发生错误: {e}")
    
    def start_new_meeting(self):
        """开始新会议"""
        print("\n" + "=" * 50)
        print("🚀 开始新的人机会议")
        print("=" * 50)
        
        initial_input = input("请描述您的项目或需求（尽可能详细）:\n> ").strip()
        
        if not initial_input:
            print("❌ 输入不能为空")
            return
        
        self.meeting = HumanMachineMeeting()
        response = self.meeting.start_meeting(initial_input)
        
        self.display_response(response)
        self.continue_conversation()
    
    def continue_meeting(self):
        """继续已有会议"""
        session_id = input("请输入会话ID: ").strip()
        
        if not session_id:
            print("❌ 会话ID不能为空")
            return
        
        self.meeting = HumanMachineMeeting.load_meeting(session_id)
        
        if not self.meeting:
            print(f"❌ 未找到会话 {session_id}")
            return
        
        print(f"✅ 成功加载会话 {session_id}")
        status = self.meeting.get_meeting_status()
        
        if status['is_completed']:
            print("✅ 该会议已完成")
            self.show_meeting_results()
        else:
            print(f"📍 当前阶段: {status['current_phase']}")
            print(f"📊 进度: {status['progress']['progress_percentage']:.1f}%")
            
            # 生成下一个问题继续会议
            next_question = self.meeting._generate_next_question()
            print(f"\n🤖 {next_question}")
            
            self.continue_conversation()
    
    def continue_conversation(self):
        """继续对话"""
        if not self.meeting:
            return
        
        print("\n" + "-" * 50)
        print("💬 开始对话 (输入 'status' 查看状态, 'save' 保存, 'back' 返回主菜单)")
        print("-" * 50)
        
        while True:
            try:
                user_input = input("\n👤 您: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() == 'back':
                    break
                elif user_input.lower() == 'status':
                    self.show_current_status()
                    continue
                elif user_input.lower() == 'save':
                    self.meeting._save_meeting_record()
                    print("💾 会议记录已保存")
                    continue
                elif user_input.lower() in ['quit', 'exit']:
                    return
                
                # 处理用户回答
                response = self.meeting.process_response(user_input)
                self.display_response(response)
                
                # 检查是否完成
                if response.get('status') == 'completed':
                    self.show_meeting_results()
                    break
                    
            except KeyboardInterrupt:
                print("\n\n返回主菜单...")
                break
            except Exception as e:
                print(f"❌ 处理回答时发生错误: {e}")
    
    def display_response(self, response: dict):
        """显示系统响应"""
        print(f"\n🤖 系统: {response.get('message', '')}")
        
        if 'phase_completed' in response:
            print(f"✅ 已完成阶段: {response['phase_completed']}")
        
        progress = response.get('progress', {})
        print(f"📊 当前阶段: {progress.get('current_phase', 'unknown')}")
        print(f"📈 进度: {progress.get('progress_percentage', 0):.1f}%")
        
        if 'question' in response:
            print(f"\n❓ {response['question']}")
    
    def show_current_status(self):
        """显示当前状态"""
        if not self.meeting:
            print("❌ 没有活动的会议")
            return
        
        status = self.meeting.get_meeting_status()
        
        print("\n" + "=" * 40)
        print("📋 当前会议状态")
        print("=" * 40)
        print(f"会话ID: {status['session_id']}")
        print(f"当前阶段: {status['current_phase']}")
        print(f"进度: {status['progress']['progress_percentage']:.1f}%")
        print(f"已完成阶段: {', '.join(status['progress']['phases_completed'])}")
        
        context = status['context_summary']
        print(f"\n📊 收集信息:")
        print(f"- 项目名称: {context['project_info']['name'] or '未设置'}")
        print(f"- 业务目标: {context['project_info']['goals_count']}个")
        print(f"- 识别角色: {context['roles_identified']}个")
        print(f"- 识别任务: {context['tasks_identified']}个")
        print(f"- 对话轮次: {context['conversation_turns']}")
    
    def show_meeting_status(self):
        """显示会议状态"""
        if not self.meeting:
            print("❌ 没有活动的会议")
            return
        
        self.show_current_status()
        
        # 显示详细信息
        print(f"\n📝 详细信息:")
        
        if self.meeting.meeting_context.project_name:
            print(f"项目: {self.meeting.meeting_context.project_name}")
        
        if self.meeting.meeting_context.business_goals:
            print(f"目标: {'; '.join(self.meeting.meeting_context.business_goals[:2])}")
        
        if self.meeting.role_requirements:
            roles = list(self.meeting.role_requirements.keys())
            print(f"角色: {', '.join(roles)}")
        
        if self.meeting.task_definitions:
            print(f"任务: {len(self.meeting.task_definitions)}个已识别")
    
    def show_meeting_results(self):
        """显示会议结果"""
        if not self.meeting:
            return
        
        print("\n" + "=" * 60)
        print("🎉 会议完成！生成高密度上下文")
        print("=" * 60)
        
        # 生成最终结果
        final_response = self.meeting._finalize_meeting()
        
        print(f"📋 会议总结:")
        print(final_response['meeting_summary'])
        
        print(f"\n📊 收集的信息:")
        context = final_response['high_density_context']
        
        # 项目信息
        project_ctx = context['project_context']
        print(f"- 项目名称: {project_ctx['project_name']}")
        print(f"- 业务目标: {len(project_ctx['business_goals'])}个")
        print(f"- 技术需求: {len(project_ctx['technical_requirements'])}个")
        print(f"- 约束条件: {len(project_ctx['constraints'])}个")
        
        # 角色信息
        roles = context['role_requirements']
        print(f"- 识别角色: {len(roles)}个")
        for role_name in roles.keys():
            print(f"  • {role_name}")
        
        # 任务信息
        tasks = context['task_definitions']
        print(f"- 识别任务: {len(tasks)}个")
        
        # 对话洞察
        insights = context['conversation_insights']
        if insights['key_concerns']:
            print(f"- 关键关注点: {len(insights['key_concerns'])}个")
        if insights['risk_indicators']:
            print(f"- 风险指标: {len(insights['risk_indicators'])}个")
        
        print(f"\n💾 会议记录已保存: meeting_records/{self.meeting.session_id}.json")
        
        # 询问是否查看详细结果
        if input("\n是否查看完整的高密度上下文? (y/n): ").lower() == 'y':
            print("\n" + "=" * 60)
            print("📄 完整高密度上下文:")
            print("=" * 60)
            print(json.dumps(context, ensure_ascii=False, indent=2))
    
    def show_help(self):
        """显示帮助信息"""
        print("\n" + "=" * 60)
        print("📖 Human-Machine Meeting 帮助")
        print("=" * 60)
        print("""
🎯 系统目标:
通过多轮深度对话收集高质量的项目信息，替代传统的简单Prompt输入。

🔄 会议流程:
1. 初始化阶段 - 了解项目背景和基本信息
2. 需求收集阶段 - 深入了解功能和非功能需求  
3. 角色定义阶段 - 确定项目需要的关键角色
4. 任务分解阶段 - 将项目分解为具体任务
5. 验证阶段 - 确认收集的信息准确性
6. 完成阶段 - 生成高密度上下文

💡 使用技巧:
- 尽可能详细地回答问题
- 提供具体的需求和约束条件
- 说明项目的业务背景和目标
- 描述技术要求和性能指标
- 明确角色职责和技能要求

🎮 对话命令:
- 'status' - 查看当前会议状态
- 'save' - 保存会议记录
- 'back' - 返回主菜单
- 'quit'/'exit' - 退出系统

📁 文件位置:
- 会议记录保存在: meeting_records/目录
- 可以通过会话ID恢复会议
        """)


if __name__ == "__main__":
    app = InteractiveMeeting()
    app.start()
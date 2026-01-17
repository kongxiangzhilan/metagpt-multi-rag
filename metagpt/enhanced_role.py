#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2026/1/15
@File    : enhanced_role.py
@Desc    : 增强的Role类，集成Expert Knowledge Binding功能
"""

import logging
from typing import Dict, List, Optional, Any
from pathlib import Path

from metagpt.roles.role import Role
from metagpt.expert_knowledge_binding import ExpertKnowledgeManager, ExpertKnowledgeBase
from metagpt.human_machine_meeting import HumanMachineMeeting
from metagpt.schema import Message

# 设置日志
logger = logging.getLogger(__name__)


class ExpertRole(Role):
    """
    增强的Role类，集成专家知识绑定功能
    
    特性：
    1. 与特定专家知识库一对一绑定
    2. 自动检索专家经验和最佳实践
    3. 基于历史案例进行决策
    4. 支持知识有效性反馈
    """
    
    def __init__(self, **kwargs):
        """
        初始化增强角色
        
        Args:
            expert_knowledge_manager: 专家知识管理器
            expert_id: 绑定的专家ID（可选）
            enable_expert_knowledge: 是否启用专家知识功能
            **kwargs: 其他Role参数
        """
        super().__init__(**kwargs)
        
        # 专家知识相关属性
        self.expert_knowledge_manager: Optional[ExpertKnowledgeManager] = kwargs.get('expert_knowledge_manager')
        self.expert_knowledge_base: Optional[ExpertKnowledgeBase] = None
        self.expert_id: Optional[str] = kwargs.get('expert_id')
        self.enable_expert_knowledge: bool = kwargs.get('enable_expert_knowledge', True)
        
        # 人机会议上下文
        self.meeting_context: Optional[Dict[str, Any]] = kwargs.get('meeting_context')
        
        # 知识使用统计
        self.knowledge_usage_stats: Dict[str, int] = {}
        self.applied_recommendations: List[Dict[str, Any]] = []
        
        # 初始化专家知识绑定
        if self.enable_expert_knowledge:
            self._initialize_expert_knowledge()
    
    def _initialize_expert_knowledge(self):
        """初始化专家知识绑定"""
        try:
            # 如果没有提供管理器，创建默认管理器
            if not self.expert_knowledge_manager:
                self.expert_knowledge_manager = ExpertKnowledgeManager()
            
            # 尝试获取角色对应的专家知识库
            if self.expert_id:
                self.expert_knowledge_base = self.expert_knowledge_manager.get_expert_by_id(self.expert_id)
            else:
                self.expert_knowledge_base = self.expert_knowledge_manager.get_expert_for_role(self.profile)
            
            if self.expert_knowledge_base:
                expert_name = self.expert_knowledge_base.expert_profile.name
                logger.info(f"Role {self.profile} bound to expert: {expert_name}")
            else:
                logger.info(f"No expert knowledge base found for role: {self.profile}")
                
        except Exception as e:
            logger.error(f"Failed to initialize expert knowledge: {e}")
            self.enable_expert_knowledge = False
    
    def get_expert_recommendations(self, task_context: Dict[str, Any], 
                                 task_type: str = None) -> Dict[str, Any]:
        """
        获取专家建议
        
        Args:
            task_context: 任务上下文
            task_type: 任务类型
            
        Returns:
            专家建议
        """
        if not self.enable_expert_knowledge or not self.expert_knowledge_base:
            return {
                "best_practices": [],
                "warnings": [],
                "suggestions": [],
                "relevant_cases": {"success": [], "failure": []}
            }
        
        try:
            # 合并会议上下文和任务上下文
            full_context = {}
            if self.meeting_context:
                full_context.update(self.meeting_context)
            full_context.update(task_context)
            
            recommendations = self.expert_knowledge_base.get_expert_recommendations(
                full_context, task_type
            )
            
            # 记录建议使用
            self.applied_recommendations.append({
                "task_type": task_type,
                "context": task_context,
                "recommendations": recommendations,
                "timestamp": self._get_current_timestamp()
            })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Failed to get expert recommendations: {e}")
            return {
                "best_practices": [],
                "warnings": [],
                "suggestions": [],
                "relevant_cases": {"success": [], "failure": []}
            }
    
    def check_against_failure_cases(self, planned_action: str, 
                                   context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        检查计划行动是否与历史失败案例冲突
        
        Args:
            planned_action: 计划的行动
            context: 当前上下文
            
        Returns:
            匹配的失败案例和警告
        """
        if not self.enable_expert_knowledge or not self.expert_knowledge_base:
            return []
        
        try:
            # 搜索相关失败案例
            failure_cases = self.expert_knowledge_base.search_failure_cases(
                planned_action, top_k=3
            )
            
            warnings = []
            for case in failure_cases:
                # 检查上下文相似性
                similarity_score = self._calculate_context_similarity(context, case.context)
                
                if similarity_score > 0.3:  # 相似度阈值
                    warnings.append({
                        "case_title": case.title,
                        "similarity_score": similarity_score,
                        "root_causes": case.root_causes,
                        "warning_signs": case.warning_signs,
                        "prevention_strategies": case.prevention_strategies,
                        "severity": case.severity
                    })
            
            return warnings
            
        except Exception as e:
            logger.error(f"Failed to check failure cases: {e}")
            return []
    
    def _calculate_context_similarity(self, context1: Dict[str, Any], 
                                    context2: Dict[str, Any]) -> float:
        """计算上下文相似度"""
        if not context1 or not context2:
            return 0.0
        
        # 简单的键值匹配相似度计算
        common_keys = set(context1.keys()) & set(context2.keys())
        if not common_keys:
            return 0.0
        
        matches = 0
        for key in common_keys:
            val1, val2 = str(context1[key]).lower(), str(context2[key]).lower()
            if val1 == val2 or val1 in val2 or val2 in val1:
                matches += 1
        
        return matches / len(common_keys)
    
    async def _enhanced_act(self) -> Message:
        """增强的行动方法，集成专家知识"""
        if not self.enable_expert_knowledge or not self.expert_knowledge_base:
            return await super()._act()
        
        try:
            # 构建任务上下文
            task_context = self._build_task_context()
            
            # 获取专家建议
            recommendations = self.get_expert_recommendations(
                task_context, 
                task_type=str(self.rc.todo.name) if self.rc.todo else "general"
            )
            
            # 检查失败案例
            planned_action = str(self.rc.todo) if self.rc.todo else ""
            failure_warnings = self.check_against_failure_cases(planned_action, task_context)
            
            # 构建增强的上下文
            enhanced_context = self._build_enhanced_context(
                recommendations, failure_warnings
            )
            
            # 将增强上下文添加到历史记录
            if enhanced_context:
                enhanced_msg = Message(
                    content=enhanced_context,
                    role="expert_system"
                )
                history_with_expert = list(self.rc.history) + [enhanced_msg]
            else:
                history_with_expert = self.rc.history
            
            # 执行原始行动逻辑，但使用增强的历史记录
            logger.info(f"{self._setting}: executing with expert knowledge enhancement")
            response = await self.rc.todo.run(history_with_expert)
            
            # 处理响应
            if hasattr(response, 'content'):
                msg = response
            else:
                from metagpt.schema import AIMessage
                msg = AIMessage(
                    content=str(response) if response else "",
                    cause_by=self.rc.todo,
                    sent_from=self
                )
            
            self.rc.memory.add(msg)
            
            # 记录知识使用
            self._record_knowledge_usage(recommendations, failure_warnings)
            
            return msg
            
        except Exception as e:
            logger.error(f"Enhanced act failed, falling back to standard act: {e}")
            return await super()._act()
    
    def _build_task_context(self) -> Dict[str, Any]:
        """构建任务上下文"""
        context = {}
        
        # 添加角色信息
        context["role"] = self.profile
        context["goal"] = self.goal
        
        # 添加当前任务信息
        if self.rc.todo:
            context["current_task"] = str(self.rc.todo.name)
            context["task_description"] = str(self.rc.todo)
        
        # 添加历史信息
        if self.rc.history:
            recent_messages = self.rc.history[-3:]  # 最近3条消息
            context["recent_context"] = [str(msg.content)[:200] for msg in recent_messages]
        
        # 添加会议上下文
        if self.meeting_context:
            context.update(self.meeting_context)
        
        return context
    
    def _build_enhanced_context(self, recommendations: Dict[str, Any], 
                              failure_warnings: List[Dict[str, Any]]) -> str:
        """构建增强上下文文本"""
        context_parts = []
        
        # 添加专家身份信息
        if self.expert_knowledge_base:
            expert = self.expert_knowledge_base.expert_profile
            context_parts.append(f"=== 专家知识指导 ===")
            context_parts.append(f"专家: {expert.name} ({expert.expertise_level.value})")
            context_parts.append(f"专业领域: {', '.join(expert.domains)}")
        
        # 添加最佳实践
        if recommendations.get("best_practices"):
            context_parts.append("\n【最佳实践建议】")
            for practice in recommendations["best_practices"][:2]:  # 最多2个
                context_parts.append(f"• {practice['title']}")
                context_parts.append(f"  {practice['content'][:150]}...")
        
        # 添加警告信息
        if failure_warnings:
            context_parts.append("\n【风险警告】")
            for warning in failure_warnings[:2]:  # 最多2个
                context_parts.append(f"⚠️ {warning['case_title']} (严重程度: {warning['severity']}/5)")
                context_parts.append(f"  预防策略: {', '.join(warning['prevention_strategies'][:2])}")
        
        # 添加相关成功案例
        success_cases = recommendations.get("relevant_cases", {}).get("success", [])
        if success_cases:
            context_parts.append("\n【成功案例参考】")
            for case in success_cases[:1]:  # 最多1个
                context_parts.append(f"✅ {case['title']}")
                context_parts.append(f"  关键因素: {', '.join(case['key_factors'][:2])}")
        
        # 添加个性化建议
        if recommendations.get("suggestions"):
            context_parts.append("\n【个性化建议】")
            for suggestion in recommendations["suggestions"][:2]:
                context_parts.append(f"💡 {suggestion}")
        
        if context_parts:
            context_parts.append("=== 专家知识指导结束 ===\n")
            return "\n".join(context_parts)
        
        return ""
    
    def _record_knowledge_usage(self, recommendations: Dict[str, Any], 
                               failure_warnings: List[Dict[str, Any]]):
        """记录知识使用情况"""
        # 记录最佳实践使用
        for practice in recommendations.get("best_practices", []):
            knowledge_id = practice.get("id")
            if knowledge_id:
                self.knowledge_usage_stats[knowledge_id] = self.knowledge_usage_stats.get(knowledge_id, 0) + 1
        
        # 记录失败案例检查
        for warning in failure_warnings:
            case_id = warning.get("case_id")
            if case_id:
                self.knowledge_usage_stats[f"warning_{case_id}"] = self.knowledge_usage_stats.get(f"warning_{case_id}", 0) + 1
    
    def provide_knowledge_feedback(self, knowledge_id: str, success: bool, 
                                 feedback: str = ""):
        """提供知识有效性反馈"""
        if self.expert_knowledge_base:
            self.expert_knowledge_base.update_knowledge_effectiveness(knowledge_id, success)
            logger.info(f"Knowledge feedback provided for {knowledge_id}: {'success' if success else 'failure'}")
    
    def get_expert_statistics(self) -> Dict[str, Any]:
        """获取专家知识使用统计"""
        stats = {
            "expert_bound": self.expert_knowledge_base is not None,
            "knowledge_usage_count": sum(self.knowledge_usage_stats.values()),
            "recommendations_applied": len(self.applied_recommendations),
            "most_used_knowledge": []
        }
        
        if self.expert_knowledge_base:
            expert_stats = self.expert_knowledge_base.get_knowledge_statistics()
            stats.update({
                "expert_name": expert_stats["expert_info"]["name"],
                "expert_level": expert_stats["expert_info"]["expertise_level"],
                "total_knowledge_items": expert_stats["knowledge_counts"]["total_items"]
            })
        
        # 最常用的知识
        if self.knowledge_usage_stats:
            sorted_usage = sorted(
                self.knowledge_usage_stats.items(),
                key=lambda x: x[1],
                reverse=True
            )
            stats["most_used_knowledge"] = sorted_usage[:5]
        
        return stats
    
    def _get_current_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    # 重写_act方法以使用增强版本
    async def _act(self) -> Message:
        """重写_act方法以集成专家知识"""
        return await self._enhanced_act()


class ExpertRoleFactory:
    """专家角色工厂"""
    
    def __init__(self, expert_knowledge_manager: ExpertKnowledgeManager = None):
        """
        初始化专家角色工厂
        
        Args:
            expert_knowledge_manager: 专家知识管理器
        """
        self.expert_knowledge_manager = expert_knowledge_manager or ExpertKnowledgeManager()
    
    def create_expert_role(self, role_class, meeting_context: Dict[str, Any] = None, 
                          expert_id: str = None, **kwargs) -> ExpertRole:
        """
        创建专家角色实例
        
        Args:
            role_class: 角色类
            meeting_context: 人机会议上下文
            expert_id: 指定的专家ID
            **kwargs: 其他角色参数
            
        Returns:
            专家角色实例
        """
        # 合并参数
        role_kwargs = {
            'expert_knowledge_manager': self.expert_knowledge_manager,
            'meeting_context': meeting_context,
            'expert_id': expert_id,
            'enable_expert_knowledge': True,
            **kwargs
        }
        
        # 创建角色实例
        if issubclass(role_class, ExpertRole):
            return role_class(**role_kwargs)
        else:
            # 动态创建继承ExpertRole的类
            class DynamicExpertRole(ExpertRole, role_class):
                pass
            
            return DynamicExpertRole(**role_kwargs)
    
    def create_team_from_meeting(self, meeting_session_id: str) -> List[ExpertRole]:
        """
        从人机会议结果创建专家团队
        
        Args:
            meeting_session_id: 会议会话ID
            
        Returns:
            专家角色列表
        """
        # 加载会议记录
        meeting = HumanMachineMeeting.load_meeting(meeting_session_id)
        if not meeting:
            logger.error(f"Failed to load meeting: {meeting_session_id}")
            return []
        
        # 生成高密度上下文
        meeting_context = meeting._generate_high_density_context()
        
        # 根据会议中识别的角色创建专家角色
        team = []
        role_requirements = meeting_context.get("role_requirements", {})
        
        # 角色类映射
        from metagpt.roles import ProductManager, Architect, Engineer, QaEngineer
        role_class_mapping = {
            "ProductManager": ProductManager,
            "产品经理": ProductManager,
            "Architect": Architect,
            "架构师": Architect,
            "Engineer": Engineer,
            "开发工程师": Engineer,
            "工程师": Engineer,
            "QaEngineer": QaEngineer,
            "测试工程师": QaEngineer
        }
        
        for role_name, role_req in role_requirements.items():
            role_class = role_class_mapping.get(role_name)
            if role_class:
                expert_role = self.create_expert_role(
                    role_class=role_class,
                    meeting_context=meeting_context,
                    name=f"Expert_{role_name}",
                    goal=f"基于专家知识完成{role_name}相关任务"
                )
                team.append(expert_role)
                logger.info(f"Created expert role: {role_name}")
        
        return team
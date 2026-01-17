#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2026/1/15
@File    : human_machine_meeting.py
@Desc    : Human-Machine Meeting模块 - 高带宽初始化系统
"""

import json
import time
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

from pydantic import BaseModel, Field

# 设置日志
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class MeetingPhase(str, Enum):
    """会议阶段枚举"""
    INITIALIZATION = "initialization"      # 初始化阶段
    REQUIREMENT_GATHERING = "requirement_gathering"  # 需求收集
    ROLE_DEFINITION = "role_definition"    # 角色定义
    TASK_BREAKDOWN = "task_breakdown"      # 任务分解
    VALIDATION = "validation"              # 验证确认
    FINALIZATION = "finalization"          # 最终确认


@dataclass
class MeetingContext:
    """会议上下文数据结构"""
    project_name: str = ""
    project_description: str = ""
    business_goals: List[str] = None
    technical_requirements: List[str] = None
    constraints: List[str] = None
    stakeholders: List[str] = None
    timeline: str = ""
    budget: str = ""
    success_criteria: List[str] = None
    risk_factors: List[str] = None
    
    def __post_init__(self):
        if self.business_goals is None:
            self.business_goals = []
        if self.technical_requirements is None:
            self.technical_requirements = []
        if self.constraints is None:
            self.constraints = []
        if self.stakeholders is None:
            self.stakeholders = []
        if self.success_criteria is None:
            self.success_criteria = []
        if self.risk_factors is None:
            self.risk_factors = []


@dataclass
class RoleRequirement:
    """角色需求定义"""
    role_name: str
    responsibilities: List[str]
    required_skills: List[str]
    deliverables: List[str]
    dependencies: List[str]
    priority: int = 1  # 1-5, 5为最高优先级
    estimated_effort: str = ""
    specific_requirements: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.specific_requirements is None:
            self.specific_requirements = {}


@dataclass
class TaskDefinition:
    """任务定义"""
    task_id: str
    task_name: str
    description: str
    assigned_role: str
    prerequisites: List[str]
    deliverables: List[str]
    acceptance_criteria: List[str]
    estimated_duration: str
    priority: int = 1
    complexity: int = 1  # 1-5复杂度
    
    def __post_init__(self):
        if self.prerequisites is None:
            self.prerequisites = []
        if self.deliverables is None:
            self.deliverables = []
        if self.acceptance_criteria is None:
            self.acceptance_criteria = []


class QuestionTemplate:
    """问题模板库"""
    
    INITIALIZATION_QUESTIONS = [
        "请详细描述这个项目的核心目标和价值主张？",
        "这个项目要解决什么具体的业务问题？",
        "项目的主要利益相关者有哪些？他们各自的期望是什么？",
        "项目的预期时间线和关键里程碑是什么？",
        "有哪些已知的约束条件（技术、资源、时间、预算等）？"
    ]
    
    REQUIREMENT_QUESTIONS = [
        "请列出项目的核心功能需求，按优先级排序？",
        "有哪些非功能性需求（性能、安全、可用性等）？",
        "项目需要集成哪些外部系统或服务？",
        "用户群体的特征和使用场景是什么？",
        "项目成功的衡量标准是什么？"
    ]
    
    ROLE_QUESTIONS = [
        "基于项目需求，您认为需要哪些关键角色参与？",
        "每个角色的核心职责和交付物是什么？",
        "角色之间的协作关系和依赖关系如何？",
        "每个角色需要具备哪些专业技能和经验？",
        "是否有特殊的角色要求或偏好？"
    ]
    
    TASK_QUESTIONS = [
        "请将项目分解为具体的任务和子任务？",
        "任务之间的依赖关系和执行顺序是什么？",
        "每个任务的验收标准是什么？",
        "哪些任务是关键路径上的？",
        "任务的复杂度和风险评估如何？"
    ]
    
    VALIDATION_QUESTIONS = [
        "以上理解是否准确反映了您的需求？",
        "是否有遗漏或需要补充的重要信息？",
        "角色分工和任务分解是否合理？",
        "项目计划是否符合您的期望？",
        "还有哪些潜在风险或挑战需要考虑？"
    ]


class HumanMachineMeeting:
    """人机会议系统"""
    
    def __init__(self, session_id: Optional[str] = None):
        """
        初始化人机会议系统
        
        Args:
            session_id: 会议会话ID，如果为None则自动生成
        """
        self.session_id = session_id or f"meeting_{int(time.time())}"
        self.current_phase = MeetingPhase.INITIALIZATION
        self.meeting_context = MeetingContext()
        self.role_requirements: Dict[str, RoleRequirement] = {}
        self.task_definitions: Dict[str, TaskDefinition] = {}
        self.conversation_history: List[Dict[str, Any]] = []
        self.phase_completion: Dict[MeetingPhase, bool] = {phase: False for phase in MeetingPhase}
        
        # 会议配置
        self.max_questions_per_phase = 10
        self.min_questions_per_phase = 3
        self.auto_advance_threshold = 0.8  # 自动进入下一阶段的完成度阈值
        
        logger.info(f"Human-Machine Meeting initialized with session_id: {self.session_id}")
    
    def start_meeting(self, initial_input: str) -> Dict[str, Any]:
        """
        开始人机会议
        
        Args:
            initial_input: 用户的初始输入
            
        Returns:
            会议开始的响应
        """
        logger.info(f"Starting Human-Machine Meeting for session: {self.session_id}")
        
        # 记录初始输入
        self._add_to_history("human", initial_input, {"phase": self.current_phase})
        
        # 分析初始输入，提取基础信息
        self._analyze_initial_input(initial_input)
        
        # 生成第一个问题
        first_question = self._generate_next_question()
        
        response = {
            "session_id": self.session_id,
            "phase": self.current_phase,
            "message": "欢迎参加人机会议！我将通过一系列问题来深入了解您的项目需求，以确保我们能够提供最准确和专业的解决方案。",
            "question": first_question,
            "progress": self._calculate_progress(),
            "context_summary": self._get_context_summary()
        }
        
        self._add_to_history("assistant", first_question, {
            "phase": self.current_phase,
            "question_type": "initialization"
        })
        
        return response
    
    def process_response(self, user_response: str) -> Dict[str, Any]:
        """
        处理用户响应
        
        Args:
            user_response: 用户的回答
            
        Returns:
            处理结果和下一个问题
        """
        logger.info(f"Processing user response in phase: {self.current_phase}")
        
        # 记录用户响应
        self._add_to_history("human", user_response, {"phase": self.current_phase})
        
        # 分析并提取信息
        self._analyze_response(user_response)
        
        # 检查当前阶段是否完成
        if self._is_phase_complete():
            return self._advance_to_next_phase()
        else:
            # 生成下一个问题
            next_question = self._generate_next_question()
            
            response = {
                "session_id": self.session_id,
                "phase": self.current_phase,
                "message": "感谢您的回答！让我继续了解更多细节。",
                "question": next_question,
                "progress": self._calculate_progress(),
                "context_summary": self._get_context_summary()
            }
            
            self._add_to_history("assistant", next_question, {
                "phase": self.current_phase,
                "question_type": self.current_phase
            })
            
            return response
    
    def _analyze_initial_input(self, input_text: str):
        """分析初始输入，提取基础项目信息"""
        # 简单的关键词提取和分析
        input_lower = input_text.lower()
        
        # 尝试提取项目名称
        if "项目" in input_text or "project" in input_lower:
            self.meeting_context.project_description = input_text
        
        # 提取可能的技术关键词
        tech_keywords = ["web", "app", "api", "database", "ai", "ml", "blockchain", "mobile"]
        for keyword in tech_keywords:
            if keyword in input_lower:
                self.meeting_context.technical_requirements.append(f"涉及{keyword}技术")
    
    def _analyze_response(self, response: str):
        """分析用户响应，提取结构化信息"""
        response_lower = response.lower()
        
        if self.current_phase == MeetingPhase.INITIALIZATION:
            self._extract_project_info(response)
        elif self.current_phase == MeetingPhase.REQUIREMENT_GATHERING:
            self._extract_requirements(response)
        elif self.current_phase == MeetingPhase.ROLE_DEFINITION:
            self._extract_role_info(response)
        elif self.current_phase == MeetingPhase.TASK_BREAKDOWN:
            self._extract_task_info(response)
        elif self.current_phase == MeetingPhase.VALIDATION:
            self._extract_validation_feedback(response)
    
    def _extract_project_info(self, response: str):
        """从响应中提取项目信息"""
        # 简单的信息提取逻辑
        if not self.meeting_context.project_name and ("项目名" in response or "叫做" in response):
            # 尝试提取项目名称
            lines = response.split('\n')
            for line in lines:
                if "项目名" in line or "叫做" in line:
                    self.meeting_context.project_name = line.strip()
                    break
        
        # 提取业务目标
        if "目标" in response or "目的" in response:
            goals = [line.strip() for line in response.split('\n') if line.strip()]
            self.meeting_context.business_goals.extend(goals[:3])  # 最多取前3个
        
        # 提取约束条件
        if "约束" in response or "限制" in response or "预算" in response:
            self.meeting_context.constraints.append(response)
    
    def _extract_requirements(self, response: str):
        """提取需求信息"""
        lines = [line.strip() for line in response.split('\n') if line.strip()]
        
        # 提取功能需求
        for line in lines:
            if any(keyword in line for keyword in ["功能", "需要", "要求", "实现"]):
                self.meeting_context.technical_requirements.append(line)
        
        # 提取成功标准
        if "成功" in response or "标准" in response:
            self.meeting_context.success_criteria.extend(lines[:2])
    
    def _extract_role_info(self, response: str):
        """提取角色信息"""
        lines = [line.strip() for line in response.split('\n') if line.strip()]
        
        # 扩展的角色关键词
        role_keywords = {
            "产品经理": ["产品经理", "product manager", "pm"],
            "架构师": ["架构师", "architect", "系统架构师"],
            "开发工程师": ["开发工程师", "工程师", "developer", "engineer", "程序员"],
            "前端工程师": ["前端工程师", "前端开发", "frontend", "ui工程师"],
            "后端工程师": ["后端工程师", "后端开发", "backend", "api工程师"],
            "测试工程师": ["测试工程师", "qa工程师", "tester", "质量保证"],
            "数据分析师": ["数据分析师", "data analyst", "数据工程师"],
            "项目经理": ["项目经理", "project manager", "项目管理"],
            "UI设计师": ["ui设计师", "设计师", "designer", "用户体验"],
            "运维工程师": ["运维工程师", "devops", "系统管理员"]
        }
        
        # 检查整个响应文本
        response_lower = response.lower()
        
        for role_name, keywords in role_keywords.items():
            for keyword in keywords:
                if keyword in response_lower:
                    if role_name not in self.role_requirements:
                        self.role_requirements[role_name] = RoleRequirement(
                            role_name=role_name,
                            responsibilities=[],
                            required_skills=[],
                            deliverables=[],
                            dependencies=[]
                        )
                    
                    # 提取相关描述
                    for line in lines:
                        if keyword in line.lower():
                            self.role_requirements[role_name].responsibilities.append(line)
                            break
    
    def _extract_task_info(self, response: str):
        """提取任务信息"""
        lines = [line.strip() for line in response.split('\n') if line.strip()]
        
        # 任务关键词
        task_keywords = ["任务", "工作", "开发", "设计", "测试", "实现", "构建", "部署", "分析", "编写"]
        
        for line in lines:
            # 检查是否包含任务关键词
            if any(keyword in line for keyword in task_keywords):
                # 进一步检查是否是任务描述
                if len(line) > 10 and ("：" in line or ":" in line or "、" in line):
                    task_id = f"task_{len(self.task_definitions) + 1}"
                    
                    # 提取任务名称（取冒号或顿号前的部分）
                    task_name = line
                    for sep in ["：", ":", "、"]:
                        if sep in line:
                            task_name = line.split(sep)[0].strip()
                            break
                    
                    self.task_definitions[task_id] = TaskDefinition(
                        task_id=task_id,
                        task_name=task_name[:50],  # 限制长度
                        description=line,
                        assigned_role="待分配",
                        prerequisites=[],
                        deliverables=[],
                        acceptance_criteria=[],
                        estimated_duration="待评估"
                    )
    
    def _extract_validation_feedback(self, response: str):
        """提取验证反馈"""
        response_lower = response.lower()
        
        # 检查是否需要修改
        if any(keyword in response_lower for keyword in ["不对", "错误", "修改", "补充"]):
            # 标记需要重新收集信息
            self.phase_completion[self.current_phase] = False
        else:
            # 确认信息正确
            self.phase_completion[self.current_phase] = True
    
    def _generate_next_question(self) -> str:
        """生成下一个问题"""
        questions = self._get_questions_for_phase(self.current_phase)
        
        # 根据已有信息选择最相关的问题
        asked_questions = [entry["content"] for entry in self.conversation_history 
                          if entry["role"] == "assistant" and "question_type" in entry.get("metadata", {})]
        
        for question in questions:
            if question not in asked_questions:
                return question
        
        # 如果所有预设问题都问过了，生成总结性问题
        return self._generate_summary_question()
    
    def _get_questions_for_phase(self, phase: MeetingPhase) -> List[str]:
        """获取指定阶段的问题"""
        if phase == MeetingPhase.INITIALIZATION:
            return QuestionTemplate.INITIALIZATION_QUESTIONS
        elif phase == MeetingPhase.REQUIREMENT_GATHERING:
            return QuestionTemplate.REQUIREMENT_QUESTIONS
        elif phase == MeetingPhase.ROLE_DEFINITION:
            return QuestionTemplate.ROLE_QUESTIONS
        elif phase == MeetingPhase.TASK_BREAKDOWN:
            return QuestionTemplate.TASK_QUESTIONS
        elif phase == MeetingPhase.VALIDATION:
            return QuestionTemplate.VALIDATION_QUESTIONS
        else:
            return ["还有其他需要补充的信息吗？"]
    
    def _generate_summary_question(self) -> str:
        """生成总结性问题"""
        if self.current_phase == MeetingPhase.INITIALIZATION:
            return "基于以上信息，还有哪些重要的项目背景或约束条件需要补充？"
        elif self.current_phase == MeetingPhase.REQUIREMENT_GATHERING:
            return "关于项目需求，还有哪些细节需要进一步明确？"
        elif self.current_phase == MeetingPhase.ROLE_DEFINITION:
            return "对于团队角色的分工，您还有什么特殊要求或建议？"
        elif self.current_phase == MeetingPhase.TASK_BREAKDOWN:
            return "任务分解是否还需要更细化或调整？"
        else:
            return "还有其他需要讨论的重要事项吗？"
    
    def _is_phase_complete(self) -> bool:
        """检查当前阶段是否完成"""
        # 检查是否已经问了足够的问题
        phase_questions = len([entry for entry in self.conversation_history 
                              if entry["role"] == "assistant" and 
                              entry.get("metadata", {}).get("phase") == self.current_phase])
        
        if phase_questions < self.min_questions_per_phase:
            return False
        
        # 检查信息完整度
        completeness = self._calculate_phase_completeness()
        
        return completeness >= self.auto_advance_threshold or phase_questions >= self.max_questions_per_phase
    
    def _calculate_phase_completeness(self) -> float:
        """计算当前阶段的完成度"""
        if self.current_phase == MeetingPhase.INITIALIZATION:
            fields = [self.meeting_context.project_name, self.meeting_context.project_description,
                     len(self.meeting_context.business_goals), len(self.meeting_context.constraints)]
            filled = sum(1 for field in fields if field)
            return filled / len(fields)
        
        elif self.current_phase == MeetingPhase.REQUIREMENT_GATHERING:
            fields = [len(self.meeting_context.technical_requirements), 
                     len(self.meeting_context.success_criteria),
                     self.meeting_context.timeline]
            filled = sum(1 for field in fields if field)
            return filled / len(fields)
        
        elif self.current_phase == MeetingPhase.ROLE_DEFINITION:
            return min(1.0, len(self.role_requirements) / 3)  # 至少需要3个角色
        
        elif self.current_phase == MeetingPhase.TASK_BREAKDOWN:
            return min(1.0, len(self.task_definitions) / 5)  # 至少需要5个任务
        
        else:
            return 0.8  # 其他阶段默认完成度
    
    def _advance_to_next_phase(self) -> Dict[str, Any]:
        """进入下一阶段"""
        self.phase_completion[self.current_phase] = True
        
        # 确定下一阶段
        phases = list(MeetingPhase)
        current_index = phases.index(self.current_phase)
        
        if current_index < len(phases) - 1:
            self.current_phase = phases[current_index + 1]
            logger.info(f"Advanced to phase: {self.current_phase}")
            
            # 生成阶段转换消息
            transition_message = self._get_phase_transition_message()
            next_question = self._generate_next_question()
            
            response = {
                "session_id": self.session_id,
                "phase": self.current_phase,
                "message": transition_message,
                "question": next_question,
                "progress": self._calculate_progress(),
                "context_summary": self._get_context_summary(),
                "phase_completed": phases[current_index]
            }
            
            self._add_to_history("assistant", f"{transition_message}\n{next_question}", {
                "phase": self.current_phase,
                "phase_transition": True
            })
            
            return response
        else:
            # 会议结束
            return self._finalize_meeting()
    
    def _get_phase_transition_message(self) -> str:
        """获取阶段转换消息"""
        messages = {
            MeetingPhase.REQUIREMENT_GATHERING: "很好！现在我对项目背景有了基本了解。接下来让我们深入讨论具体的需求。",
            MeetingPhase.ROLE_DEFINITION: "需求信息收集完毕。现在让我们确定项目需要哪些关键角色。",
            MeetingPhase.TASK_BREAKDOWN: "角色定义清晰了。接下来我们将项目分解为具体的任务。",
            MeetingPhase.VALIDATION: "任务分解完成。让我总结一下我们讨论的内容，请您确认。",
            MeetingPhase.FINALIZATION: "信息确认完毕。正在生成最终的项目规划..."
        }
        return messages.get(self.current_phase, "进入下一阶段...")
    
    def _finalize_meeting(self) -> Dict[str, Any]:
        """完成会议，生成最终结果"""
        logger.info(f"Finalizing meeting for session: {self.session_id}")
        
        # 生成高密度上下文
        high_density_context = self._generate_high_density_context()
        
        # 保存会议记录
        self._save_meeting_record()
        
        response = {
            "session_id": self.session_id,
            "status": "completed",
            "message": "人机会议已完成！我已经收集到了丰富的项目信息，现在可以为您提供高质量的多智能体协作方案。",
            "high_density_context": high_density_context,
            "meeting_summary": self._generate_meeting_summary(),
            "next_steps": [
                "基于收集的信息初始化专业智能体",
                "加载对应专家的知识库",
                "开始项目执行"
            ]
        }
        
        return response
    
    def _generate_high_density_context(self) -> Dict[str, Any]:
        """生成高密度上下文"""
        return {
            "project_context": asdict(self.meeting_context),
            "role_requirements": {k: asdict(v) for k, v in self.role_requirements.items()},
            "task_definitions": {k: asdict(v) for k, v in self.task_definitions.items()},
            "conversation_insights": self._extract_conversation_insights(),
            "metadata": {
                "session_id": self.session_id,
                "meeting_duration": len(self.conversation_history),
                "phases_completed": [phase for phase, completed in self.phase_completion.items() if completed],
                "timestamp": datetime.now().isoformat()
            }
        }
    
    def _extract_conversation_insights(self) -> Dict[str, Any]:
        """从对话中提取洞察"""
        insights = {
            "key_concerns": [],
            "priorities": [],
            "implicit_requirements": [],
            "risk_indicators": []
        }
        
        # 分析对话内容，提取隐含信息
        human_responses = [entry["content"] for entry in self.conversation_history if entry["role"] == "human"]
        
        for response in human_responses:
            response_lower = response.lower()
            
            # 识别关注点
            if any(word in response_lower for word in ["重要", "关键", "核心", "必须"]):
                insights["key_concerns"].append(response[:100])
            
            # 识别优先级
            if any(word in response_lower for word in ["优先", "首先", "最重要", "紧急"]):
                insights["priorities"].append(response[:100])
            
            # 识别风险指标
            if any(word in response_lower for word in ["担心", "风险", "问题", "困难", "挑战"]):
                insights["risk_indicators"].append(response[:100])
        
        return insights
    
    def _generate_meeting_summary(self) -> str:
        """生成会议总结"""
        summary_parts = []
        
        if self.meeting_context.project_name:
            summary_parts.append(f"项目名称：{self.meeting_context.project_name}")
        
        if self.meeting_context.business_goals:
            summary_parts.append(f"业务目标：{'; '.join(self.meeting_context.business_goals[:3])}")
        
        if self.role_requirements:
            roles = list(self.role_requirements.keys())
            summary_parts.append(f"涉及角色：{', '.join(roles)}")
        
        if self.task_definitions:
            summary_parts.append(f"识别任务：{len(self.task_definitions)}个主要任务")
        
        return "\n".join(summary_parts)
    
    def _calculate_progress(self) -> Dict[str, Any]:
        """计算会议进度"""
        phases = list(MeetingPhase)
        current_index = phases.index(self.current_phase)
        
        return {
            "current_phase": self.current_phase,
            "phase_index": current_index,
            "total_phases": len(phases),
            "progress_percentage": (current_index / len(phases)) * 100,
            "phases_completed": [phase for phase, completed in self.phase_completion.items() if completed]
        }
    
    def _get_context_summary(self) -> Dict[str, Any]:
        """获取当前上下文摘要"""
        return {
            "project_info": {
                "name": self.meeting_context.project_name,
                "description": self.meeting_context.project_description[:100] if self.meeting_context.project_description else "",
                "goals_count": len(self.meeting_context.business_goals)
            },
            "roles_identified": len(self.role_requirements),
            "tasks_identified": len(self.task_definitions),
            "conversation_turns": len(self.conversation_history)
        }
    
    def _add_to_history(self, role: str, content: str, metadata: Dict[str, Any] = None):
        """添加对话记录"""
        entry = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.conversation_history.append(entry)
    
    def _save_meeting_record(self):
        """保存会议记录"""
        try:
            meeting_dir = Path("meeting_records")
            meeting_dir.mkdir(exist_ok=True)
            
            record = {
                "session_id": self.session_id,
                "meeting_context": asdict(self.meeting_context),
                "role_requirements": {k: asdict(v) for k, v in self.role_requirements.items()},
                "task_definitions": {k: asdict(v) for k, v in self.task_definitions.items()},
                "conversation_history": self.conversation_history,
                "phase_completion": {k.value: v for k, v in self.phase_completion.items()},
                "timestamp": datetime.now().isoformat()
            }
            
            record_file = meeting_dir / f"{self.session_id}.json"
            with open(record_file, 'w', encoding='utf-8') as f:
                json.dump(record, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Meeting record saved to: {record_file}")
        except Exception as e:
            logger.error(f"Failed to save meeting record: {e}")
    
    def get_meeting_status(self) -> Dict[str, Any]:
        """获取会议状态"""
        return {
            "session_id": self.session_id,
            "current_phase": self.current_phase,
            "progress": self._calculate_progress(),
            "context_summary": self._get_context_summary(),
            "is_completed": self.current_phase == MeetingPhase.FINALIZATION and self.phase_completion.get(MeetingPhase.FINALIZATION, False)
        }
    
    @classmethod
    def load_meeting(cls, session_id: str) -> Optional['HumanMachineMeeting']:
        """从保存的记录中加载会议"""
        try:
            record_file = Path("meeting_records") / f"{session_id}.json"
            if not record_file.exists():
                return None
            
            with open(record_file, 'r', encoding='utf-8') as f:
                record = json.load(f)
            
            meeting = cls(session_id)
            
            # 恢复会议状态
            meeting.meeting_context = MeetingContext(**record["meeting_context"])
            meeting.role_requirements = {k: RoleRequirement(**v) for k, v in record["role_requirements"].items()}
            meeting.task_definitions = {k: TaskDefinition(**v) for k, v in record["task_definitions"].items()}
            meeting.conversation_history = record["conversation_history"]
            meeting.phase_completion = {MeetingPhase(k): v for k, v in record["phase_completion"].items()}
            
            # 确定当前阶段
            for phase in reversed(list(MeetingPhase)):
                if meeting.phase_completion.get(phase, False):
                    phases = list(MeetingPhase)
                    current_index = phases.index(phase)
                    if current_index < len(phases) - 1:
                        meeting.current_phase = phases[current_index + 1]
                    else:
                        meeting.current_phase = phase
                    break
            
            logger.info(f"Meeting loaded from record: {session_id}")
            return meeting
            
        except Exception as e:
            logger.error(f"Failed to load meeting record: {e}")
            return None
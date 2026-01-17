#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2026/1/15
@File    : expert_knowledge_binding.py
@Desc    : Expert Knowledge Binding模块 - 专家知识库一对一绑定系统
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, asdict
from enum import Enum

from pydantic import BaseModel, Field

# 设置日志
logger = logging.getLogger(__name__)


class KnowledgeType(str, Enum):
    """知识类型枚举"""
    SUCCESS_CASE = "success_case"          # 成功案例
    FAILURE_CASE = "failure_case"          # 失败案例（废案）
    BEST_PRACTICE = "best_practice"        # 最佳实践
    LESSON_LEARNED = "lesson_learned"      # 经验教训
    DOMAIN_KNOWLEDGE = "domain_knowledge"  # 领域知识
    PERSONAL_PREFERENCE = "personal_preference"  # 个人偏好
    ANTI_PATTERN = "anti_pattern"          # 反模式
    DECISION_RATIONALE = "decision_rationale"  # 决策理由


class ExpertiseLevel(str, Enum):
    """专业水平枚举"""
    JUNIOR = "junior"        # 初级
    INTERMEDIATE = "intermediate"  # 中级
    SENIOR = "senior"        # 高级
    EXPERT = "expert"        # 专家
    MASTER = "master"        # 大师


@dataclass
class KnowledgeItem:
    """知识条目"""
    id: str
    title: str
    content: str
    knowledge_type: KnowledgeType
    domain: str  # 领域/专业方向
    tags: List[str]
    confidence_score: float  # 置信度 0-1
    usage_count: int = 0  # 使用次数
    success_rate: float = 1.0  # 成功率（对于建议类知识）
    created_at: str = ""
    updated_at: str = ""
    context: Dict[str, Any] = None  # 上下文信息
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at
        if self.context is None:
            self.context = {}


@dataclass
class ExpertProfile:
    """专家档案"""
    expert_id: str
    name: str
    role: str  # 对应的MetaGPT角色
    expertise_level: ExpertiseLevel
    domains: List[str]  # 专业领域
    years_of_experience: int
    specializations: List[str]  # 专业特长
    working_style: Dict[str, Any]  # 工作风格
    preferences: Dict[str, Any]  # 个人偏好
    bio: str = ""
    contact_info: Dict[str, str] = None
    
    def __post_init__(self):
        if self.contact_info is None:
            self.contact_info = {}


@dataclass
class FailureCase:
    """失败案例（废案）"""
    case_id: str
    title: str
    description: str
    context: Dict[str, Any]  # 失败时的上下文
    root_causes: List[str]  # 根本原因
    warning_signs: List[str]  # 预警信号
    lessons_learned: List[str]  # 经验教训
    prevention_strategies: List[str]  # 预防策略
    severity: int  # 严重程度 1-5
    frequency: int  # 发生频率 1-5
    domain: str
    tags: List[str]
    created_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


@dataclass
class SuccessCase:
    """成功案例"""
    case_id: str
    title: str
    description: str
    context: Dict[str, Any]  # 成功时的上下文
    key_factors: List[str]  # 关键成功因素
    best_practices: List[str]  # 最佳实践
    reusable_patterns: List[str]  # 可复用模式
    metrics: Dict[str, float]  # 成功指标
    domain: str
    tags: List[str]
    created_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class ExpertKnowledgeBase:
    """专家知识库"""
    
    def __init__(self, expert_profile: ExpertProfile, knowledge_base_path: Optional[str] = None):
        """
        初始化专家知识库
        
        Args:
            expert_profile: 专家档案
            knowledge_base_path: 知识库文件路径
        """
        self.expert_profile = expert_profile
        self.knowledge_base_path = Path(knowledge_base_path) if knowledge_base_path else None
        
        # 知识存储
        self.knowledge_items: Dict[str, KnowledgeItem] = {}
        self.failure_cases: Dict[str, FailureCase] = {}
        self.success_cases: Dict[str, SuccessCase] = {}
        
        # 索引
        self.domain_index: Dict[str, List[str]] = {}  # 领域索引
        self.tag_index: Dict[str, List[str]] = {}     # 标签索引
        self.type_index: Dict[KnowledgeType, List[str]] = {}  # 类型索引
        
        # 统计信息
        self.usage_stats: Dict[str, int] = {}
        self.effectiveness_scores: Dict[str, float] = {}
        
        # 加载知识库
        if self.knowledge_base_path and self.knowledge_base_path.exists():
            self._load_knowledge_base()
        
        logger.info(f"Expert knowledge base initialized for {expert_profile.name} ({expert_profile.role})")
    
    def add_knowledge_item(self, item: KnowledgeItem) -> bool:
        """添加知识条目"""
        try:
            self.knowledge_items[item.id] = item
            self._update_indexes(item)
            logger.info(f"Added knowledge item: {item.title}")
            return True
        except Exception as e:
            logger.error(f"Failed to add knowledge item: {e}")
            return False
    
    def add_failure_case(self, case: FailureCase) -> bool:
        """添加失败案例"""
        try:
            self.failure_cases[case.case_id] = case
            self._update_domain_index(case.domain, case.case_id, "failure")
            for tag in case.tags:
                self._update_tag_index(tag, case.case_id, "failure")
            logger.info(f"Added failure case: {case.title}")
            return True
        except Exception as e:
            logger.error(f"Failed to add failure case: {e}")
            return False
    
    def add_success_case(self, case: SuccessCase) -> bool:
        """添加成功案例"""
        try:
            self.success_cases[case.case_id] = case
            self._update_domain_index(case.domain, case.case_id, "success")
            for tag in case.tags:
                self._update_tag_index(tag, case.case_id, "success")
            logger.info(f"Added success case: {case.title}")
            return True
        except Exception as e:
            logger.error(f"Failed to add success case: {e}")
            return False
    
    def _update_indexes(self, item: KnowledgeItem):
        """更新索引"""
        # 领域索引
        if item.domain not in self.domain_index:
            self.domain_index[item.domain] = []
        self.domain_index[item.domain].append(item.id)
        
        # 标签索引
        for tag in item.tags:
            if tag not in self.tag_index:
                self.tag_index[tag] = []
            self.tag_index[tag].append(item.id)
        
        # 类型索引
        if item.knowledge_type not in self.type_index:
            self.type_index[item.knowledge_type] = []
        self.type_index[item.knowledge_type].append(item.id)
    
    def _update_domain_index(self, domain: str, item_id: str, item_type: str):
        """更新领域索引"""
        key = f"{domain}_{item_type}"
        if key not in self.domain_index:
            self.domain_index[key] = []
        self.domain_index[key].append(item_id)
    
    def _update_tag_index(self, tag: str, item_id: str, item_type: str):
        """更新标签索引"""
        key = f"{tag}_{item_type}"
        if key not in self.tag_index:
            self.tag_index[key] = []
        self.tag_index[key].append(item_id)
    
    def search_knowledge(self, query: str, knowledge_types: List[KnowledgeType] = None, 
                        domains: List[str] = None, tags: List[str] = None, 
                        top_k: int = 5) -> List[KnowledgeItem]:
        """
        搜索知识条目
        
        Args:
            query: 查询文本
            knowledge_types: 知识类型过滤
            domains: 领域过滤
            tags: 标签过滤
            top_k: 返回数量
            
        Returns:
            匹配的知识条目列表
        """
        candidates = []
        
        # 获取候选条目
        for item_id, item in self.knowledge_items.items():
            # 类型过滤
            if knowledge_types and item.knowledge_type not in knowledge_types:
                continue
            
            # 领域过滤
            if domains and item.domain not in domains:
                continue
            
            # 标签过滤
            if tags and not any(tag in item.tags for tag in tags):
                continue
            
            # 计算相关性分数
            score = self._calculate_relevance_score(query, item)
            if score > 0:
                candidates.append((score, item))
        
        # 排序并返回top k
        candidates.sort(reverse=True, key=lambda x: x[0])
        return [item for score, item in candidates[:top_k]]
    
    def search_failure_cases(self, query: str, domains: List[str] = None, 
                           tags: List[str] = None, top_k: int = 3) -> List[FailureCase]:
        """搜索失败案例"""
        candidates = []
        
        for case_id, case in self.failure_cases.items():
            # 领域过滤
            if domains and case.domain not in domains:
                continue
            
            # 标签过滤
            if tags and not any(tag in case.tags for tag in tags):
                continue
            
            # 计算相关性分数
            score = self._calculate_case_relevance_score(query, case)
            if score > 0:
                candidates.append((score, case))
        
        candidates.sort(reverse=True, key=lambda x: x[0])
        return [case for score, case in candidates[:top_k]]
    
    def search_success_cases(self, query: str, domains: List[str] = None, 
                           tags: List[str] = None, top_k: int = 3) -> List[SuccessCase]:
        """搜索成功案例"""
        candidates = []
        
        for case_id, case in self.success_cases.items():
            # 领域过滤
            if domains and case.domain not in domains:
                continue
            
            # 标签过滤
            if tags and not any(tag in case.tags for tag in tags):
                continue
            
            # 计算相关性分数
            score = self._calculate_case_relevance_score(query, case)
            if score > 0:
                candidates.append((score, case))
        
        candidates.sort(reverse=True, key=lambda x: x[0])
        return [case for score, case in candidates[:top_k]]
    
    def _calculate_relevance_score(self, query: str, item: KnowledgeItem) -> float:
        """计算知识条目的相关性分数"""
        score = 0.0
        query_lower = query.lower()
        
        # 标题匹配
        if query_lower in item.title.lower():
            score += 10.0
        
        # 内容匹配
        content_lower = item.content.lower()
        query_words = set(query_lower.split())
        content_words = set(content_lower.split())
        common_words = query_words & content_words
        score += len(common_words) * 2.0
        
        # 标签匹配
        for tag in item.tags:
            if query_lower in tag.lower():
                score += 5.0
        
        # 置信度加权
        score *= item.confidence_score
        
        # 使用频率加权（经常使用的知识更重要）
        usage_weight = min(1.0 + item.usage_count * 0.1, 2.0)
        score *= usage_weight
        
        return score
    
    def _calculate_case_relevance_score(self, query: str, case: Union[FailureCase, SuccessCase]) -> float:
        """计算案例的相关性分数"""
        score = 0.0
        query_lower = query.lower()
        
        # 标题匹配
        if query_lower in case.title.lower():
            score += 10.0
        
        # 描述匹配
        if query_lower in case.description.lower():
            score += 8.0
        
        # 标签匹配
        for tag in case.tags:
            if query_lower in tag.lower():
                score += 5.0
        
        # 特定字段匹配
        if isinstance(case, FailureCase):
            # 失败案例：检查根本原因和预警信号
            for cause in case.root_causes:
                if query_lower in cause.lower():
                    score += 6.0
            for sign in case.warning_signs:
                if query_lower in sign.lower():
                    score += 4.0
        elif isinstance(case, SuccessCase):
            # 成功案例：检查关键因素和最佳实践
            for factor in case.key_factors:
                if query_lower in factor.lower():
                    score += 6.0
            for practice in case.best_practices:
                if query_lower in practice.lower():
                    score += 4.0
        
        return score
    
    def get_expert_recommendations(self, context: Dict[str, Any], 
                                 task_type: str = None) -> Dict[str, Any]:
        """
        基于上下文获取专家建议
        
        Args:
            context: 当前任务上下文
            task_type: 任务类型
            
        Returns:
            专家建议
        """
        recommendations = {
            "best_practices": [],
            "warnings": [],
            "suggestions": [],
            "relevant_cases": {
                "success": [],
                "failure": []
            }
        }
        
        # 构建查询
        query_parts = []
        if task_type:
            query_parts.append(task_type)
        
        # 从上下文中提取关键词
        for key, value in context.items():
            if isinstance(value, str) and len(value) < 100:
                query_parts.append(value)
        
        query = " ".join(query_parts)
        
        # 搜索最佳实践
        best_practices = self.search_knowledge(
            query, 
            knowledge_types=[KnowledgeType.BEST_PRACTICE], 
            top_k=3
        )
        recommendations["best_practices"] = [
            {"title": item.title, "content": item.content, "confidence": item.confidence_score}
            for item in best_practices
        ]
        
        # 搜索反模式和经验教训（作为警告）
        warnings = self.search_knowledge(
            query,
            knowledge_types=[KnowledgeType.ANTI_PATTERN, KnowledgeType.LESSON_LEARNED],
            top_k=3
        )
        recommendations["warnings"] = [
            {"title": item.title, "content": item.content, "confidence": item.confidence_score}
            for item in warnings
        ]
        
        # 搜索相关失败案例
        failure_cases = self.search_failure_cases(query, top_k=2)
        recommendations["relevant_cases"]["failure"] = [
            {
                "title": case.title,
                "description": case.description,
                "root_causes": case.root_causes,
                "prevention_strategies": case.prevention_strategies,
                "severity": case.severity
            }
            for case in failure_cases
        ]
        
        # 搜索相关成功案例
        success_cases = self.search_success_cases(query, top_k=2)
        recommendations["relevant_cases"]["success"] = [
            {
                "title": case.title,
                "description": case.description,
                "key_factors": case.key_factors,
                "best_practices": case.best_practices
            }
            for case in success_cases
        ]
        
        # 基于专家偏好的建议
        preferences = self.expert_profile.preferences
        if preferences:
            suggestions = []
            for pref_key, pref_value in preferences.items():
                if pref_key in query.lower():
                    suggestions.append(f"基于专家偏好：{pref_value}")
            recommendations["suggestions"] = suggestions
        
        return recommendations
    
    def update_knowledge_effectiveness(self, knowledge_id: str, success: bool):
        """更新知识条目的有效性"""
        if knowledge_id in self.knowledge_items:
            item = self.knowledge_items[knowledge_id]
            item.usage_count += 1
            
            # 更新成功率
            if knowledge_id not in self.effectiveness_scores:
                self.effectiveness_scores[knowledge_id] = 1.0 if success else 0.0
            else:
                current_score = self.effectiveness_scores[knowledge_id]
                # 使用指数移动平均更新
                alpha = 0.1
                new_score = 1.0 if success else 0.0
                self.effectiveness_scores[knowledge_id] = alpha * new_score + (1 - alpha) * current_score
            
            item.success_rate = self.effectiveness_scores[knowledge_id]
            item.updated_at = datetime.now().isoformat()
    
    def get_knowledge_statistics(self) -> Dict[str, Any]:
        """获取知识库统计信息"""
        stats = {
            "expert_info": {
                "name": self.expert_profile.name,
                "role": self.expert_profile.role,
                "expertise_level": self.expert_profile.expertise_level,
                "domains": self.expert_profile.domains,
                "experience_years": self.expert_profile.years_of_experience
            },
            "knowledge_counts": {
                "total_items": len(self.knowledge_items),
                "failure_cases": len(self.failure_cases),
                "success_cases": len(self.success_cases)
            },
            "knowledge_by_type": {},
            "knowledge_by_domain": {},
            "top_used_knowledge": [],
            "most_effective_knowledge": []
        }
        
        # 按类型统计
        for item in self.knowledge_items.values():
            type_name = item.knowledge_type.value
            if type_name not in stats["knowledge_by_type"]:
                stats["knowledge_by_type"][type_name] = 0
            stats["knowledge_by_type"][type_name] += 1
        
        # 按领域统计
        for item in self.knowledge_items.values():
            domain = item.domain
            if domain not in stats["knowledge_by_domain"]:
                stats["knowledge_by_domain"][domain] = 0
            stats["knowledge_by_domain"][domain] += 1
        
        # 最常用的知识
        sorted_by_usage = sorted(
            self.knowledge_items.values(),
            key=lambda x: x.usage_count,
            reverse=True
        )
        stats["top_used_knowledge"] = [
            {"title": item.title, "usage_count": item.usage_count}
            for item in sorted_by_usage[:5]
        ]
        
        # 最有效的知识
        sorted_by_effectiveness = sorted(
            self.knowledge_items.values(),
            key=lambda x: x.success_rate,
            reverse=True
        )
        stats["most_effective_knowledge"] = [
            {"title": item.title, "success_rate": item.success_rate}
            for item in sorted_by_effectiveness[:5]
        ]
        
        return stats
    
    def save_knowledge_base(self, file_path: Optional[str] = None):
        """保存知识库到文件"""
        try:
            save_path = Path(file_path) if file_path else self.knowledge_base_path
            if not save_path:
                save_path = Path(f"expert_knowledge/{self.expert_profile.expert_id}.json")
            
            save_path.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                "expert_profile": asdict(self.expert_profile),
                "knowledge_items": {k: asdict(v) for k, v in self.knowledge_items.items()},
                "failure_cases": {k: asdict(v) for k, v in self.failure_cases.items()},
                "success_cases": {k: asdict(v) for k, v in self.success_cases.items()},
                "effectiveness_scores": self.effectiveness_scores,
                "saved_at": datetime.now().isoformat()
            }
            
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Knowledge base saved to: {save_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save knowledge base: {e}")
            return False
    
    def _load_knowledge_base(self):
        """从文件加载知识库"""
        try:
            with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 加载专家档案
            if "expert_profile" in data:
                profile_data = data["expert_profile"]
                self.expert_profile = ExpertProfile(**profile_data)
            
            # 加载知识条目
            if "knowledge_items" in data:
                for item_id, item_data in data["knowledge_items"].items():
                    item_data["knowledge_type"] = KnowledgeType(item_data["knowledge_type"])
                    item = KnowledgeItem(**item_data)
                    self.knowledge_items[item_id] = item
                    self._update_indexes(item)
            
            # 加载失败案例
            if "failure_cases" in data:
                for case_id, case_data in data["failure_cases"].items():
                    case = FailureCase(**case_data)
                    self.failure_cases[case_id] = case
            
            # 加载成功案例
            if "success_cases" in data:
                for case_id, case_data in data["success_cases"].items():
                    case = SuccessCase(**case_data)
                    self.success_cases[case_id] = case
            
            # 加载有效性分数
            if "effectiveness_scores" in data:
                self.effectiveness_scores = data["effectiveness_scores"]
            
            logger.info(f"Knowledge base loaded from: {self.knowledge_base_path}")
            
        except Exception as e:
            logger.error(f"Failed to load knowledge base: {e}")


class ExpertKnowledgeManager:
    """专家知识管理器"""
    
    def __init__(self, experts_directory: str = "expert_knowledge"):
        """
        初始化专家知识管理器
        
        Args:
            experts_directory: 专家知识库目录
        """
        self.experts_directory = Path(experts_directory)
        self.experts_directory.mkdir(exist_ok=True)
        
        # 专家知识库实例
        self.expert_knowledge_bases: Dict[str, ExpertKnowledgeBase] = {}
        
        # 角色到专家的映射
        self.role_expert_mapping: Dict[str, str] = {}
        
        logger.info(f"Expert Knowledge Manager initialized with directory: {experts_directory}")
    
    def register_expert(self, expert_profile: ExpertProfile, 
                       knowledge_base_path: Optional[str] = None) -> bool:
        """
        注册专家
        
        Args:
            expert_profile: 专家档案
            knowledge_base_path: 知识库文件路径
            
        Returns:
            注册是否成功
        """
        try:
            # 如果没有指定知识库路径，使用默认路径
            if not knowledge_base_path:
                knowledge_base_path = self.experts_directory / f"{expert_profile.expert_id}.json"
            
            # 创建专家知识库
            knowledge_base = ExpertKnowledgeBase(expert_profile, knowledge_base_path)
            
            # 注册到管理器
            self.expert_knowledge_bases[expert_profile.expert_id] = knowledge_base
            self.role_expert_mapping[expert_profile.role] = expert_profile.expert_id
            
            logger.info(f"Expert registered: {expert_profile.name} for role {expert_profile.role}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to register expert: {e}")
            return False
    
    def get_expert_for_role(self, role: str) -> Optional[ExpertKnowledgeBase]:
        """
        获取角色对应的专家知识库
        
        Args:
            role: MetaGPT角色名称
            
        Returns:
            专家知识库实例
        """
        expert_id = self.role_expert_mapping.get(role)
        if expert_id:
            return self.expert_knowledge_bases.get(expert_id)
        return None
    
    def get_expert_by_id(self, expert_id: str) -> Optional[ExpertKnowledgeBase]:
        """根据专家ID获取知识库"""
        return self.expert_knowledge_bases.get(expert_id)
    
    def list_experts(self) -> List[Dict[str, Any]]:
        """列出所有注册的专家"""
        experts = []
        for expert_id, kb in self.expert_knowledge_bases.items():
            experts.append({
                "expert_id": expert_id,
                "name": kb.expert_profile.name,
                "role": kb.expert_profile.role,
                "expertise_level": kb.expert_profile.expertise_level,
                "domains": kb.expert_profile.domains,
                "knowledge_count": len(kb.knowledge_items),
                "failure_cases": len(kb.failure_cases),
                "success_cases": len(kb.success_cases)
            })
        return experts
    
    def create_expert_from_template(self, role: str, expert_name: str, 
                                  expertise_level: ExpertiseLevel = ExpertiseLevel.SENIOR) -> Optional[str]:
        """
        从模板创建专家
        
        Args:
            role: MetaGPT角色
            expert_name: 专家姓名
            expertise_level: 专业水平
            
        Returns:
            专家ID
        """
        try:
            # 根据角色生成专家档案模板
            expert_id = f"{role.lower()}_{expert_name.lower().replace(' ', '_')}"
            
            # 角色特定的领域和专长
            role_templates = {
                "ProductManager": {
                    "domains": ["产品管理", "需求分析", "用户体验", "市场分析"],
                    "specializations": ["PRD编写", "用户故事", "产品规划", "竞品分析"],
                    "working_style": {"communication": "collaborative", "decision_making": "data_driven"},
                    "preferences": {"documentation": "详细", "meeting_frequency": "weekly"}
                },
                "Architect": {
                    "domains": ["系统架构", "技术选型", "性能优化", "安全设计"],
                    "specializations": ["微服务架构", "分布式系统", "数据库设计", "API设计"],
                    "working_style": {"approach": "systematic", "documentation": "comprehensive"},
                    "preferences": {"architecture_style": "modular", "technology_stack": "proven"}
                },
                "Engineer": {
                    "domains": ["软件开发", "代码质量", "测试", "部署"],
                    "specializations": ["全栈开发", "代码审查", "性能调优", "DevOps"],
                    "working_style": {"coding_style": "clean_code", "testing": "tdd"},
                    "preferences": {"framework": "mature", "code_style": "readable"}
                },
                "QaEngineer": {
                    "domains": ["质量保证", "测试设计", "自动化测试", "性能测试"],
                    "specializations": ["测试策略", "缺陷分析", "测试工具", "质量度量"],
                    "working_style": {"testing_approach": "comprehensive", "automation": "preferred"},
                    "preferences": {"test_coverage": "high", "automation_tools": "industry_standard"}
                }
            }
            
            template = role_templates.get(role, {
                "domains": ["通用"],
                "specializations": ["专业技能"],
                "working_style": {},
                "preferences": {}
            })
            
            expert_profile = ExpertProfile(
                expert_id=expert_id,
                name=expert_name,
                role=role,
                expertise_level=expertise_level,
                domains=template["domains"],
                years_of_experience=10 if expertise_level == ExpertiseLevel.SENIOR else 5,
                specializations=template["specializations"],
                working_style=template["working_style"],
                preferences=template["preferences"],
                bio=f"{expert_name}是一位经验丰富的{role}，专注于{', '.join(template['domains'])}领域。"
            )
            
            # 注册专家
            if self.register_expert(expert_profile):
                return expert_id
            
        except Exception as e:
            logger.error(f"Failed to create expert from template: {e}")
        
        return None
    
    def save_all_knowledge_bases(self):
        """保存所有专家知识库"""
        for expert_id, kb in self.expert_knowledge_bases.items():
            kb.save_knowledge_base()
    
    def get_system_statistics(self) -> Dict[str, Any]:
        """获取系统统计信息"""
        stats = {
            "total_experts": len(self.expert_knowledge_bases),
            "experts_by_role": {},
            "total_knowledge_items": 0,
            "total_failure_cases": 0,
            "total_success_cases": 0,
            "expertise_levels": {}
        }
        
        for kb in self.expert_knowledge_bases.values():
            # 按角色统计
            role = kb.expert_profile.role
            if role not in stats["experts_by_role"]:
                stats["experts_by_role"][role] = 0
            stats["experts_by_role"][role] += 1
            
            # 按专业水平统计
            level = kb.expert_profile.expertise_level.value
            if level not in stats["expertise_levels"]:
                stats["expertise_levels"][level] = 0
            stats["expertise_levels"][level] += 1
            
            # 知识统计
            stats["total_knowledge_items"] += len(kb.knowledge_items)
            stats["total_failure_cases"] += len(kb.failure_cases)
            stats["total_success_cases"] += len(kb.success_cases)
        
        return stats
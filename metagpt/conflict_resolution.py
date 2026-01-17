#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2026/1/15
@File    : conflict_resolution.py
@Desc    : Conflict Resolution模块 - 废案检测和冲突解决机制
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass, asdict
from enum import Enum

# 设置日志
logger = logging.getLogger(__name__)


class ConflictSeverity(str, Enum):
    """冲突严重程度"""
    LOW = "low"           # 低风险，建议注意
    MEDIUM = "medium"     # 中等风险，需要调整
    HIGH = "high"         # 高风险，强烈建议修改
    CRITICAL = "critical" # 严重风险，必须修改


class ConflictType(str, Enum):
    """冲突类型"""
    ANTI_PATTERN = "anti_pattern"           # 反模式冲突
    FAILURE_CASE = "failure_case"           # 失败案例冲突
    CONSTRAINT_VIOLATION = "constraint_violation"  # 约束违反
    RESOURCE_CONFLICT = "resource_conflict"  # 资源冲突
    TIMELINE_CONFLICT = "timeline_conflict"  # 时间线冲突
    TECHNICAL_DEBT = "technical_debt"       # 技术债务
    SCALABILITY_ISSUE = "scalability_issue" # 扩展性问题


class ResolutionStrategy(str, Enum):
    """解决策略"""
    AVOID = "avoid"           # 避免 - 完全改变方案
    MITIGATE = "mitigate"     # 缓解 - 降低风险
    ACCEPT = "accept"         # 接受 - 承担风险
    TRANSFER = "transfer"     # 转移 - 外包或延后
    MODIFY = "modify"         # 修改 - 调整方案


@dataclass
class ConflictDetection:
    """冲突检测结果"""
    conflict_id: str
    conflict_type: ConflictType
    severity: ConflictSeverity
    confidence_score: float  # 检测置信度 0-1
    description: str
    affected_components: List[str]
    root_cause: str
    evidence: List[str]  # 支持证据
    similar_cases: List[Dict[str, Any]]  # 相似历史案例
    detected_at: str = ""
    
    def __post_init__(self):
        if not self.detected_at:
            self.detected_at = datetime.now().isoformat()


@dataclass
class ResolutionOption:
    """解决方案选项"""
    option_id: str
    strategy: ResolutionStrategy
    title: str
    description: str
    implementation_steps: List[str]
    estimated_effort: str  # 预估工作量
    risk_reduction: float  # 风险降低程度 0-1
    side_effects: List[str]  # 副作用
    success_probability: float  # 成功概率 0-1
    cost_benefit_ratio: float  # 成本效益比
    prerequisites: List[str] = None
    
    def __post_init__(self):
        if self.prerequisites is None:
            self.prerequisites = []


@dataclass
class ConflictResolution:
    """冲突解决方案"""
    resolution_id: str
    conflict_id: str
    selected_option: ResolutionOption
    alternative_options: List[ResolutionOption]
    decision_rationale: str
    implementation_plan: Dict[str, Any]
    monitoring_metrics: List[str]
    rollback_plan: str
    created_at: str = ""
    status: str = "pending"  # pending, implementing, completed, failed
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


class ConflictDetector:
    """冲突检测器"""
    
    def __init__(self, expert_knowledge_base=None):
        """
        初始化冲突检测器
        
        Args:
            expert_knowledge_base: 专家知识库
        """
        self.expert_knowledge_base = expert_knowledge_base
        self.detection_rules: Dict[str, Any] = {}
        self.pattern_matchers: Dict[str, callable] = {}
        
        # 初始化检测规则
        self._initialize_detection_rules()
        self._initialize_pattern_matchers()
        
        logger.info("Conflict detector initialized")
    
    def _initialize_detection_rules(self):
        """初始化检测规则"""
        self.detection_rules = {
            # 技术架构相关规则
            "microservices_small_team": {
                "pattern": "微服务架构 + 小团队",
                "condition": lambda context: (
                    "微服务" in str(context).lower() and 
                    context.get("team_size", 10) < 5
                ),
                "severity": ConflictSeverity.HIGH,
                "type": ConflictType.ANTI_PATTERN,
                "message": "小团队采用微服务架构可能导致维护复杂度过高"
            },
            
            "premature_optimization": {
                "pattern": "过早优化",
                "condition": lambda context: (
                    any(word in str(context).lower() for word in ["性能优化", "缓存", "分布式"]) and
                    context.get("project_stage", "").lower() in ["初期", "早期", "原型"]
                ),
                "severity": ConflictSeverity.MEDIUM,
                "type": ConflictType.ANTI_PATTERN,
                "message": "项目早期进行复杂优化可能是过早优化"
            },
            
            # 项目管理相关规则
            "unrealistic_timeline": {
                "pattern": "不现实的时间线",
                "condition": lambda context: (
                    context.get("complexity", "").lower() == "high" and
                    context.get("timeline", "").lower() in ["1个月", "2个月", "紧急"]
                ),
                "severity": ConflictSeverity.HIGH,
                "type": ConflictType.TIMELINE_CONFLICT,
                "message": "高复杂度项目的时间线可能过于紧张"
            },
            
            "resource_overcommitment": {
                "pattern": "资源过度承诺",
                "condition": lambda context: (
                    context.get("team_size", 10) < 3 and
                    len(context.get("requirements", [])) > 10
                ),
                "severity": ConflictSeverity.MEDIUM,
                "type": ConflictType.RESOURCE_CONFLICT,
                "message": "团队规模相对需求数量可能不足"
            },
            
            # 产品设计相关规则
            "feature_creep": {
                "pattern": "功能蔓延",
                "condition": lambda context: (
                    len(context.get("features", [])) > 20 or
                    "所有功能" in str(context).lower()
                ),
                "severity": ConflictSeverity.MEDIUM,
                "type": ConflictType.ANTI_PATTERN,
                "message": "功能过多可能导致产品焦点分散"
            },
            
            "no_user_research": {
                "pattern": "缺乏用户研究",
                "condition": lambda context: (
                    "用户研究" not in str(context).lower() and
                    "用户调研" not in str(context).lower() and
                    context.get("project_type", "").lower() in ["产品", "应用", "平台"]
                ),
                "severity": ConflictSeverity.HIGH,
                "type": ConflictType.FAILURE_CASE,
                "message": "缺乏用户研究可能导致产品与用户需求不匹配"
            }
        }
    
    def _initialize_pattern_matchers(self):
        """初始化模式匹配器"""
        self.pattern_matchers = {
            "anti_pattern_matcher": self._match_anti_patterns,
            "failure_case_matcher": self._match_failure_cases,
            "constraint_matcher": self._match_constraint_violations,
            "resource_matcher": self._match_resource_conflicts,
            "timeline_matcher": self._match_timeline_conflicts
        }
    
    def detect_conflicts(self, plan: str, context: Dict[str, Any], 
                        task_type: str = None) -> List[ConflictDetection]:
        """
        检测计划中的冲突
        
        Args:
            plan: 计划描述
            context: 上下文信息
            task_type: 任务类型
            
        Returns:
            检测到的冲突列表
        """
        conflicts = []
        
        try:
            # 1. 基于规则的检测
            rule_conflicts = self._detect_by_rules(plan, context)
            conflicts.extend(rule_conflicts)
            
            # 2. 基于历史案例的检测
            if self.expert_knowledge_base:
                case_conflicts = self._detect_by_failure_cases(plan, context)
                conflicts.extend(case_conflicts)
            
            # 3. 基于模式匹配的检测
            pattern_conflicts = self._detect_by_patterns(plan, context)
            conflicts.extend(pattern_conflicts)
            
            # 4. 去重和排序
            conflicts = self._deduplicate_conflicts(conflicts)
            conflicts.sort(key=lambda x: (x.severity.value, -x.confidence_score))
            
            logger.info(f"Detected {len(conflicts)} conflicts for plan: {plan[:50]}...")
            
        except Exception as e:
            logger.error(f"Error in conflict detection: {e}")
        
        return conflicts
    
    def _detect_by_rules(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """基于规则的冲突检测"""
        conflicts = []
        
        for rule_id, rule in self.detection_rules.items():
            try:
                if rule["condition"](context):
                    conflict = ConflictDetection(
                        conflict_id=f"rule_{rule_id}_{int(datetime.now().timestamp())}",
                        conflict_type=rule["type"],
                        severity=rule["severity"],
                        confidence_score=0.8,  # 规则匹配的置信度较高
                        description=rule["message"],
                        affected_components=self._extract_affected_components(plan, context),
                        root_cause=f"违反了规则: {rule['pattern']}",
                        evidence=[f"规则匹配: {rule['pattern']}", f"上下文: {str(context)[:200]}"],
                        similar_cases=[]
                    )
                    conflicts.append(conflict)
                    
            except Exception as e:
                logger.warning(f"Error applying rule {rule_id}: {e}")
        
        return conflicts
    
    def _detect_by_failure_cases(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """基于历史失败案例的冲突检测"""
        conflicts = []
        
        try:
            # 搜索相关失败案例
            failure_cases = self.expert_knowledge_base.search_failure_cases(plan, top_k=5)
            
            for case in failure_cases:
                # 计算上下文相似度
                similarity = self._calculate_context_similarity(context, case.context)
                
                if similarity > 0.3:  # 相似度阈值
                    conflict = ConflictDetection(
                        conflict_id=f"case_{case.case_id}_{int(datetime.now().timestamp())}",
                        conflict_type=ConflictType.FAILURE_CASE,
                        severity=self._map_severity_from_case(case.severity),
                        confidence_score=similarity,
                        description=f"计划与历史失败案例相似: {case.title}",
                        affected_components=self._extract_affected_components(plan, context),
                        root_cause=f"历史失败原因: {'; '.join(case.root_causes[:2])}",
                        evidence=case.warning_signs,
                        similar_cases=[{
                            "case_id": case.case_id,
                            "title": case.title,
                            "similarity": similarity,
                            "root_causes": case.root_causes,
                            "prevention_strategies": case.prevention_strategies
                        }]
                    )
                    conflicts.append(conflict)
                    
        except Exception as e:
            logger.warning(f"Error in failure case detection: {e}")
        
        return conflicts
    
    def _detect_by_patterns(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """基于模式匹配的冲突检测"""
        conflicts = []
        
        for matcher_name, matcher_func in self.pattern_matchers.items():
            try:
                pattern_conflicts = matcher_func(plan, context)
                conflicts.extend(pattern_conflicts)
            except Exception as e:
                logger.warning(f"Error in pattern matcher {matcher_name}: {e}")
        
        return conflicts
    
    def _match_anti_patterns(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """匹配反模式"""
        conflicts = []
        
        # 检查常见反模式
        anti_patterns = {
            "god_object": {
                "keywords": ["一个类", "所有功能", "大类"],
                "severity": ConflictSeverity.MEDIUM,
                "description": "可能存在上帝对象反模式"
            },
            "copy_paste": {
                "keywords": ["复制", "粘贴", "重复代码"],
                "severity": ConflictSeverity.LOW,
                "description": "可能存在复制粘贴编程反模式"
            },
            "magic_numbers": {
                "keywords": ["硬编码", "魔法数字", "固定值"],
                "severity": ConflictSeverity.LOW,
                "description": "可能存在魔法数字反模式"
            }
        }
        
        plan_lower = plan.lower()
        
        for pattern_name, pattern_info in anti_patterns.items():
            if any(keyword in plan_lower for keyword in pattern_info["keywords"]):
                conflict = ConflictDetection(
                    conflict_id=f"antipattern_{pattern_name}_{int(datetime.now().timestamp())}",
                    conflict_type=ConflictType.ANTI_PATTERN,
                    severity=pattern_info["severity"],
                    confidence_score=0.6,
                    description=pattern_info["description"],
                    affected_components=["代码设计"],
                    root_cause=f"检测到反模式: {pattern_name}",
                    evidence=[f"关键词匹配: {pattern_info['keywords']}"],
                    similar_cases=[]
                )
                conflicts.append(conflict)
        
        return conflicts
    
    def _match_failure_cases(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """匹配失败案例模式"""
        # 这个方法已经在 _detect_by_failure_cases 中实现
        return []
    
    def _match_constraint_violations(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """匹配约束违反"""
        conflicts = []
        
        # 检查常见约束违反
        constraints = context.get("constraints", [])
        
        for constraint in constraints:
            constraint_lower = str(constraint).lower()
            plan_lower = plan.lower()
            
            # 简单的约束冲突检测
            if "预算" in constraint_lower and any(word in plan_lower for word in ["昂贵", "高成本", "大量投入"]):
                conflict = ConflictDetection(
                    conflict_id=f"constraint_budget_{int(datetime.now().timestamp())}",
                    conflict_type=ConflictType.CONSTRAINT_VIOLATION,
                    severity=ConflictSeverity.HIGH,
                    confidence_score=0.7,
                    description="计划可能违反预算约束",
                    affected_components=["预算", "资源"],
                    root_cause="计划涉及高成本方案，可能超出预算限制",
                    evidence=[f"约束: {constraint}", f"计划: {plan[:100]}"],
                    similar_cases=[]
                )
                conflicts.append(conflict)
        
        return conflicts
    
    def _match_resource_conflicts(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """匹配资源冲突"""
        conflicts = []
        
        team_size = context.get("team_size", 0)
        timeline = context.get("timeline", "")
        
        # 检查人力资源冲突
        if team_size < 3 and any(word in plan.lower() for word in ["复杂", "大型", "多模块"]):
            conflict = ConflictDetection(
                conflict_id=f"resource_team_{int(datetime.now().timestamp())}",
                conflict_type=ConflictType.RESOURCE_CONFLICT,
                severity=ConflictSeverity.MEDIUM,
                confidence_score=0.6,
                description="团队规模可能不足以支撑复杂项目",
                affected_components=["人力资源", "项目范围"],
                root_cause=f"团队规模({team_size})相对项目复杂度不足",
                evidence=[f"团队规模: {team_size}", f"项目复杂度: 高"],
                similar_cases=[]
            )
            conflicts.append(conflict)
        
        return conflicts
    
    def _match_timeline_conflicts(self, plan: str, context: Dict[str, Any]) -> List[ConflictDetection]:
        """匹配时间线冲突"""
        conflicts = []
        
        timeline = context.get("timeline", "").lower()
        complexity = context.get("complexity", "").lower()
        
        # 检查时间线冲突
        if complexity in ["高", "复杂"] and timeline in ["1个月", "2个月", "紧急", "很快"]:
            conflict = ConflictDetection(
                conflict_id=f"timeline_unrealistic_{int(datetime.now().timestamp())}",
                conflict_type=ConflictType.TIMELINE_CONFLICT,
                severity=ConflictSeverity.HIGH,
                confidence_score=0.8,
                description="项目时间线可能不现实",
                affected_components=["项目计划", "交付时间"],
                root_cause=f"高复杂度项目({complexity})的时间线({timeline})过于紧张",
                evidence=[f"复杂度: {complexity}", f"时间线: {timeline}"],
                similar_cases=[]
            )
            conflicts.append(conflict)
        
        return conflicts
    
    def _calculate_context_similarity(self, context1: Dict[str, Any], 
                                    context2: Dict[str, Any]) -> float:
        """计算上下文相似度"""
        if not context1 or not context2:
            return 0.0
        
        # 获取公共键
        common_keys = set(context1.keys()) & set(context2.keys())
        if not common_keys:
            return 0.0
        
        matches = 0
        for key in common_keys:
            val1, val2 = str(context1[key]).lower(), str(context2[key]).lower()
            
            # 精确匹配
            if val1 == val2:
                matches += 2
            # 包含匹配
            elif val1 in val2 or val2 in val1:
                matches += 1
            # 数值相似性
            elif key in ["team_size", "timeline", "budget"]:
                try:
                    num1, num2 = float(val1), float(val2)
                    if abs(num1 - num2) / max(num1, num2) < 0.3:  # 30%以内的差异
                        matches += 1
                except:
                    pass
        
        return min(1.0, matches / (len(common_keys) * 2))
    
    def _map_severity_from_case(self, case_severity: int) -> ConflictSeverity:
        """将案例严重程度映射到冲突严重程度"""
        if case_severity >= 4:
            return ConflictSeverity.CRITICAL
        elif case_severity >= 3:
            return ConflictSeverity.HIGH
        elif case_severity >= 2:
            return ConflictSeverity.MEDIUM
        else:
            return ConflictSeverity.LOW
    
    def _extract_affected_components(self, plan: str, context: Dict[str, Any]) -> List[str]:
        """提取受影响的组件"""
        components = []
        
        # 基于关键词提取组件
        component_keywords = {
            "架构": ["架构", "设计", "系统"],
            "数据库": ["数据库", "存储", "数据"],
            "前端": ["前端", "界面", "UI", "用户体验"],
            "后端": ["后端", "API", "服务"],
            "测试": ["测试", "质量", "QA"],
            "部署": ["部署", "发布", "上线"],
            "安全": ["安全", "权限", "认证"],
            "性能": ["性能", "优化", "缓存"]
        }
        
        plan_lower = plan.lower()
        context_str = str(context).lower()
        
        for component, keywords in component_keywords.items():
            if any(keyword in plan_lower or keyword in context_str for keyword in keywords):
                components.append(component)
        
        return components or ["通用"]
    
    def _deduplicate_conflicts(self, conflicts: List[ConflictDetection]) -> List[ConflictDetection]:
        """去重冲突"""
        seen = set()
        unique_conflicts = []
        
        for conflict in conflicts:
            # 基于描述和类型创建唯一标识
            key = (conflict.conflict_type, conflict.description[:50])
            if key not in seen:
                seen.add(key)
                unique_conflicts.append(conflict)
        
        return unique_conflicts


class ConflictResolver:
    """冲突解决器"""
    
    def __init__(self, expert_knowledge_base=None):
        """
        初始化冲突解决器
        
        Args:
            expert_knowledge_base: 专家知识库
        """
        self.expert_knowledge_base = expert_knowledge_base
        self.resolution_strategies: Dict[str, callable] = {}
        self.solution_templates: Dict[str, Dict[str, Any]] = {}
        
        # 初始化解决策略
        self._initialize_resolution_strategies()
        self._initialize_solution_templates()
        
        logger.info("Conflict resolver initialized")
    
    def _initialize_resolution_strategies(self):
        """初始化解决策略"""
        self.resolution_strategies = {
            ConflictType.ANTI_PATTERN: self._resolve_anti_pattern,
            ConflictType.FAILURE_CASE: self._resolve_failure_case,
            ConflictType.CONSTRAINT_VIOLATION: self._resolve_constraint_violation,
            ConflictType.RESOURCE_CONFLICT: self._resolve_resource_conflict,
            ConflictType.TIMELINE_CONFLICT: self._resolve_timeline_conflict,
            ConflictType.TECHNICAL_DEBT: self._resolve_technical_debt,
            ConflictType.SCALABILITY_ISSUE: self._resolve_scalability_issue
        }
    
    def _initialize_solution_templates(self):
        """初始化解决方案模板"""
        self.solution_templates = {
            "microservices_small_team": {
                "avoid": {
                    "title": "采用模块化单体架构",
                    "description": "使用模块化单体架构替代微服务，降低复杂度",
                    "steps": ["设计模块边界", "实现模块化结构", "建立清晰接口"],
                    "effort": "中等",
                    "risk_reduction": 0.8
                },
                "mitigate": {
                    "title": "简化微服务设计",
                    "description": "减少服务数量，使用更粗粒度的服务划分",
                    "steps": ["重新评估服务边界", "合并相关服务", "简化服务间通信"],
                    "effort": "较高",
                    "risk_reduction": 0.6
                }
            },
            
            "unrealistic_timeline": {
                "modify": {
                    "title": "调整项目范围或时间线",
                    "description": "重新评估项目范围，调整时间线或减少功能",
                    "steps": ["重新评估需求优先级", "识别可延后功能", "调整里程碑"],
                    "effort": "低",
                    "risk_reduction": 0.9
                },
                "mitigate": {
                    "title": "增加资源投入",
                    "description": "通过增加人力或外包来缓解时间压力",
                    "steps": ["评估资源需求", "招聘或外包", "重新分配任务"],
                    "effort": "高",
                    "risk_reduction": 0.7
                }
            },
            
            "no_user_research": {
                "avoid": {
                    "title": "进行用户研究",
                    "description": "在开发前进行充分的用户研究和需求验证",
                    "steps": ["设计用户调研方案", "执行用户访谈", "分析用户需求", "验证产品假设"],
                    "effort": "中等",
                    "risk_reduction": 0.9
                },
                "mitigate": {
                    "title": "快速用户验证",
                    "description": "通过原型和MVP快速验证用户需求",
                    "steps": ["制作原型", "用户测试", "收集反馈", "快速迭代"],
                    "effort": "较低",
                    "risk_reduction": 0.7
                }
            }
        }
    
    def resolve_conflicts(self, conflicts: List[ConflictDetection], 
                         context: Dict[str, Any]) -> List[ConflictResolution]:
        """
        解决冲突列表
        
        Args:
            conflicts: 检测到的冲突列表
            context: 上下文信息
            
        Returns:
            冲突解决方案列表
        """
        resolutions = []
        
        for conflict in conflicts:
            try:
                resolution = self.resolve_single_conflict(conflict, context)
                if resolution:
                    resolutions.append(resolution)
            except Exception as e:
                logger.error(f"Error resolving conflict {conflict.conflict_id}: {e}")
        
        return resolutions
    
    def resolve_single_conflict(self, conflict: ConflictDetection, 
                              context: Dict[str, Any]) -> Optional[ConflictResolution]:
        """
        解决单个冲突
        
        Args:
            conflict: 冲突检测结果
            context: 上下文信息
            
        Returns:
            冲突解决方案
        """
        try:
            # 获取解决策略函数
            resolver_func = self.resolution_strategies.get(conflict.conflict_type)
            
            if resolver_func:
                options = resolver_func(conflict, context)
            else:
                options = self._generate_generic_options(conflict, context)
            
            if not options:
                return None
            
            # 选择最佳方案
            selected_option = self._select_best_option(options, conflict, context)
            alternative_options = [opt for opt in options if opt.option_id != selected_option.option_id]
            
            # 创建解决方案
            resolution = ConflictResolution(
                resolution_id=f"resolution_{conflict.conflict_id}",
                conflict_id=conflict.conflict_id,
                selected_option=selected_option,
                alternative_options=alternative_options,
                decision_rationale=self._generate_decision_rationale(selected_option, conflict),
                implementation_plan=self._create_implementation_plan(selected_option),
                monitoring_metrics=self._define_monitoring_metrics(conflict, selected_option),
                rollback_plan=self._create_rollback_plan(selected_option)
            )
            
            return resolution
            
        except Exception as e:
            logger.error(f"Error in single conflict resolution: {e}")
            return None
    
    def _resolve_anti_pattern(self, conflict: ConflictDetection, 
                            context: Dict[str, Any]) -> List[ResolutionOption]:
        """解决反模式冲突"""
        options = []
        
        # 基于具体的反模式类型生成解决方案
        if "微服务" in conflict.description and "小团队" in conflict.description:
            template_key = "microservices_small_team"
        else:
            template_key = "generic_anti_pattern"
        
        templates = self.solution_templates.get(template_key, {})
        
        for strategy, template in templates.items():
            option = ResolutionOption(
                option_id=f"option_{strategy}_{int(datetime.now().timestamp())}",
                strategy=ResolutionStrategy(strategy),
                title=template["title"],
                description=template["description"],
                implementation_steps=template["steps"],
                estimated_effort=template["effort"],
                risk_reduction=template["risk_reduction"],
                side_effects=template.get("side_effects", []),
                success_probability=template.get("success_probability", 0.8),
                cost_benefit_ratio=template.get("cost_benefit_ratio", 1.0)
            )
            options.append(option)
        
        return options
    
    def _resolve_failure_case(self, conflict: ConflictDetection, 
                            context: Dict[str, Any]) -> List[ResolutionOption]:
        """解决失败案例冲突"""
        options = []
        
        # 从相似案例中提取预防策略
        for case_info in conflict.similar_cases:
            prevention_strategies = case_info.get("prevention_strategies", [])
            
            for i, strategy in enumerate(prevention_strategies[:2]):  # 最多取前2个策略
                option = ResolutionOption(
                    option_id=f"option_prevention_{i}_{int(datetime.now().timestamp())}",
                    strategy=ResolutionStrategy.AVOID,
                    title=f"预防策略: {strategy[:30]}",
                    description=f"基于历史案例的预防策略: {strategy}",
                    implementation_steps=self._break_down_strategy(strategy),
                    estimated_effort="中等",
                    risk_reduction=0.8,
                    side_effects=[],
                    success_probability=0.85,
                    cost_benefit_ratio=1.2
                )
                options.append(option)
        
        # 如果没有具体的预防策略，生成通用方案
        if not options:
            options = self._generate_generic_failure_options(conflict)
        
        return options
    
    def _resolve_constraint_violation(self, conflict: ConflictDetection, 
                                    context: Dict[str, Any]) -> List[ResolutionOption]:
        """解决约束违反冲突"""
        options = []
        
        if "预算" in conflict.description:
            options.extend([
                ResolutionOption(
                    option_id=f"budget_reduce_{int(datetime.now().timestamp())}",
                    strategy=ResolutionStrategy.MODIFY,
                    title="减少项目范围",
                    description="通过减少功能或降低质量要求来控制成本",
                    implementation_steps=["重新评估需求优先级", "识别可选功能", "调整质量标准"],
                    estimated_effort="低",
                    risk_reduction=0.9,
                    side_effects=["功能减少", "可能影响用户体验"],
                    success_probability=0.9,
                    cost_benefit_ratio=1.5
                ),
                ResolutionOption(
                    option_id=f"budget_increase_{int(datetime.now().timestamp())}",
                    strategy=ResolutionStrategy.ACCEPT,
                    title="申请额外预算",
                    description="向管理层申请增加项目预算",
                    implementation_steps=["准备预算申请", "制作成本效益分析", "向管理层汇报"],
                    estimated_effort="中等",
                    risk_reduction=0.7,
                    side_effects=["增加成本", "可能被拒绝"],
                    success_probability=0.6,
                    cost_benefit_ratio=0.8
                )
            ])
        
        return options
    
    def _resolve_resource_conflict(self, conflict: ConflictDetection, 
                                 context: Dict[str, Any]) -> List[ResolutionOption]:
        """解决资源冲突"""
        options = []
        
        options.extend([
            ResolutionOption(
                option_id=f"resource_hire_{int(datetime.now().timestamp())}",
                strategy=ResolutionStrategy.MITIGATE,
                title="增加团队成员",
                description="招聘或临时调配更多团队成员",
                implementation_steps=["评估人力需求", "制定招聘计划", "面试和入职"],
                estimated_effort="高",
                risk_reduction=0.8,
                side_effects=["增加成本", "团队磨合时间"],
                success_probability=0.7,
                cost_benefit_ratio=1.0
            ),
            ResolutionOption(
                option_id=f"resource_outsource_{int(datetime.now().timestamp())}",
                strategy=ResolutionStrategy.TRANSFER,
                title="外包部分工作",
                description="将部分非核心工作外包给第三方",
                implementation_steps=["识别可外包工作", "选择外包供应商", "管理外包关系"],
                estimated_effort="中等",
                risk_reduction=0.6,
                side_effects=["质量控制难度", "沟通成本"],
                success_probability=0.8,
                cost_benefit_ratio=1.2
            )
        ])
        
        return options
    
    def _resolve_timeline_conflict(self, conflict: ConflictDetection, 
                                 context: Dict[str, Any]) -> List[ResolutionOption]:
        """解决时间线冲突"""
        template_key = "unrealistic_timeline"
        templates = self.solution_templates.get(template_key, {})
        
        options = []
        for strategy, template in templates.items():
            option = ResolutionOption(
                option_id=f"timeline_{strategy}_{int(datetime.now().timestamp())}",
                strategy=ResolutionStrategy(strategy),
                title=template["title"],
                description=template["description"],
                implementation_steps=template["steps"],
                estimated_effort=template["effort"],
                risk_reduction=template["risk_reduction"],
                side_effects=template.get("side_effects", []),
                success_probability=template.get("success_probability", 0.8),
                cost_benefit_ratio=template.get("cost_benefit_ratio", 1.0)
            )
            options.append(option)
        
        return options
    
    def _resolve_technical_debt(self, conflict: ConflictDetection, 
                              context: Dict[str, Any]) -> List[ResolutionOption]:
        """解决技术债务冲突"""
        return self._generate_generic_options(conflict, context)
    
    def _resolve_scalability_issue(self, conflict: ConflictDetection, 
                                 context: Dict[str, Any]) -> List[ResolutionOption]:
        """解决扩展性问题冲突"""
        return self._generate_generic_options(conflict, context)
    
    def _generate_generic_options(self, conflict: ConflictDetection, 
                                context: Dict[str, Any]) -> List[ResolutionOption]:
        """生成通用解决方案"""
        options = []
        
        # 通用的避免策略
        options.append(ResolutionOption(
            option_id=f"generic_avoid_{int(datetime.now().timestamp())}",
            strategy=ResolutionStrategy.AVOID,
            title="重新设计方案",
            description=f"完全避免导致{conflict.description}的设计方案",
            implementation_steps=["分析问题根源", "设计替代方案", "评估新方案"],
            estimated_effort="高",
            risk_reduction=0.9,
            side_effects=["需要重新设计", "可能延期"],
            success_probability=0.8,
            cost_benefit_ratio=1.0
        ))
        
        # 通用的缓解策略
        options.append(ResolutionOption(
            option_id=f"generic_mitigate_{int(datetime.now().timestamp())}",
            strategy=ResolutionStrategy.MITIGATE,
            title="降低风险影响",
            description=f"采取措施降低{conflict.description}的影响",
            implementation_steps=["识别风险点", "制定缓解措施", "监控风险状态"],
            estimated_effort="中等",
            risk_reduction=0.6,
            side_effects=["需要额外监控", "可能增加复杂度"],
            success_probability=0.7,
            cost_benefit_ratio=1.2
        ))
        
        return options
    
    def _generate_generic_failure_options(self, conflict: ConflictDetection) -> List[ResolutionOption]:
        """生成通用失败案例解决方案"""
        return [
            ResolutionOption(
                option_id=f"failure_avoid_{int(datetime.now().timestamp())}",
                strategy=ResolutionStrategy.AVOID,
                title="避免重复历史错误",
                description="基于历史失败案例，完全避免相似的做法",
                implementation_steps=["研究历史案例", "识别失败原因", "设计替代方案"],
                estimated_effort="中等",
                risk_reduction=0.8,
                side_effects=["可能过度保守"],
                success_probability=0.85,
                cost_benefit_ratio=1.3
            )
        ]
    
    def _break_down_strategy(self, strategy: str) -> List[str]:
        """将策略分解为具体步骤"""
        # 简单的策略分解逻辑
        if "用户" in strategy:
            return ["进行用户调研", "分析用户需求", "验证用户反馈"]
        elif "测试" in strategy:
            return ["设计测试方案", "执行测试", "分析测试结果"]
        elif "监控" in strategy:
            return ["建立监控指标", "实施监控系统", "定期检查状态"]
        else:
            return ["制定详细计划", "分步骤实施", "监控执行效果"]
    
    def _select_best_option(self, options: List[ResolutionOption], 
                          conflict: ConflictDetection, 
                          context: Dict[str, Any]) -> ResolutionOption:
        """选择最佳解决方案"""
        if not options:
            return None
        
        # 计算每个选项的综合得分
        scored_options = []
        
        for option in options:
            score = self._calculate_option_score(option, conflict, context)
            scored_options.append((score, option))
        
        # 按得分排序，选择最高分的选项
        scored_options.sort(reverse=True, key=lambda x: x[0])
        
        return scored_options[0][1]
    
    def _calculate_option_score(self, option: ResolutionOption, 
                              conflict: ConflictDetection, 
                              context: Dict[str, Any]) -> float:
        """计算解决方案选项的得分"""
        score = 0.0
        
        # 风险降低权重 (40%)
        score += option.risk_reduction * 0.4
        
        # 成功概率权重 (30%)
        score += option.success_probability * 0.3
        
        # 成本效益比权重 (20%)
        score += min(2.0, option.cost_benefit_ratio) / 2.0 * 0.2
        
        # 工作量权重 (10%) - 工作量越低得分越高
        effort_score = {"低": 1.0, "较低": 0.8, "中等": 0.6, "较高": 0.4, "高": 0.2}.get(option.estimated_effort, 0.5)
        score += effort_score * 0.1
        
        # 根据冲突严重程度调整权重
        if conflict.severity == ConflictSeverity.CRITICAL:
            score *= 1.2  # 严重冲突优先考虑风险降低
        elif conflict.severity == ConflictSeverity.LOW:
            score *= 0.9  # 低风险冲突可以考虑成本效益
        
        return score
    
    def _generate_decision_rationale(self, option: ResolutionOption, 
                                   conflict: ConflictDetection) -> str:
        """生成决策理由"""
        return f"""
选择 '{option.title}' 作为解决方案的理由：
1. 风险降低程度: {option.risk_reduction:.1%}
2. 成功概率: {option.success_probability:.1%}
3. 成本效益比: {option.cost_benefit_ratio:.1f}
4. 预估工作量: {option.estimated_effort}
5. 冲突严重程度: {conflict.severity.value}

该方案能够有效解决 {conflict.description}，同时平衡了风险、成本和实施难度。
        """.strip()
    
    def _create_implementation_plan(self, option: ResolutionOption) -> Dict[str, Any]:
        """创建实施计划"""
        return {
            "strategy": option.strategy.value,
            "steps": option.implementation_steps,
            "estimated_effort": option.estimated_effort,
            "prerequisites": option.prerequisites,
            "timeline": self._estimate_timeline(option),
            "resources_needed": self._estimate_resources(option),
            "milestones": self._define_milestones(option)
        }
    
    def _estimate_timeline(self, option: ResolutionOption) -> str:
        """估算时间线"""
        effort_timeline = {
            "低": "1-2周",
            "较低": "2-3周", 
            "中等": "1-2个月",
            "较高": "2-3个月",
            "高": "3-6个月"
        }
        return effort_timeline.get(option.estimated_effort, "待评估")
    
    def _estimate_resources(self, option: ResolutionOption) -> List[str]:
        """估算所需资源"""
        resources = []
        
        if option.strategy == ResolutionStrategy.AVOID:
            resources.extend(["设计师", "架构师"])
        elif option.strategy == ResolutionStrategy.MITIGATE:
            resources.extend(["项目经理", "技术专家"])
        elif option.strategy == ResolutionStrategy.TRANSFER:
            resources.extend(["采购专员", "供应商管理"])
        
        return resources
    
    def _define_milestones(self, option: ResolutionOption) -> List[str]:
        """定义里程碑"""
        milestones = []
        
        steps = option.implementation_steps
        if len(steps) >= 3:
            milestones = [
                f"完成{steps[0]}",
                f"完成{steps[len(steps)//2]}",
                f"完成{steps[-1]}"
            ]
        else:
            milestones = [f"完成{step}" for step in steps]
        
        return milestones
    
    def _define_monitoring_metrics(self, conflict: ConflictDetection, 
                                 option: ResolutionOption) -> List[str]:
        """定义监控指标"""
        metrics = []
        
        # 基于冲突类型定义指标
        if conflict.conflict_type == ConflictType.TIMELINE_CONFLICT:
            metrics.extend(["项目进度", "里程碑完成率", "延期风险"])
        elif conflict.conflict_type == ConflictType.RESOURCE_CONFLICT:
            metrics.extend(["资源利用率", "团队负荷", "成本控制"])
        elif conflict.conflict_type == ConflictType.FAILURE_CASE:
            metrics.extend(["风险指标", "预警信号", "成功率"])
        
        # 通用指标
        metrics.extend(["解决方案执行进度", "风险降低效果"])
        
        return metrics
    
    def _create_rollback_plan(self, option: ResolutionOption) -> str:
        """创建回滚计划"""
        return f"""
回滚计划 - {option.title}:
1. 监控关键指标，如发现异常立即启动回滚
2. 保留原方案的备份和文档
3. 准备快速恢复的技术手段
4. 建立决策点和回滚触发条件
5. 确保团队了解回滚流程

回滚触发条件：
- 风险指标超过预设阈值
- 实施成本超出预算50%
- 团队反馈严重负面
- 出现不可预见的技术问题
        """.strip()


class ConflictResolutionEngine:
    """冲突解决引擎 - 整合检测和解决功能"""
    
    def __init__(self, expert_knowledge_base=None):
        """
        初始化冲突解决引擎
        
        Args:
            expert_knowledge_base: 专家知识库
        """
        self.detector = ConflictDetector(expert_knowledge_base)
        self.resolver = ConflictResolver(expert_knowledge_base)
        self.resolution_history: List[ConflictResolution] = []
        
        logger.info("Conflict resolution engine initialized")
    
    def analyze_and_resolve(self, plan: str, context: Dict[str, Any], 
                          task_type: str = None) -> Dict[str, Any]:
        """
        分析计划并提供冲突解决方案
        
        Args:
            plan: 计划描述
            context: 上下文信息
            task_type: 任务类型
            
        Returns:
            分析和解决结果
        """
        try:
            # 1. 检测冲突
            conflicts = self.detector.detect_conflicts(plan, context, task_type)
            
            # 2. 解决冲突
            resolutions = self.resolver.resolve_conflicts(conflicts, context)
            
            # 3. 保存历史记录
            self.resolution_history.extend(resolutions)
            
            # 4. 生成分析报告
            analysis_result = {
                "plan": plan,
                "context": context,
                "conflicts_detected": len(conflicts),
                "conflicts": [asdict(conflict) for conflict in conflicts],
                "resolutions": [asdict(resolution) for resolution in resolutions],
                "summary": self._generate_summary(conflicts, resolutions),
                "recommendations": self._generate_recommendations(conflicts, resolutions),
                "risk_level": self._assess_overall_risk(conflicts),
                "analyzed_at": datetime.now().isoformat()
            }
            
            logger.info(f"Analyzed plan with {len(conflicts)} conflicts and {len(resolutions)} resolutions")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error in conflict analysis and resolution: {e}")
            return {
                "error": str(e),
                "plan": plan,
                "context": context,
                "analyzed_at": datetime.now().isoformat()
            }
    
    def _generate_summary(self, conflicts: List[ConflictDetection], 
                         resolutions: List[ConflictResolution]) -> str:
        """生成分析摘要"""
        if not conflicts:
            return "✅ 未检测到明显冲突，计划可以执行。"
        
        severity_counts = {}
        for conflict in conflicts:
            severity = conflict.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        summary_parts = [f"检测到 {len(conflicts)} 个潜在冲突："]
        
        for severity, count in severity_counts.items():
            emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(severity, "⚪")
            summary_parts.append(f"  {emoji} {severity.upper()}: {count}个")
        
        if resolutions:
            summary_parts.append(f"\n提供了 {len(resolutions)} 个解决方案。")
        
        return "\n".join(summary_parts)
    
    def _generate_recommendations(self, conflicts: List[ConflictDetection], 
                                resolutions: List[ConflictResolution]) -> List[str]:
        """生成建议"""
        recommendations = []
        
        # 基于冲突严重程度生成建议
        critical_conflicts = [c for c in conflicts if c.severity == ConflictSeverity.CRITICAL]
        high_conflicts = [c for c in conflicts if c.severity == ConflictSeverity.HIGH]
        
        if critical_conflicts:
            recommendations.append("🚨 发现严重冲突，强烈建议在执行前解决这些问题")
        
        if high_conflicts:
            recommendations.append("⚠️ 发现高风险冲突，建议优先处理")
        
        # 基于解决方案生成建议
        if resolutions:
            avoid_strategies = [r for r in resolutions if r.selected_option.strategy == ResolutionStrategy.AVOID]
            if avoid_strategies:
                recommendations.append("💡 建议采用避免策略，重新设计相关方案")
        
        if not recommendations:
            recommendations.append("✅ 整体风险可控，可以按计划执行")
        
        return recommendations
    
    def _assess_overall_risk(self, conflicts: List[ConflictDetection]) -> str:
        """评估整体风险等级"""
        if not conflicts:
            return "低"
        
        severity_scores = {
            ConflictSeverity.CRITICAL: 4,
            ConflictSeverity.HIGH: 3,
            ConflictSeverity.MEDIUM: 2,
            ConflictSeverity.LOW: 1
        }
        
        total_score = sum(severity_scores[c.severity] for c in conflicts)
        avg_score = total_score / len(conflicts)
        
        if avg_score >= 3.5:
            return "严重"
        elif avg_score >= 2.5:
            return "高"
        elif avg_score >= 1.5:
            return "中等"
        else:
            return "低"
    
    def get_resolution_statistics(self) -> Dict[str, Any]:
        """获取解决方案统计信息"""
        if not self.resolution_history:
            return {"total_resolutions": 0}
        
        stats = {
            "total_resolutions": len(self.resolution_history),
            "strategies_used": {},
            "success_rate": 0.0,
            "avg_risk_reduction": 0.0
        }
        
        # 统计策略使用情况
        for resolution in self.resolution_history:
            strategy = resolution.selected_option.strategy.value
            stats["strategies_used"][strategy] = stats["strategies_used"].get(strategy, 0) + 1
        
        # 计算平均风险降低
        risk_reductions = [r.selected_option.risk_reduction for r in self.resolution_history]
        if risk_reductions:
            stats["avg_risk_reduction"] = sum(risk_reductions) / len(risk_reductions)
        
        return stats
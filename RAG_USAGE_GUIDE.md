# MetaGPT RAG功能使用指南

## 概述

已成功为MetaGPT添加了RAG（检索增强生成）功能，让每个角色在执行任务时能够检索自己领域的专业知识库内容，从而提升输出的专业性和准确性。

## 知识库位置

**知识库目录：`knowledge_base/`**

请将您的文本库文件放在此目录下。目前已创建了以下示例知识库文件：

```
knowledge_base/
├── README.md              # 知识库使用说明
├── product_manager.txt    # 产品经理知识库
├── architect.txt          # 架构师知识库
├── engineer.txt           # 工程师知识库
├── qa_engineer.txt        # QA工程师知识库
├── data_analyst.txt       # 数据分析师知识库
└── team_leader.txt        # 团队领导知识库
```

## 角色与知识库映射

| 角色类 | 知识库文件 | 说明 |
|--------|-----------|------|
| ProductManager | product_manager.txt | 产品经理专业知识 |
| Architect | architect.txt | 架构师专业知识 |
| Engineer | engineer.txt | 工程师专业知识 |
| Engineer2 | engineer.txt | 工程师专业知识（共用） |
| QaEngineer | qa_engineer.txt | QA工程师专业知识 |
| DataAnalyst | data_analyst.txt | 数据分析师专业知识 |
| TeamLeader | team_leader.txt | 团队领导专业知识 |

## 如何使用

### 1. 自动使用（推荐）

RAG功能已集成到角色基类中，**无需修改任何代码**，角色会自动使用知识库：

```python
from metagpt.software_company import generate_repo

# 直接运行，角色会自动使用RAG
repo = generate_repo("Create a 2048 game")
```

### 2. 自定义知识库内容

您可以根据需求修改知识库文件：

1. **编辑现有文件**：直接修改 `knowledge_base/` 目录下的txt文件
2. **添加新内容**：在文件末尾添加新的知识段落（用空行分隔）
3. **替换内容**：用您自己的专业知识库替换示例内容

### 3. 添加新角色的知识库

如果需要为新角色添加知识库：

1. 在 `knowledge_base/` 目录下创建新的txt文件，例如 `new_role.txt`
2. 编辑 `metagpt/rag/simple_rag.py` 文件
3. 在 `ROLE_KNOWLEDGE_MAP` 字典中添加映射：

```python
ROLE_KNOWLEDGE_MAP = {
    # ... 现有映射 ...
    "NewRole": "new_role.txt",  # 添加新角色映射
}
```

### 4. 禁用RAG功能

如果某个角色不需要RAG功能，可以在创建角色时禁用：

```python
from metagpt.roles import ProductManager

# 禁用RAG
pm = ProductManager(enable_rag=False)
```

## 知识库文件格式

### 纯文本格式（推荐）

使用 `.txt` 文件，用空行分隔不同的知识段落：

```
# 标题

这是第一段知识内容。
可以包含多行。

这是第二段知识内容。
用空行分隔。
```

### JSON格式

使用 `.json` 文件：

```json
{
  "documents": [
    {"content": "第一段知识内容"},
    {"content": "第二段知识内容"}
  ]
}
```

## 工作原理

1. **初始化**：角色创建时，根据角色类型（profile）自动加载对应的知识库
2. **检索**：执行任务时，使用最近的对话历史作为查询，检索最相关的知识（top 2）
3. **注入**：将检索到的知识作为系统消息注入到角色的上下文中
4. **生成**：角色基于任务需求和知识库内容生成更专业的输出

## 检索算法

当前使用改进的关键词匹配算法：

- **完整匹配**：查询文本在文档中完整出现，得分 +20
- **英文词匹配**：查询词和文档词的交集，每个匹配词 +2 分
- **中文字符匹配**：中文字符级别匹配，每个字符 +1 分
- 返回得分最高的前2个文档

## 测试RAG功能

运行测试脚本验证RAG功能：

```bash
python test_rag.py
```

测试脚本会：
1. 测试知识库加载
2. 测试各角色的RAG初始化
3. 测试检索质量

## 代码修改说明

### 新增文件

1. **`metagpt/rag/simple_rag.py`**：RAG核心实现
   - `SimpleRAG`：简单的RAG检索器
   - `RoleRAGManager`：角色RAG管理器

2. **`metagpt/rag/__init__.py`**：RAG模块导出

3. **`knowledge_base/`**：知识库目录及示例文件

### 修改文件

1. **`metagpt/roles/role.py`**：角色基类
   - 添加RAG相关属性：`rag`、`enable_rag`
   - 添加RAG初始化方法：`_init_rag()`
   - 添加RAG检索方法：`_get_rag_context()`
   - 修改 `_act()` 方法：在执行动作前注入RAG上下文

## 性能考虑

- **内存占用**：每个角色的知识库在初始化时加载到内存
- **检索速度**：使用简单的关键词匹配，速度很快
- **可扩展性**：如需更强大的检索能力，可替换为向量数据库（Faiss、Chroma等）

## 注意事项

1. **编码格式**：知识库文件必须使用 UTF-8 编码
2. **文件大小**：建议单个知识库文件不超过1MB
3. **内容质量**：知识库内容应该准确、简洁、实用
4. **定期更新**：定期更新知识库以保持内容的时效性

## 扩展建议

如果需要更强大的RAG功能，可以考虑：

1. **向量检索**：使用Embedding模型和向量数据库
2. **多语言支持**：添加中文分词库（jieba）
3. **知识图谱**：构建领域知识图谱
4. **动态更新**：支持知识库的在线更新
5. **版本管理**：为知识库添加版本控制

## 故障排查

### 问题1：知识库未加载

**现象**：日志显示 "knowledge base not found"

**解决**：
- 检查 `knowledge_base/` 目录是否存在
- 检查对应角色的知识库文件是否存在
- 检查文件名是否与 `ROLE_KNOWLEDGE_MAP` 中的配置一致

### 问题2：检索不到相关内容

**现象**：RAG检索返回空结果

**解决**：
- 检查查询关键词是否在知识库中存在
- 尝试使用更具体的查询词
- 检查知识库内容是否为空

### 问题3：角色不使用RAG

**现象**：角色执行任务但没有使用知识库

**解决**：
- 检查 `enable_rag` 是否为 True
- 检查角色的 profile 是否在 `ROLE_KNOWLEDGE_MAP` 中
- 查看日志确认RAG是否初始化成功

## 联系与反馈

如有问题或建议，请查看：
- `knowledge_base/README.md`：知识库详细说明
- `metagpt/rag/simple_rag.py`：RAG实现代码
- `test_rag.py`：RAG测试脚本

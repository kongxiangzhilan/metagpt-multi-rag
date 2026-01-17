
# MetaGPT: Human-KB One-to-One Multi-Agent Framework

<p align="center">
<a href=""><img src="docs/resources/MetaGPT-new-log.png" alt="MetaGPT logo: Enable GPT to work in a software company, collaborating to tackle more complex tasks." width="150px"></a>
</p>

<p align="center">
<b>🚀 Revolutionary Multi-Agent Architecture with Expert Knowledge Binding</b>
</p>

<p align="center">
<a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
<a href="https://discord.gg/DYn29wFk9z"><img src="https://img.shields.io/badge/Join-Discord-gGnrXvVz7a?logo=discord" alt="Discord Follow"></a>
<a href="https://twitter.com/MetaGPT_"><img src="https://img.shields.io/twitter/follow/MetaGPT?style=social" alt="Twitter Follow"></a>
</p>

## 🎯 What's New: Human-KB One-to-One Architecture

**Problem Solved**: Traditional Multi-Agent Systems suffer from **Thin Data In → Thick Bias Out** - low-quality initial inputs lead to cascading errors through multi-hop reasoning.

**Our Solution**: A revolutionary architecture featuring:

### 🤖 High-Bandwidth Initialization (Human-Machine Meeting)
- Replace simple prompts with **deep conversational requirement gathering**
- Multi-round Q&A to build **high-density context**
- Comprehensive project understanding before execution

### 🧠 Personalized Knowledge Binding
- Each agent binds **one-to-one with expert knowledge bases**
- Access to **real expert experience**, **failure cases**, and **best practices**
- Domain-specific knowledge for professional-grade outputs

### ⚡ Conflict Resolution
- **Automatic detection** of plans conflicting with historical failures
- **Proactive prevention** of repeated mistakes
- **Smart recommendations** based on expert insights

## 📊 Performance Improvements (Ablation Study Results)

| Configuration | Quality Score | Error Reduction | Key Benefits |
|---------------|---------------|-----------------|--------------|
| **Full System** | **0.843** | **87%** | Complete architecture |
| Expert Knowledge Only | 0.638 | 17% | Best practices & failure prevention |
| Conflict Resolution Only | 0.537 | 59% | Error prevention |
| Human-Machine Meeting Only | 0.520 | 38% | Better requirements |
| Baseline | 0.451 | 0% | Traditional approach |

**🚀 Overall Improvement: 87% quality increase, 87% error reduction**

## 🚀 Quick Start

### Installation
```bash
pip install --upgrade metagpt
```

### Basic Usage
```python
from metagpt.software_company import generate_repo

# Traditional approach
repo = generate_repo("Create a 2048 game")

# Or use the enhanced Human-Machine Meeting approach
from metagpt.human_machine_meeting import HumanMachineMeeting

meeting = HumanMachineMeeting()
response = meeting.start_meeting("Create a 2048 game with advanced features")
# Follow the interactive conversation for high-quality requirements
```

### Interactive Meeting Mode
```bash
python interactive_meeting.py
```

## 🧪 Run Experiments

### Test the Architecture
```bash
# Test individual components
python test_human_machine_meeting.py
python test_expert_knowledge_binding.py

# Test full integration
python test_simplified_integration.py

# Run ablation study
python ablation_study.py
```

## 📁 Knowledge Base Setup

Place your expert knowledge files in `knowledge_base/`:
```
knowledge_base/
├── product_manager.txt    # Product management expertise
├── architect.txt          # System architecture knowledge  
├── engineer.txt          # Development best practices
├── qa_engineer.txt       # Testing methodologies
└── data_analyst.txt      # Data analysis techniques
```

## 🏗️ Architecture Components

### 1. Human-Machine Meeting (`metagpt/human_machine_meeting.py`)
- **Multi-phase conversation** system
- **Context extraction** and validation
- **High-density requirement** generation

### 2. Expert Knowledge Binding (`metagpt/expert_knowledge_binding.py`)
- **One-to-one expert-agent** binding
- **Success/failure case** management
- **Knowledge effectiveness** tracking

### 3. Enhanced Roles (`metagpt/enhanced_role.py`)
- **Expert-augmented** decision making
- **Conflict detection** and resolution
- **Knowledge-driven** task execution

## 📈 Key Features

- **87% Quality Improvement** over baseline systems
- **87% Error Reduction** through expert knowledge
- **Proactive Conflict Detection** prevents repeated failures
- **Personalized Expert Binding** for each role
- **Interactive Requirement Gathering** for better context
- **Knowledge Effectiveness Tracking** for continuous improvement

## 🔧 Configuration

Create `~/.metagpt/config2.yaml`:
```yaml
llm:
  api_type: "openai"
  model: "gpt-4-turbo"
  base_url: "https://api.openai.com/v1"
  api_key: "YOUR_API_KEY"
```

## 📚 Documentation

- **Architecture Guide**: See implementation files for detailed documentation
- **Ablation Study**: `ablation_study_report.txt` for performance analysis
- **Integration Tests**: Multiple test files demonstrate functionality
- **Knowledge Base**: `knowledge_base/README.md` for setup instructions

## 🤝 Contributing

We welcome contributions to improve the Human-KB One-to-One architecture:

1. **Expert Knowledge**: Add domain-specific knowledge bases
2. **Conflict Resolution**: Enhance failure case detection
3. **Meeting Flows**: Improve conversation patterns
4. **Performance**: Optimize knowledge retrieval

## 📄 Citation

```bibtex
@inproceedings{hong2024metagpt,
      title={Meta{GPT}: Meta Programming for A Multi-Agent Collaborative Framework},
      author={Sirui Hong and Mingchen Zhuge and Jonathan Chen and Xiawu Zheng and Yuheng Cheng and Jinlin Wang and Ceyao Zhang and Zili Wang and Steven Ka Shing Yau and Zijuan Lin and Liyang Zhou and Chenyu Ran and Lingfeng Xiao and Chenglin Wu and J{\"u}rgen Schmidhuber},
      booktitle={The Twelfth International Conference on Learning Representations},
      year={2024},
      url={https://openreview.net/forum?id=VtmBAGCN7o}
}
```

---

**🎯 Transform your multi-agent systems from error-prone to expert-level with Human-KB One-to-One architecture!**

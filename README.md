# LLM Chunker

一个基于大语言模型的智能文档分块工具，专门用于将Markdown文档进行语义化的智能分块处理。

## ✨ 特性

- 🤖 **AI驱动分块**: 使用DeepSeek等大语言模型进行语义分析，确保相关内容被分在同一块
- 📝 **Markdown支持**: 原生支持Markdown格式文档处理
- 🔢 **智能ID分配**: 自动为文档中的每个句子分配唯一ID，便于追踪和管理
- 🎯 **自定义分块规则**: 支持自定义分块指令，满足不同场景需求
- 🌐 **中英文支持**: 智能识别中英文内容，采用相应的句子分割策略
- 📊 **详细统计**: 提供分块结果的详细统计信息

## 🚀 快速开始

### 安装

使用 `uv` 安装依赖：

```bash
# 克隆项目
git clone https://github.com/yourusername/llmchunk.git
cd llmchunk

# 安装依赖
uv sync
```

### 环境配置

1. 创建 `.env` 文件：

```bash
# DeepSeek API 密钥（必需）
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# 可选：指定模型（默认为 deepseek-chat）
# DEEPSEEK_MODEL=deepseek-chat
```

2. 获取 DeepSeek API 密钥：
   - 访问 [DeepSeek 官网](https://www.deepseek.com/)
   - 注册账号并登录
   - 在控制台中创建 API 密钥

### 基本使用

```python
from llm_chunker import LLMChunker

# 初始化分块器
chunker = LLMChunker()

# 从文件读取Markdown并进行分块
chunks = chunker.chunk_document_from_file("your_document.md")

# 打印结果
chunker.print_chunks(chunks)

# 保存到文件
chunker.save_chunks_to_file(chunks, "output_chunks.txt")
```

### 自定义分块规则

```python
# 自定义分块指令
custom_instruction = """
拆分规则:
1. 将内容相近的内容放到一起
2. 如果有可能,将最近的目录和内容放到一起,如果太文本太长了,就放弃这个规则
3. 每个chunk大于500字,小于800字
4. 保持语义连贯性
"""

chunks = chunker.chunk_document_from_file("test.md", custom_instruction)
```

## 📖 工作原理

LLM Chunker 采用三步分块流程：

### 步骤1: ID分配
- 解析Markdown文档，提取段落
- 为每个句子分配唯一ID
- 生成带ID标记的文档

### 步骤2: AI语义分块
- 将带ID的文档发送给大语言模型
- 模型根据语义相似性进行智能分块
- 返回分块结果（chunk ID + 句子ID列表）

### 步骤3: 重构输出
- 解析AI返回的分块信息
- 重构为最终的chunk结构
- 生成可读的分块结果

## 🛠️ 开发

### 运行测试

```bash
# 运行所有测试
uv run pytest

# 运行特定测试
uv run pytest test_llm_chunker.py

# 生成测试覆盖率报告
uv run pytest --cov=llm_chunker
```

### 项目结构

```
llmchunk/
├── llm_chunker.py          # 核心分块器实现
├── usage_example.py        # 使用示例
├── env_config.md          # 环境配置说明
├── pyproject.toml         # 项目配置
├── pytest.ini            # 测试配置
└── README.md             # 项目说明
```

## 📋 API 参考

### LLMChunker 类

#### 初始化
```python
LLMChunker(api_key: str = None, model: str = "deepseek-chat")
```

#### 主要方法

- `chunk_document(md_content: str, chunking_instruction: str = None) -> List[Chunk]`
  - 对Markdown内容进行分块处理

- `chunk_document_from_file(file_path: str, chunking_instruction: str = None) -> List[Chunk]`
  - 从文件读取Markdown并进行分块

- `save_chunks_to_file(chunks: List[Chunk], output_file: str)`
  - 将分块结果保存到文件

- `print_chunks(chunks: List[Chunk])`
  - 在控制台打印分块结果

### 数据结构

#### Sentence
```python
@dataclass
class Sentence:
    id: int              # 句子ID
    text: str           # 带ID标记的文本
    original_text: str   # 原始文本
```

#### Chunk
```python
@dataclass
class Chunk:
    chunk_id: int           # 分块ID
    sentence_ids: List[int] # 包含的句子ID列表
    sentences: List[str]    # 句子内容列表
```

## 🔧 配置选项

### 支持的模型
- `deepseek-chat` (默认)
- `deepseek-reasoner`

### 环境变量
- `DEEPSEEK_API_KEY`: DeepSeek API密钥（必需）
- `DEEPSEEK_MODEL`: 指定使用的模型（可选）

## 📄 许可证

本项目采用 MIT 许可证。详情请参阅 [LICENSE](LICENSE) 文件。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📞 支持

如果您遇到问题或有任何建议，请：

1. 查看 [Issues](https://github.com/yourusername/llmchunk/issues) 页面
2. 创建新的 Issue 描述您的问题
3. 提供详细的错误信息和复现步骤

## 🙏 致谢

- [DeepSeek](https://www.deepseek.com/) - 提供强大的大语言模型API
- [NLTK](https://www.nltk.org/) - 自然语言处理工具包
- [Markdown](https://python-markdown.github.io/) - Markdown解析库

---

⭐ 如果这个项目对您有帮助，请给它一个星标！
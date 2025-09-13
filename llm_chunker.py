"""
基于模型的文档分块工具
实现三个步骤：
1. 解析文档并为每个句子分配ID
2. 使用LLM进行语义分块
3. 根据LLM响应重构chunks
"""

import re
import os
from typing import List, Tuple
from dataclasses import dataclass
import nltk
import markdown
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

@dataclass
class Sentence:
    """句子数据结构"""
    id: int
    text: str
    original_text: str

@dataclass
class Chunk:
    """分块数据结构"""
    chunk_id: int
    sentence_ids: List[int]
    sentences: List[str]

class LLMChunker:
    """基于LLM的文档分块器"""
    
    def __init__(self, api_key: str = None, model: str = "deepseek-chat"):
        """
        初始化分块器
        
        Args:
            api_key: OpenAI API密钥，如果为None则从环境变量获取
            model: 使用的模型名称
        """
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        if not self.api_key:
            raise ValueError("请设置DEEPSEEK_API_KEY环境变量或传入api_key参数")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.deepseek.com"
        )
        self.model = model
        
        # 下载NLTK数据
        self._download_nltk_data()
    
    def _download_nltk_data(self):
        """下载必要的NLTK数据"""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
    
    def parse_markdown(self, md_content: str) -> List[str]:
        """
        解析Markdown文档，提取段落
        
        Args:
            md_content: Markdown内容
            
        Returns:
            段落列表
        """
        # 将Markdown转换为HTML
        # html = markdown.markdown(md_content)
        
        # 移除HTML标签，保留纯文本
        # clean_text = re.sub(r'<[^>]+>', '', html)
        
        # 按段落分割
        paragraphs = [p.strip() for p in md_content.split('\n\n') if p.strip()]
        
        return paragraphs
    
    def split_into_sentences(self, text: str) -> List[str]:
        """
        将文本分割为句子
        
        Args:
            text: 输入文本
            
        Returns:
            句子列表
        """
        # 对于中文文本，使用正则表达式进行句子分割
        # 中文句子结束标点：。！？；… 
        chinese_sentence_endings = r'[。！？；…]+'
        
        # 检查是否包含中文字符
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', text))
        
        if has_chinese:
            # 使用中文句子分割
            sentences = re.split(chinese_sentence_endings, text)
        else:
            # 使用NLTK进行英文句子分割
            sentences = nltk.sent_tokenize(text)
        
        # 清理句子
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence:
                cleaned_sentences.append(sentence)
        
        return cleaned_sentences
    
    def step1_assign_ids(self, md_content: str) -> List[Sentence]:
        """
        步骤1：为每个句子分配ID，在每个换行符之后的下一行开始之前添加标号
        
        Args:
            md_content: Markdown文档内容
            
        Returns:
            带ID的句子列表
        """
        # 解析Markdown获取段落
        paragraphs = self.parse_markdown(md_content)
        
        sentences = []
        sentence_id = 1
        
        for paragraph in paragraphs:
            # 将段落按换行符分割
            lines = paragraph.split('\n')
            
            for line in lines:
                line = line.strip()
                if line:  # 只处理非空行
                    # 将每行分割为句子
                    # line_sentences = self.split_into_sentences(line)
                    
                    # for sentence_text in line_sentences:
                    sentence = Sentence(
                        id=sentence_id,
                        text=f"<{sentence_id}> {line}",
                        original_text=line
                    )
                    sentences.append(sentence)
                    sentence_id += 1
        
        return sentences
    
    def step2_llm_chunking(self, sentences: List[Sentence], chunking_instruction: str = None) -> str:
        """
        步骤2：使用LLM进行语义分块
        
        Args:
            sentences: 带ID的句子列表
            chunking_instruction: 分块指令
            
        Returns:
            LLM的响应
        """
        # 构建带ID的文档
        numbered_document = "\n".join([sentence.text for sentence in sentences])
        
        # 保存带ID的文档到md_marked.md文件
        with open("md_marked.md", "w", encoding="utf-8") as f:
            f.write(numbered_document)
        
        # 默认分块指令
        if not chunking_instruction:
            chunking_instruction = "请将语义相似的内容保持在一起，创建合理的分块"
        
        # 构建提示词
        prompt = f"""
你是一个专业的文档分块助手。我已经为文档中的每个句子分配了ID号。

文档内容：
{numbered_document}

分块要求：
{chunking_instruction}

请分析文档内容，将语义相关的句子分组到同一个chunk中。你只需要输出chunk的ID号，格式如下：

chunk 1: 1,2,3
chunk 2: 4,5,6,7,8,9
chunk 3: 10,11,12,13

请确保：
1. 每个句子ID只出现在一个chunk中
2. 所有句子ID都被包含
3. 语义相关的内容被分在同一组
4. 分块大小合理（不要太大也不要太小）

请直接输出分块结果：
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            raise Exception(f"LLM调用失败: {str(e)}")
    
    def parse_llm_response(self, llm_response: str) -> List[Tuple[int, List[int]]]:
        """
        解析LLM响应，提取chunk信息
        
        Args:
            llm_response: LLM的响应文本
            
        Returns:
            (chunk_id, sentence_ids)的列表
        """
        chunks = []
        
        # 使用正则表达式匹配chunk格式
        pattern = r'chunk\s+(\d+):\s*([0-9,\s]+)'
        matches = re.findall(pattern, llm_response, re.IGNORECASE)
        
        for chunk_id_str, sentence_ids_str in matches:
            chunk_id = int(chunk_id_str)
            
            # 解析句子ID
            sentence_ids = []
            for id_str in sentence_ids_str.split(','):
                id_str = id_str.strip()
                if id_str.isdigit():
                    sentence_ids.append(int(id_str))
            
            chunks.append((chunk_id, sentence_ids))
        
        return chunks
    
    def step3_reconstruct_chunks(self, sentences: List[Sentence], llm_chunks: List[Tuple[int, List[int]]]) -> List[Chunk]:
        """
        步骤3：根据LLM响应重构chunks
        
        Args:
            sentences: 原始句子列表
            llm_chunks: LLM返回的chunk信息
            
        Returns:
            重构的chunk列表
        """
        # 创建句子ID到句子的映射
        sentence_map = {sentence.id: sentence for sentence in sentences}
        
        chunks = []
        
        for chunk_id, sentence_ids in llm_chunks:
            chunk_sentences = []
            
            for sentence_id in sentence_ids:
                if sentence_id in sentence_map:
                    chunk_sentences.append(sentence_map[sentence_id].original_text)
                else:
                    print(f"警告: 句子ID {sentence_id} 不存在")
            
            if chunk_sentences:
                chunk = Chunk(
                    chunk_id=chunk_id,
                    sentence_ids=sentence_ids,
                    sentences=chunk_sentences
                )
                chunks.append(chunk)
        
        return chunks
    
    def read_markdown_file(self, file_path: str) -> str:
        """
        从文件读取Markdown内容
        
        Args:
            file_path: Markdown文件路径
            
        Returns:
            Markdown文档内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"文件 {file_path} 不存在")
        except Exception as e:
            raise Exception(f"读取文件失败: {str(e)}")
    
    def chunk_document(self, md_content: str, chunking_instruction: str = None) -> List[Chunk]:
        """
        完整的文档分块流程
        
        Args:
            md_content: Markdown文档内容
            chunking_instruction: 分块指令
            
        Returns:
            分块结果列表
        """
        print("步骤1: 为段落分配ID...")
        sentences = self.step1_assign_ids(md_content)
        print(f"共找到 {len(sentences)} 个句子")
        
        print("步骤2: 使用LLM进行语义分块...")
        llm_response = self.step2_llm_chunking(sentences, chunking_instruction)
        print("LLM响应:")
        print(llm_response)
        
        print("步骤3: 重构chunks...")
        llm_chunks = self.parse_llm_response(llm_response)
        chunks = self.step3_reconstruct_chunks(sentences, llm_chunks)
        
        print(f"成功创建 {len(chunks)} 个chunks")
        return chunks
    
    def chunk_document_from_file(self, file_path: str, chunking_instruction: str = None) -> List[Chunk]:
        """
        从文件读取Markdown并进行分块
        
        Args:
            file_path: Markdown文件路径
            chunking_instruction: 分块指令
            
        Returns:
            分块结果列表
        """
        print(f"从文件读取Markdown内容: {file_path}")
        md_content = self.read_markdown_file(file_path)
        return self.chunk_document(md_content, chunking_instruction)
    
    def save_chunks_to_file(self, chunks: List[Chunk], output_file: str):
        """
        将chunks保存到文件
        
        Args:
            chunks: chunk列表
            output_file: 输出文件路径
        """
        with open(output_file, 'w', encoding='utf-8') as f:
            for chunk in chunks:
                f.write(f"=== Chunk {chunk.chunk_id} ===\n")
                f.write(f"句子ID: {', '.join(map(str, chunk.sentence_ids))}\n")
                f.write("内容:\n")
                for sentence in chunk.sentences:
                    f.write(f"{sentence}\n")
                f.write("\n")
    
    def print_chunks(self, chunks: List[Chunk]):
        """
        打印chunks到控制台
        
        Args:
            chunks: chunk列表
        """
        for chunk in chunks:
            print(f"=== Chunk {chunk.chunk_id} ===")
            print(f"句子ID: {', '.join(map(str, chunk.sentence_ids))}")
            print("内容:")
            for sentence in chunk.sentences:
                print(f"  {sentence}")
            print()


def main():
    """主函数示例"""
    try:
        # 初始化分块器
        chunker = LLMChunker()
        
        # 从test.md文件读取Markdown内容并进行分块
        chunks = chunker.chunk_document_from_file("test.md")
        
        # 打印结果
        chunker.print_chunks(chunks)
        
        # 保存到文件
        chunker.save_chunks_to_file(chunks, "chunks_output.txt")
        print("结果已保存到 chunks_output.txt")
        
    except Exception as e:
        print(f"错误: {str(e)}")


if __name__ == "__main__":
    main()

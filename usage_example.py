"""
LLM Chunker 使用示例
"""

from llm_chunker import LLMChunker

def example_usage():
    """使用示例"""
    
    try:
        # 初始化分块器
        chunker = LLMChunker()
        
        # 自定义分块指令
        custom_instruction = """
拆分规则:
1. 将内容相近的内容放到一起
2. 如果有可能,将最近的目录和内容放到一起,如果太文本太长了,就放弃这个规则
3. 每个chunk大于500字,小于800字.
4. 保持语义连贯性
        """
        
        # 从test.md文件读取Markdown内容并进行分块
        print("开始文档分块...")
        chunks = chunker.chunk_document_from_file("test.md", custom_instruction)
        
        # 显示结果
        print("\n分块结果:")
        chunker.print_chunks(chunks)
        
        # 保存到文件
        chunker.save_chunks_to_file(chunks, "ai_document_chunks.txt")
        print("\n结果已保存到 ai_document_chunks.txt")
        
        # 显示统计信息
        print("\n统计信息:")
        print(f"总chunk数: {len(chunks)}")
        total_sentences = sum(len(chunk.sentences) for chunk in chunks)
        print(f"总句子数: {total_sentences}")
        avg_chunk_size = total_sentences / len(chunks) if chunks else 0
        print(f"平均chunk大小: {avg_chunk_size:.1f} 句子")
        
    except Exception as e:
        print(f"错误: {str(e)}")
        print("请确保已设置DEEPSEEK_API_KEY环境变量")

if __name__ == "__main__":
    example_usage()

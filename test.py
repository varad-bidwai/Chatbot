# --- test_docstring_gen.py ---
from modules.docstring_generator import DocstringGenerator
from utils.gemini_wrapper import GeminiLLM
import os

sample_code = '''
def add(a, b):
    return a + b
'''

if __name__ == "__main__":
    api_key = os.getenv("GEMINI_API_KEY")
    llm = GeminiLLM(api_key=api_key)
    generator = DocstringGenerator(llm)
    output = generator.add_docstrings_to_code(sample_code)
    print("Modified Code:\n")
    print(output)

from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
llm = OllamaLLM(model = "llama3.2:3b")

prompt = ChatPromptTemplate.from_template(
    "Answer this question concisely: {question}"
)

chain = prompt | llm
response = chain.invoke({"question": "What is the capital of France?"})
print(response)
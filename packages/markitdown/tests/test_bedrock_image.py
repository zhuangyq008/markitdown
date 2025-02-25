from markitdown import MarkItDown
import boto3
import os


client = boto3.client('bedrock-runtime')
md = MarkItDown(llm_client=client, llm_model="amazon.nova-lite-v1:0")
result = md.convert("2412.21023v2.pdf")
# print(result.text_content)
# save the result content to markdown file
with open("2412.21023v2.pdf.md", "w") as f:
    f.write(result.text_content)

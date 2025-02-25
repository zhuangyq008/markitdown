# MarkItDown

> [!IMPORTANT]
> MarkItDown is a Python package and command-line utility for converting various files to Markdown (e.g., for indexing, text analysis, etc). 
>
> For more information, and full documentation, see the project [README.md](https://github.com/microsoft/markitdown) on GitHub.

## Installation

From PyPI:

```bash
pip install markitdown
```

From source:

```bash
git clone git@github.com:microsoft/markitdown.git
cd markitdown
pip install -e packages/markitdown
```

## Usage

### Command-Line

```bash
markitdown path-to-file.pdf > document.md
```

### Python API

```python
from markitdown import MarkItDown

md = MarkItDown()
result = md.convert("test.xlsx")
print(result.text_content)
```

## Amazon Bedrock Support

MarkItDown now supports image analysis and description generation using Amazon Bedrock's multimodal capabilities.

### Configuration

1. Set up AWS credentials using one of these methods:
   - Environment variables:
     ```bash
     export AWS_ACCESS_KEY_ID=your_access_key
     export AWS_SECRET_ACCESS_KEY=your_secret_key
     export AWS_REGION=your_region  # e.g., us-east-1
     ```
   - AWS credentials file (`~/.aws/credentials`):
     ```ini
     [default]
     aws_access_key_id = your_access_key
     aws_secret_access_key = your_secret_key
     region = your_region
     ```

2. Required IAM permissions:
   ```json
   {
       "Version": "2012-10-17",
       "Statement": [
           {
               "Effect": "Allow",
               "Action": [
                   "bedrock:InvokeModel"
               ],
               "Resource": [
                   "arn:aws:bedrock:*:*:model/anthropic.claude-3-sonnet-20240229-v1:0"
               ]
           }
       ]
   }
   ```

### Usage with Bedrock

Command-line:
```bash
markitdown convert image.jpg --llm-provider bedrock
```

Python API:
```python
from markitdown import MarkItDown

md = MarkItDown(llm_provider="bedrock")
result = md.convert("image.jpg")
print(result.text_content)
```

## PDF Multimodal Processing

MarkItDown now supports extracting and analyzing images from PDF files, generating rich markdown output that includes both text and image descriptions.

### Features

- Automatic image extraction from PDF files
- Image content analysis using Amazon Bedrock
- Markdown generation with embedded image descriptions
- Support for technical diagrams and figures

### Usage Examples

Command-line with custom options:
```bash
# Basic PDF conversion with image processing
markitdown convert input.pdf --output document.md

# Advanced options
markitdown convert input.pdf \
  --output-dir ./output \
  --save-images \
  --llm-provider bedrock \
  --llm-prompt "Analyze technical diagrams and provide detailed descriptions"
```

Python API with custom configuration:
```python
from markitdown import MarkItDown

md = MarkItDown(
    llm_provider="bedrock",
    save_images=True,
    output_dir="./output"
)
result = md.convert("document.pdf")
print(result.text_content)
```

### Output Format

The generated markdown will include image descriptions in the following format:

```markdown
## Section Title

Original PDF text content...

![Figure 1](images/page1_img1.png)
*Figure 1: A technical diagram showing the architecture of a distributed system. 
The diagram illustrates three main components: a front-end layer with load balancers, 
a middle application layer with multiple service instances, and a database layer 
with primary and replica nodes.*

Continuing text content...
```

### More Information

For more information, and full documentation, see the project [README.md](https://github.com/microsoft/markitdown) on GitHub.

## Trademarks

This project may contain trademarks or logos for projects, products, or services. Authorized use of Microsoft
trademarks or logos is subject to and must follow
[Microsoft's Trademark & Brand Guidelines](https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks/usage/general).
Use of Microsoft trademarks or logos in modified versions of this project must not cause confusion or imply Microsoft sponsorship.
Any use of third-party trademarks or logos are subject to those third-party's policies.

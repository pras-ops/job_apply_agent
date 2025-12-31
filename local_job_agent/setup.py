from setuptools import setup, find_packages

setup(
    name="local_job_agent",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "playwright>=1.40.0",
        "langchain-ollama>=0.1.0",
        "langchain-core>=0.2.0",
        "pydantic>=2.5.0",
        "python-dotenv>=1.0.0",
        "aiohttp>=3.9.0",
        "beautifulsoup4>=4.12.0",
        "PyPDF2>=3.0.1",
        "pdfplumber>=0.10.0",
        "sqlalchemy>=2.0.23",
        "requests>=2.31.0",
        "python-dateutil>=2.8.2",
        "typing-extensions>=4.8.0",
    ],
    python_requires=">=3.10",
)

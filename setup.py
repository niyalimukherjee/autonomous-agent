"""Setup script for the Autonomous Agent Framework."""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="autonomous-agent-framework",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A powerful framework for building autonomous AI agents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/autonomous-agent-framework",
    packages=find_packages(exclude=["tests", "examples", "docs"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "requests>=2.31.0",
        "pyyaml>=6.0.1",
        "python-dotenv>=1.0.0",
        "openai>=1.0.0",
        "chromadb>=0.4.18",
        "sentence-transformers>=2.2.2",
        "duckduckgo-search>=3.9.0",
        "wikipedia>=1.4.0",
        "beautifulsoup4>=4.12.0",
        "lxml>=4.9.0",
        "sympy>=1.12",
        "colorama>=0.4.6",
        "tqdm>=4.66.0",
        "rich>=13.7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "flake8>=6.1.0",
            "mypy>=1.7.0",
        ],
        "optional": [
            "anthropic>=0.7.0",
            "selenium>=4.15.0",
            "playwright>=1.40.0",
            "pandas>=2.1.0",
            "numpy>=1.24.0",
            "matplotlib>=3.8.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "agent=cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.yml", "*.md"],
    },
    zip_safe=False,
    keywords="ai agent autonomous llm planning reflection tools",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/autonomous-agent-framework/issues",
        "Source": "https://github.com/yourusername/autonomous-agent-framework",
        "Documentation": "https://github.com/yourusername/autonomous-agent-framework/wiki",
    },
)

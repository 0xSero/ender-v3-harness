"""Setup script for Ender 3 Agentic Harness."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ender-harness",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered control system for Creality Ender 3 3D printer",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ender-v3-harness",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pyserial>=3.5",
        "anthropic>=0.34.0",
        "openai>=1.0.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "rich>=13.0.0",
        "pydantic>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "ender-harness=ender_harness.main:main",
        ],
    },
)

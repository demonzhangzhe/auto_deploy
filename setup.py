# setup.py

from setuptools import setup, find_packages

setup(
    name="auto_deploy",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.110.0",
        "uvicorn[standard]>=0.29.0",
        "pydantic>=2.7.1",
        "requests>=2.31.0"
    ],
    author="allan",
    description="A custom deployment tool for project automation",
    python_requires=">=3.8",
)

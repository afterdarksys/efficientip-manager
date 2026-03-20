from setuptools import setup, find_packages

setup(
    name="efficientip-manager",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "click>=8.1.7",
        "pyyaml>=6.0.1",
        "pydantic>=2.5.0",
        "jsonschema>=4.20.0",
    ],
    entry_points={
        "console_scripts": [
            "eip-cli=efficientip_manager.main:cli",
        ],
    },
)

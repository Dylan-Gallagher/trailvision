from setuptools import setup, find_packages

setup(
    name="mtb-timing",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "typer>=0.9.0",
        "openai-whisper>=20231117",
        "moviepy>=1.0.3",
    ],
    entry_points={
        "console_scripts": [
            "mtb-time=src.main:app",
        ],
    },
)

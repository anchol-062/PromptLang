# PromptLang
*A minimal pseudo-code language for AI-assisted programming and reasoning*

---

## Overview

**PromptLang** is an experimental pseudo-language designed to bridge natural language and traditional programming.  

It provides a compact set of constructs (10–15) for expressing agent workflows, tool calls, and reasoning steps that can be **transpiled** to Python + AutoGen / LangChain code.  

This project aims to make AI-assisted coding **structured, composable, and verifiable** — instead of raw prompts.

---

## Installation

```bash
git clone https://github.com/<yourusername>/prompt-lang.git
cd prompt-lang
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```
## Usage

```bash
python -m transpiler.main examples/hello_world.promptl
```
## Contributing

Contributions are welcome!
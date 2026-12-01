# PromptLang
*A minimal pseudo-code language for AI-assisted programming and reasoning*

---

## Overview

**PromptLang** is an experimental pseudo-language designed to bridge natural language and traditional programming.  

It provides a compact set of constructs (10–15) for expressing agent workflows, tool calls, and reasoning steps that can be **transpiled** to Python + AutoGen / LangChain code.  

This project aims to make AI-assisted coding **structured, composable, and verifiable** — instead of raw prompts.

---

## Installation

PromptLang needs Python 3.10 or newer. The only extra package is `pytest`, for running the tests.

```bash
git clone https://github.com/anchol-062/prompt-lang.git
cd prompt-lang
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install pytest
```

## Running a program

From the repo's top-level folder:

```bash
python -m transpiler.run examples/greet.promptl
```

Expected output:

```
[tool] greet called with word=Hello person=Maya
[tool] greet called with word=Hello person=Omar
```

## Language at a glance

```
// Comments start with two slashes.

var mode = "fast";          // declare a variable (required before use)
mode = "slow";              // update an existing variable

do "summarize" with file = "data.csv", length = 3;   // call a tool

if mode == "slow" and 3 >= 2 {
    do "wait";
} else {
    do "continue";
}

repeat 2 {
    do "retry";
}

func greet(name) {          // define a function
    do "greet" with person = name;
}
greet("Maya");              // call it
```

Rules worth knowing:

- Using a variable that was never declared with `var` is an error.
- Assigning to a name without declaring it first (`count = 5;`) is an error.
- Each function call gets its own private scope. Parameters and `var`s inside a function disappear when the call ends. Functions can read and update global variables, but never the local variables of whoever called them.
- Comparison operators: `==`, `!=`, `<`, `>`, `<=`, `>=`. Logic: `and`, `or`.

## Running the tests

```bash
python -m pytest
```

## Project layout

- `transpiler/tokenizer.py` splits source text into tokens.
- `transpiler/parser.py` turns tokens into an abstract syntax tree (AST).
- `transpiler/ast_nodes.py` defines the AST node types.
- `transpiler/interpreter.py` runs the AST (scopes, functions, tool calls).
- `transpiler/run.py` runs a `.promptl` file through the whole pipeline.
- `transpiler/main.py` is a placeholder for the future PromptLang to Python transpiler.
- `examples/` holds runnable programs; `examples/planned/` holds design sketches that do not run yet.

<!-- 
Old Phase 1 installation and usage (kept for reference)
## Installation

```bash
git clone <repository_url>
cd prompt-lang
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```
## Usage

```bash
python -m transpiler.main examples/hello_world.promptl
```
-->

## Credits

PromptLang was built in two phases:

- **Phase 1** (tokenizer, parser, interpreter core): Ahmed Rabbi
- **Phase 2** (strict variables, comparison operators, scopes, user-defined functions, the command-line runner, tests, and documentation): Tasmia Ahmed

This repository is a public copy of the project. The original work is licensed under the MIT License, Copyright (c) 2025 Ahmed Rabbi; see [LICENSE](LICENSE).
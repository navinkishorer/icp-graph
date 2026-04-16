# Contributing to icpgraph

Thanks for your interest in contributing! Here's how to help.

## Getting Started

### 1. Fork & Clone
```bash
git clone https://github.com/YOUR-USERNAME/icpgraph.git
cd icpgraph
```

### 2. Set Up Development Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install in development mode
pip install -e ".[all]"
```

### 3. Run Tests
```bash
# Install test dependencies
pip install pytest

# Run all tests
python -m pytest tests/ -v

# Run specific test
python -m pytest tests/test_extract.py -v
```

## Development Workflow

### Making Changes

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Keep commits focused and descriptive
   - Add tests for new functionality
   - Update docstrings and comments

3. **Test locally**
   ```bash
   python -m pytest tests/ -v
   ```

4. **Push and create a PR**
   ```bash
   git push origin feature/your-feature-name
   ```

### Code Style

- Follow PEP 8 conventions
- Use type hints where practical
- Write docstrings for public functions
- Keep lines under 100 characters where reasonable

## What We're Looking For

### 🐛 Bug Fixes
- Clear description of the bug
- Steps to reproduce
- Proposed fix
- Test case if applicable

### ✨ Features
- Fits the ICP scoring/graph philosophy
- Includes tests
- Updates documentation
- Works with existing node types or extends them clearly

### 📚 Documentation
- README improvements
- Docstring enhancements
- Cookbook examples
- Inline code comments

### 🧪 Tests
- Edge case coverage
- Integration tests
- Performance tests for large graphs

## Areas We Need Help With

- [ ] Language support (new tree-sitter bindings)
- [ ] Export formats (Neo4j, GraphQL, etc.)
- [ ] Performance optimizations
- [ ] Documentation improvements
- [ ] Example workflows and use cases

## Code Organization

```
icpgraph/
├── detect.py        # File type detection and scanning
├── extract.py       # Data extraction (AST, LLM, CSV)
├── build.py         # Graph construction
├── cluster.py       # Community detection
├── score.py         # ICP scoring
├── export.py        # Output formats (HTML, JSON, Cypher)
├── analyze.py       # Graph analysis (god nodes, surprises)
├── report.py        # Report generation
├── serve.py         # MCP server
├── watch.py         # File watching and auto-rebuild
└── ...

tests/
├── test_detect.py
├── test_extract.py
├── test_build.py
├── test_cluster.py
└── ...
```

## Pull Request Process

1. **Update CHANGELOG.md** with your changes
2. **Add tests** for new code (aim for >80% coverage)
3. **Update README.md** if adding user-facing features
4. **Keep PR focused** - one feature per PR if possible
5. **Write clear commit messages** - describe the "why" not just the "what"

## Reporting Issues

### Bug Reports
Include:
- Python version and OS
- Exact error message and traceback
- Minimal reproducible example
- Expected vs actual behavior

### Feature Requests
Include:
- Use case / problem it solves
- Proposed API or interface
- Any alternative approaches considered

## Questions?

- Open an issue to discuss before making large changes
- Check existing issues/PRs to avoid duplicates
- Tag maintainers if you need guidance

## License

By contributing, you agree that your contributions will be licensed under the project's license.

---

**Thank you for making icpgraph better!** 🙏

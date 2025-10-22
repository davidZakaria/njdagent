# Contributing to AI Sales Agent

Thank you for your interest in contributing to the AI Sales Agent project! This document provides guidelines and instructions for contributing.

## 🎯 How to Contribute

### Reporting Bugs

1. **Check existing issues** - Search for similar issues first
2. **Create detailed report** - Include:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)
   - Error messages and stack traces
   - Screenshots if applicable

### Suggesting Features

1. **Check roadmap** - Review SYSTEM_OVERVIEW.md for planned features
2. **Create feature request** - Include:
   - Clear use case
   - Expected behavior
   - Why it's valuable
   - Possible implementation approach

### Submitting Code

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow code style guidelines
   - Add tests for new functionality
   - Update documentation

4. **Test your changes**
   ```bash
   pytest tests/
   ```

5. **Commit with clear messages**
   ```bash
   git commit -m "Add: brief description of feature"
   ```

6. **Push and create pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

## 📋 Code Style Guidelines

### Python Code Style

- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use docstrings for functions and classes

Example:
```python
def process_lead(lead_id: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Process a lead through the sales pipeline.
    
    Args:
        lead_id: Unique identifier for the lead
        options: Optional processing parameters
        
    Returns:
        Dictionary with processing results
        
    Raises:
        LeadNotFoundError: If lead doesn't exist
    """
    # Implementation
    pass
```

### Documentation

- Update README.md for major changes
- Add docstrings to new functions
- Update USAGE_GUIDE.md for new features
- Include inline comments for complex logic

### Testing

- Write unit tests for new features
- Maintain test coverage >80%
- Test edge cases
- Use meaningful test names

Example:
```python
def test_lead_qualification_high_score():
    """Test that high-quality leads are properly qualified"""
    lead = create_test_lead(score=85)
    result = qualifier.score_lead(lead.id)
    assert result['qualified'] == True
```

## 🏗️ Project Structure

When adding new features, follow this structure:

- **New tools** → `tools/your_tool.py`
- **New models** → `models/your_model.py`
- **New integrations** → `integrations/your_integration.py`
- **New workflows** → `pipeline/workflows.py`
- **Tests** → `tests/test_your_feature.py`

## 🔍 Areas for Contribution

### High Priority

- [ ] Additional CRM integrations
- [ ] Voice call integration
- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] Performance optimizations

### Medium Priority

- [ ] Additional email providers
- [ ] Social media integrations (Twitter, Facebook)
- [ ] Custom report generation
- [ ] Mobile app
- [ ] Webhook support

### Nice to Have

- [ ] Industry-specific templates
- [ ] Video call integration
- [ ] Advanced A/B testing
- [ ] Predictive lead scoring
- [ ] Competitor analysis tools

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_agent.py

# Run with coverage
pytest --cov=agent tests/

# Run with verbose output
pytest -v tests/
```

### Writing Tests

Create tests in the `tests/` directory:

```python
import pytest
from agent.core import SalesAgent
from models import Lead

@pytest.fixture
def sample_lead():
    return Lead(
        email="test@example.com",
        first_name="Test",
        last_name="User",
        company="Test Corp"
    )

def test_agent_processes_lead(sample_lead):
    agent = SalesAgent()
    result = agent.process_lead(sample_lead)
    assert result['success'] == True
```

## 📝 Commit Message Guidelines

Use clear, descriptive commit messages:

### Format

```
Type: Brief description

Detailed explanation if needed

Fixes #issue_number
```

### Types

- **Add:** New feature or functionality
- **Fix:** Bug fix
- **Update:** Improvements to existing features
- **Refactor:** Code restructuring without behavior change
- **Docs:** Documentation changes
- **Test:** Test additions or changes
- **Style:** Code style changes (formatting, etc.)

### Examples

```
Add: LinkedIn integration for lead research

Implements LinkedIn profile research using Proxycurl API.
Includes profile data extraction and enrichment.

Fixes #42
```

```
Fix: Email sending failure with attachments

Corrects MIME type handling for PDF attachments.
Adds validation for attachment size limits.

Fixes #56
```

## 🔄 Pull Request Process

1. **Update documentation** - Include relevant docs
2. **Add tests** - Ensure new code is tested
3. **Pass CI checks** - All tests must pass
4. **Get reviews** - Wait for maintainer review
5. **Address feedback** - Make requested changes
6. **Merge** - Maintainers will merge when ready

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe testing performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-reviewed code
- [ ] Commented complex code
- [ ] Updated documentation
- [ ] Added tests
- [ ] Tests pass locally
```

## 🤝 Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the community
- Show empathy

### Unacceptable Behavior

- Harassment or discrimination
- Trolling or insulting comments
- Public or private harassment
- Publishing others' private information
- Unethical or unprofessional conduct

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## 💬 Questions?

- Open a GitHub Discussion
- Tag maintainers in issues
- Join our community chat

## 🙏 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Recognized in project documentation

Thank you for contributing to AI Sales Agent! 🚀


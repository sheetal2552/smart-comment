# Contributing Guide

## Quick Start

```bash
# 1. Fork and clone
git clone <your-fork-url>
cd smart-comments-app

# 2. Setup
./start-local.sh

# 3. Make changes
# Edit code...

# 4. Test
cd backend && python -m pytest apps/blog/tests/ -v

# 5. Submit PR
git checkout -b feature/your-feature
git commit -m "Add feature"
git push origin feature/your-feature
```

## Code Style

**Backend:**
- Black for formatting
- Flake8 for linting
- Follow Django/DRF best practices

**Frontend:**
- ESLint + Prettier
- TypeScript strict mode
- TailwindCSS for styling

## Testing

- All new features must have tests
- Maintain 60%+ code coverage
- Run `pytest` before committing

## Pull Request Process

1. Update README if needed
2. Add tests for new features
3. Ensure all tests pass
4. Update CHANGELOG if applicable
5. Submit PR with clear description

Thank you for contributing! 🎉

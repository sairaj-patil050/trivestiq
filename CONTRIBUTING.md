# Contributing to TriVestIQ

First off, thank you for considering contributing to TriVestIQ! We welcome all contributions, from bug fixes and documentation updates to new features and predictive analytics improvements.

## 🤝 Code of Conduct

By participating in this project, you agree to abide by standard professional etiquette. Please be respectful and constructive in all communication.

## 🛠 Setup for Development

Please refer to the [README.md](README.md) for full system setup requirements and dependency installations.

### Python Backend Guidelines
- Keep code PEP 8 compliant.
- Ensure all functions in `prediction_service.py` contain updated docstrings explaining their arguments, returns, and logic.
- Avoid introducing any synchronous blocking operations inside endpoints; utilize Flask's native logging and utility handlers where applicable.
- Add test coverage in `test_api.py` for any new route endpoints.

### TypeScript / Next.js Frontend Guidelines
- Use React functional components with explicit TypeScript interfaces/types.
- Adhere strictly to the design system (Tailwind classes matching the dark theme layout).
- Verify code compiles cleanly with `npm run build` or `npx tsc --noEmit` before opening a pull request.
- Keep components modular and reusable inside `src/components`.

## 📦 Pull Request Process

1. Fork the repository and create a feature branch (`git checkout -b feature/amazing-feature`).
2. Make your modifications, verifying changes locally.
3. Commit your changes with clear, descriptive messages following conventional commit guidelines (e.g., `feat(ml): ...`, `fix(ui): ...`).
4. Push to the branch (`git push origin feature/amazing-feature`).
5. Open a Pull Request detailing the changes, testing conducted, and any implications.

## 🐛 Reporting Bugs

When reporting bugs, please include:
- A clear, concise description of the issue.
- Step-by-step instructions to reproduce the behavior.
- Expected vs. actual outcomes.
- Console error logs and system/browser specifications.

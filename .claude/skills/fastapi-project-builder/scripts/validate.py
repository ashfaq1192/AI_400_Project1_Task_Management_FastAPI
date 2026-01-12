#!/usr/bin/env python3
"""
FastAPI Project Structure Validator

This script validates that a FastAPI project has the recommended structure
and required files for production readiness.
"""

import os
import sys
from pathlib import Path
from typing import List, Tuple


class ProjectValidator:
    def __init__(self, project_path: str = "."):
        self.project_path = Path(project_path)
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.info: List[str] = []

    def validate_structure(self) -> bool:
        """Validate the basic project structure"""
        print("Validating FastAPI project structure...\n")

        # Required directories
        required_dirs = [
            "app",
            "app/models",
            "app/routes",
            "tests"
        ]

        # Required files
        required_files = [
            "app/__init__.py",
            "app/main.py",
            "requirements.txt"
        ]

        # Recommended files
        recommended_files = [
            "app/config.py",
            "app/database.py",
            ".env.example",
            "README.md",
            "pyproject.toml",
            ".gitignore"
        ]

        # Check required directories
        for directory in required_dirs:
            dir_path = self.project_path / directory
            if not dir_path.exists():
                self.errors.append(f"Missing required directory: {directory}")
            else:
                self.info.append(f"✓ Found directory: {directory}")

        # Check required files
        for file in required_files:
            file_path = self.project_path / file
            if not file_path.exists():
                self.errors.append(f"Missing required file: {file}")
            else:
                self.info.append(f"✓ Found required file: {file}")

        # Check recommended files
        for file in recommended_files:
            file_path = self.project_path / file
            if not file_path.exists():
                self.warnings.append(f"Missing recommended file: {file}")
            else:
                self.info.append(f"✓ Found recommended file: {file}")

        return len(self.errors) == 0

    def validate_main_file(self) -> bool:
        """Validate app/main.py contains FastAPI app"""
        main_file = self.project_path / "app" / "main.py"

        if not main_file.exists():
            return False

        try:
            content = main_file.read_text()

            # Check for FastAPI import
            if "from fastapi import FastAPI" not in content and "import fastapi" not in content:
                self.warnings.append("app/main.py should import FastAPI")

            # Check for app instantiation
            if "app = FastAPI(" not in content:
                self.warnings.append("app/main.py should instantiate FastAPI app")

            self.info.append("✓ app/main.py looks valid")
            return True

        except Exception as e:
            self.errors.append(f"Error reading app/main.py: {str(e)}")
            return False

    def validate_requirements(self) -> bool:
        """Validate requirements.txt has essential packages"""
        req_file = self.project_path / "requirements.txt"

        if not req_file.exists():
            return False

        try:
            content = req_file.read_text().lower()

            essential_packages = {
                "fastapi": "fastapi",
                "uvicorn": "uvicorn",
                "pydantic": "pydantic"
            }

            for package, name in essential_packages.items():
                if package not in content:
                    self.warnings.append(f"Missing essential package in requirements.txt: {name}")
                else:
                    self.info.append(f"✓ Found essential package: {name}")

            return True

        except Exception as e:
            self.errors.append(f"Error reading requirements.txt: {str(e)}")
            return False

    def check_security(self) -> None:
        """Check for common security issues"""
        # Check for .env file in git
        gitignore = self.project_path / ".gitignore"
        if gitignore.exists():
            content = gitignore.read_text()
            if ".env" not in content:
                self.warnings.append("Add .env to .gitignore to prevent committing secrets")
            else:
                self.info.append("✓ .env is in .gitignore")

        # Check if .env exists and warn
        env_file = self.project_path / ".env"
        if env_file.exists():
            self.warnings.append("Found .env file - ensure it's in .gitignore and not committed")

        # Check for .env.example
        env_example = self.project_path / ".env.example"
        if not env_example.exists():
            self.warnings.append("Create .env.example to document required environment variables")
        else:
            self.info.append("✓ Found .env.example")

    def check_tests(self) -> None:
        """Check test structure"""
        tests_dir = self.project_path / "tests"

        if not tests_dir.exists():
            self.warnings.append("No tests directory found")
            return

        test_files = list(tests_dir.glob("test_*.py"))
        if not test_files:
            self.warnings.append("No test files found in tests/ directory")
        else:
            self.info.append(f"✓ Found {len(test_files)} test file(s)")

    def print_report(self) -> None:
        """Print validation report"""
        print("\n" + "=" * 60)
        print("VALIDATION REPORT")
        print("=" * 60)

        if self.errors:
            print("\n❌ ERRORS:")
            for error in self.errors:
                print(f"  - {error}")

        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for warning in self.warnings:
                print(f"  - {warning}")

        if self.info and not self.errors:
            print("\nℹ️  INFO:")
            for info in self.info[:5]:  # Show first 5 info items
                print(f"  {info}")
            if len(self.info) > 5:
                print(f"  ... and {len(self.info) - 5} more checks passed")

        print("\n" + "=" * 60)

        if not self.errors and not self.warnings:
            print("✅ Project structure is valid!")
        elif not self.errors:
            print("✅ Project structure is valid with some warnings")
        else:
            print("❌ Project structure validation failed")

        print("=" * 60 + "\n")

    def run_all_checks(self) -> bool:
        """Run all validation checks"""
        self.validate_structure()
        self.validate_main_file()
        self.validate_requirements()
        self.check_security()
        self.check_tests()

        self.print_report()

        return len(self.errors) == 0


def main():
    """Main entry point"""
    project_path = sys.argv[1] if len(sys.argv) > 1 else "."

    print(f"Validating project at: {os.path.abspath(project_path)}\n")

    validator = ProjectValidator(project_path)
    is_valid = validator.run_all_checks()

    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()

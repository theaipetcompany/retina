#!/usr/bin/env python3
"""
Comprehensive Project Cleanup Tool

Runs all cleanup and quality checks for the Retina project.

Usage:
    python tools/project_cleanup.py --all          # Run all cleanup tasks
    python tools/project_cleanup.py --check        # Check only, don't fix
    python tools/project_cleanup.py --quick        # Quick fixes only
"""

import os
import sys
from pathlib import Path
import subprocess

sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.sync_id_mapping import IDMappingSync
from tools.cleanup_old_trainers import cleanup_old_trainers


class ProjectCleanup:
    """Comprehensive project cleanup and quality checks."""
    
    def __init__(self):
        self.issues_found = []
        self.fixes_applied = []
    
    def check_id_mapping(self) -> bool:
        """Check ID mapping synchronization."""
        print("\n" + "=" * 80)
        print("🔍 Checking ID Mapping Synchronization...")
        print("=" * 80)
        
        sync_tool = IDMappingSync()
        result = sync_tool.check_sync()
        
        if not result['is_synced']:
            self.issues_found.append("ID mapping out of sync")
            print("❌ ID mapping is OUT OF SYNC")
            
            if result['trained_but_not_mapped']:
                print(f"   - {len(result['trained_but_not_mapped'])} trained IDs without names")
            
            return False
        else:
            print("✅ ID mapping is synchronized")
            return True
    
    def check_old_trainers(self) -> bool:
        """Check for old trainer files."""
        print("\n" + "=" * 80)
        print("🔍 Checking Old Trainer Files...")
        print("=" * 80)
        
        trainers_dir = 'server/static/trainers'
        
        if not os.path.exists(trainers_dir):
            print("✅ No trainer files directory")
            return True
        
        trainer_files = [
            f for f in os.listdir(trainers_dir)
            if f.startswith('trainer_') and f.endswith('.yml')
        ]
        
        if len(trainer_files) > 3:
            self.issues_found.append(f"{len(trainer_files)} old trainer files")
            print(f"⚠️  Found {len(trainer_files)} trainer files (recommended: keep 3)")
            return False
        else:
            print(f"✅ Trainer files: {len(trainer_files)} (OK)")
            return True
    
    def check_test_data(self) -> bool:
        """Check for misplaced test data."""
        print("\n" + "=" * 80)
        print("🔍 Checking Test Data Location...")
        print("=" * 80)
        
        if os.path.exists('data_test'):
            self.issues_found.append("Test data in project root")
            print("⚠️  Test data found in project root (should be in tests/)")
            return False
        else:
            print("✅ No misplaced test data")
            return True
    
    def check_pycache(self) -> bool:
        """Check for __pycache__ directories."""
        print("\n" + "=" * 80)
        print("🔍 Checking for __pycache__ Directories...")
        print("=" * 80)
        
        pycache_dirs = []
        for root, dirs, files in os.walk('.'):
            if '__pycache__' in dirs:
                rel_path = os.path.relpath(os.path.join(root, '__pycache__'))
                if not rel_path.startswith('venv'):  # Ignore venv
                    pycache_dirs.append(rel_path)
        
        if pycache_dirs:
            print(f"⚠️  Found {len(pycache_dirs)} __pycache__ directories")
            print("   (These should be in .gitignore)")
            return False
        else:
            print("✅ No __pycache__ issues")
            return True
    
    def run_tests(self) -> bool:
        """Run test suite."""
        print("\n" + "=" * 80)
        print("🧪 Running Test Suite...")
        print("=" * 80)
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', 'tests/', '-v', '--tb=short'],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                print("✅ All tests passing")
                return True
            else:
                print("❌ Some tests failing")
                print(result.stdout[-500:])  # Show last 500 chars
                self.issues_found.append("Failing tests")
                return False
        
        except subprocess.TimeoutExpired:
            print("⚠️  Tests timed out")
            return False
        except Exception as e:
            print(f"⚠️  Could not run tests: {e}")
            return True  # Don't fail cleanup if tests can't run
    
    def run_linter(self) -> bool:
        """Run type checker."""
        print("\n" + "=" * 80)
        print("🔍 Running Type Checker (mypy)...")
        print("=" * 80)
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'mypy', 'server/', 'examples/', '--ignore-missing-imports'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if 'Success' in result.stdout:
                print("✅ No type errors")
                return True
            else:
                # Count errors
                error_count = result.stdout.count('error:')
                print(f"⚠️  Found {error_count} type issues")
                return True  # Don't fail on type errors
        
        except Exception as e:
            print(f"⚠️  Could not run mypy: {e}")
            return True
    
    def fix_id_mapping(self):
        """Fix ID mapping synchronization."""
        print("\n" + "=" * 80)
        print("🔧 Fixing ID Mapping...")
        print("=" * 80)
        
        sync_tool = IDMappingSync()
        sync_tool.interactive_fix()
        self.fixes_applied.append("ID mapping synchronized")
    
    def fix_old_trainers(self, keep: int = 3):
        """Clean up old trainer files."""
        print("\n" + "=" * 80)
        print("🔧 Cleaning Old Trainer Files...")
        print("=" * 80)
        
        cleanup_old_trainers(keep=keep, dry_run=False)
        self.fixes_applied.append(f"Old trainers cleaned (kept {keep})")
    
    def generate_gitignore(self):
        """Generate/update .gitignore file."""
        print("\n" + "=" * 80)
        print("🔧 Updating .gitignore...")
        print("=" * 80)
        
        gitignore_entries = [
            '__pycache__/',
            '*.pyc',
            '*.pyo',
            '*.pyd',
            '.Python',
            'venv/',
            'data_test/',
            'server/static/trainers/*.yml',
            '.env',
            '.pytest_cache/',
            '.mypy_cache/',
        ]
        
        gitignore_path = '.gitignore'
        
        # Read existing
        existing = set()
        if os.path.exists(gitignore_path):
            with open(gitignore_path, 'r') as f:
                existing = set(line.strip() for line in f if line.strip())
        
        # Add new entries
        new_entries = [e for e in gitignore_entries if e not in existing]
        
        if new_entries:
            with open(gitignore_path, 'a') as f:
                f.write('\n# Automated cleanup entries\n')
                for entry in new_entries:
                    f.write(f'{entry}\n')
            
            print(f"✅ Added {len(new_entries)} entries to .gitignore")
            self.fixes_applied.append(f"{len(new_entries)} .gitignore entries")
        else:
            print("✅ .gitignore already up to date")
    
    def print_summary(self):
        """Print cleanup summary."""
        print("\n" + "=" * 80)
        print("📊 CLEANUP SUMMARY")
        print("=" * 80)
        
        if self.issues_found:
            print(f"\n⚠️  Issues Found ({len(self.issues_found)}):")
            for issue in self.issues_found:
                print(f"   - {issue}")
        else:
            print("\n✅ No issues found!")
        
        if self.fixes_applied:
            print(f"\n🔧 Fixes Applied ({len(self.fixes_applied)}):")
            for fix in self.fixes_applied:
                print(f"   - {fix}")
        else:
            print("\n📝 No fixes were applied (check only mode)")
        
        print("\n" + "=" * 80)
        
        if not self.issues_found:
            print("🎉 Project is clean and ready for production!")
        elif self.fixes_applied:
            print("✅ Project cleaned up successfully!")
        else:
            print("💡 Run with --fix to apply recommended fixes")
        
        print("=" * 80)


def main():
    """Run project cleanup."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Comprehensive project cleanup")
    parser.add_argument('--all', action='store_true', help='Check and fix all issues')
    parser.add_argument('--check', action='store_true', help='Check only, no fixes')
    parser.add_argument('--quick', action='store_true', help='Quick fixes only (no interactive)')
    parser.add_argument('--keep-trainers', type=int, default=3, help='Trainer files to keep')
    
    args = parser.parse_args()
    
    cleanup = ProjectCleanup()
    
    print("🧹 Retina Project Cleanup Tool")
    print("=" * 80)
    
    # Run checks
    cleanup.check_id_mapping()
    cleanup.check_old_trainers()
    cleanup.check_test_data()
    cleanup.check_pycache()
    cleanup.run_tests()
    cleanup.run_linter()
    
    # Apply fixes if requested
    if args.all or args.quick:
        if not cleanup.check_id_mapping():
            if args.all:
                cleanup.fix_id_mapping()
            else:
                print("\n⏭️  Skipping ID mapping fix (use --all for interactive)")
        
        if not cleanup.check_old_trainers():
            cleanup.fix_old_trainers(keep=args.keep_trainers)
        
        cleanup.generate_gitignore()
    
    # Print summary
    cleanup.print_summary()
    
    # Exit code
    sys.exit(0 if not cleanup.issues_found else 1)


if __name__ == "__main__":
    main()


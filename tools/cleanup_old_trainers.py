#!/usr/bin/env python3
"""
Cleanup Old Trainer Files

Removes old trainer.yml files from static directory to prevent disk bloat.
Keeps only the most recent N files.

Usage:
    python tools/cleanup_old_trainers.py          # Keep last 3 (default)
    python tools/cleanup_old_trainers.py --keep 7 # Keep last 7
    python tools/cleanup_old_trainers.py --dry-run # Show what would be deleted
"""

import os
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))


def cleanup_old_trainers(trainers_dir: str = 'server/static/trainers', keep: int = 3, dry_run: bool = False):
    """
    Clean up old trainer files, keeping only the most recent ones.
    
    Args:
        trainers_dir: Directory containing trainer files
        keep: Number of files to keep (sorted by modification time)
        dry_run: If True, only print what would be deleted without deleting
    """
    if not os.path.exists(trainers_dir):
        print(f"✅ Trainers directory doesn't exist: {trainers_dir}")
        return
    
    # Get all trainer files
    trainer_files = [
        f for f in os.listdir(trainers_dir)
        if f.startswith('trainer_') and f.endswith('.yml')
    ]
    
    if not trainer_files:
        print("✅ No trainer files found - nothing to clean up")
        return
    
    print(f"📁 Found {len(trainer_files)} trainer file(s)")
    print(f"🎯 Keeping the {keep} most recent file(s)")
    print()
    
    # Sort files by modification time (newest first)
    files_with_time = []
    for file in trainer_files:
        filepath = os.path.join(trainers_dir, file)
        mtime = os.path.getmtime(filepath)
        files_with_time.append((file, filepath, mtime, datetime.fromtimestamp(mtime)))
    
    files_with_time.sort(key=lambda x: x[2], reverse=True)
    
    # Split into keep and delete
    files_to_keep = files_with_time[:keep]
    files_to_delete = files_with_time[keep:]
    
    # Show what we're keeping
    print("✅ KEEPING:")
    for file, filepath, mtime, dt in files_to_keep:
        size = os.path.getsize(filepath) / 1024  # KB
        print(f"   - {file} ({dt.strftime('%Y-%m-%d %H:%M:%S')}, {size:.1f} KB)")
    
    # Show what we're deleting
    if files_to_delete:
        print(f"\n🗑️  DELETING {len(files_to_delete)} file(s):")
        total_size = 0
        for file, filepath, mtime, dt in files_to_delete:
            size = os.path.getsize(filepath) / 1024  # KB
            total_size += size
            print(f"   - {file} ({dt.strftime('%Y-%m-%d %H:%M:%S')}, {size:.1f} KB)")
        
        print(f"\n💾 Total space to free: {total_size:.1f} KB")
        
        if not dry_run:
            # Actually delete
            for file, filepath, mtime, dt in files_to_delete:
                try:
                    os.remove(filepath)
                    print(f"   ✅ Deleted: {file}")
                except Exception as e:
                    print(f"   ❌ Failed to delete {file}: {e}")
            
            print(f"\n✅ Cleanup complete! Deleted {len(files_to_delete)} file(s)")
        else:
            print("\n🔍 DRY RUN - No files were actually deleted")
            print("   Run without --dry-run to actually delete files")
    else:
        print("\n✅ No files to delete - all good!")


def main():
    """Run the cleanup tool."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Clean up old trainer files")
    parser.add_argument('--keep', type=int, default=3, help='Number of files to keep (default: 3)')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be deleted without deleting')
    parser.add_argument('--dir', default='server/static/trainers', help='Trainers directory')
    
    args = parser.parse_args()
    
    print("🧹 Trainer Files Cleanup Tool")
    print("=" * 60)
    print(f"Directory: {args.dir}")
    print(f"Keep: {args.keep} most recent file(s)")
    print(f"Mode: {'DRY RUN' if args.dry_run else 'LIVE'}")
    print("=" * 60)
    print()
    
    cleanup_old_trainers(
        trainers_dir=args.dir,
        keep=args.keep,
        dry_run=args.dry_run
    )


if __name__ == "__main__":
    main()
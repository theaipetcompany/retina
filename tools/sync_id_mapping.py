#!/usr/bin/env python3
"""
ID Mapping Synchronization Tool

Automatically synchronizes id_mapping.txt with the actual trained dataset.
Detects mismatches and helps keep the system in sync.

Usage:
    python tools/sync_id_mapping.py --check     # Check for issues
    python tools/sync_id_mapping.py --fix       # Auto-fix (interactive)
    python tools/sync_id_mapping.py --report    # Show detailed report
"""

import os
import sys
from pathlib import Path
from typing import Dict, Set

sys.path.insert(0, str(Path(__file__).parent.parent))


class IDMappingSync:
    """Tool to synchronize ID mapping with trained dataset."""
    
    def __init__(
        self,
        dataset_dir: str = 'engines/FacialRecognition/dataset',
        mapping_file: str = 'engines/FacialRecognition/trainer/id_mapping.txt'
    ):
        self.dataset_dir = dataset_dir
        self.mapping_file = mapping_file
    
    def get_trained_ids(self) -> Set[int]:
        """Get all face IDs from dataset files."""
        if not os.path.exists(self.dataset_dir):
            return set()
        
        trained_ids = set()
        
        for filename in os.listdir(self.dataset_dir):
            if filename.startswith('User.') and filename.endswith(('.jpg', '.jpeg', '.png')):
                try:
                    # Extract ID from User.{ID}.{count}.jpg
                    parts = filename.split('.')
                    if len(parts) >= 3:
                        face_id = int(parts[1])
                        trained_ids.add(face_id)
                except (ValueError, IndexError):
                    print(f"⚠️ Skipping invalid filename: {filename}")
                    continue
        
        return trained_ids
    
    def get_mapped_ids(self) -> Dict[int, str]:
        """Get all IDs from id_mapping.txt."""
        mapped_ids = {0: 'Unknown'}  # 0 is always Unknown
        
        if not os.path.exists(self.mapping_file):
            return mapped_ids
        
        try:
            with open(self.mapping_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        parts = line.split(',')
                        if len(parts) == 2:
                            face_id = int(parts[0])
                            name = parts[1].strip()
                            mapped_ids[face_id] = name
        except Exception as e:
            print(f"❌ Error reading mapping file: {e}")
        
        return mapped_ids
    
    def check_sync(self) -> Dict:
        """Check synchronization status."""
        trained_ids = self.get_trained_ids()
        mapped_ids = self.get_mapped_ids()
        
        # Remove ID 0 (Unknown) from comparison
        mapped_ids_no_zero = {k: v for k, v in mapped_ids.items() if k != 0}
        
        # Find mismatches
        trained_but_not_mapped = trained_ids - set(mapped_ids_no_zero.keys())
        mapped_but_not_trained = set(mapped_ids_no_zero.keys()) - trained_ids
        
        is_synced = len(trained_but_not_mapped) == 0 and len(mapped_but_not_trained) == 0
        
        return {
            'is_synced': is_synced,
            'trained_ids': trained_ids,
            'mapped_ids': mapped_ids,
            'trained_but_not_mapped': trained_but_not_mapped,
            'mapped_but_not_trained': mapped_but_not_trained
        }
    
    def report(self):
        """Print synchronization report."""
        print("=" * 80)
        print("🔍 ID Mapping Synchronization Report")
        print("=" * 80)
        
        result = self.check_sync()
        
        print(f"\n📂 Dataset Directory: {self.dataset_dir}")
        print(f"📄 Mapping File: {self.mapping_file}\n")
        
        # Show trained IDs
        print("🧠 Trained IDs (from dataset files):")
        if result['trained_ids']:
            for face_id in sorted(result['trained_ids']):
                count = len([f for f in os.listdir(self.dataset_dir) if f.startswith(f'User.{face_id}.')])
                print(f"   ID {face_id}: {count} training images")
        else:
            print("   (No trained IDs found)")
        
        # Show mapped IDs
        print("\n📝 Mapped IDs (from id_mapping.txt):")
        for face_id in sorted(result['mapped_ids'].keys()):
            name = result['mapped_ids'][face_id]
            status = "✅" if face_id in result['trained_ids'] or face_id == 0 else "❌"
            print(f"   {status} ID {face_id}: {name}")
        
        # Show issues
        print("\n" + "=" * 80)
        
        if result['is_synced']:
            print("✅ STATUS: SYNCHRONIZED")
            print("   All trained IDs are properly mapped!")
        else:
            print("❌ STATUS: OUT OF SYNC")
            
            if result['trained_but_not_mapped']:
                print(f"\n⚠️ WARNING: {len(result['trained_but_not_mapped'])} trained ID(s) are NOT mapped:")
                for face_id in sorted(result['trained_but_not_mapped']):
                    print(f"   - ID {face_id} (no name in id_mapping.txt)")
                print("\n   These IDs will show as 'ID_{number}' instead of names!")
            
            if result['mapped_but_not_trained']:
                print(f"\n⚠️ WARNING: {len(result['mapped_but_not_trained'])} mapped ID(s) are NOT trained:")
                for face_id in sorted(result['mapped_but_not_trained']):
                    name = result['mapped_ids'][face_id]
                    print(f"   - ID {face_id}: {name} (no training images)")
                print("\n   These IDs will never be recognized!")
        
        print("=" * 80)
        
        return result
    
    def interactive_fix(self):
        """Interactively fix synchronization issues."""
        result = self.check_sync()
        
        if result['is_synced']:
            print("✅ Already synchronized!")
            return
        
        print("\n🔧 FIXING SYNCHRONIZATION ISSUES\n")
        
        # Fix trained but not mapped
        if result['trained_but_not_mapped']:
            print(f"Found {len(result['trained_but_not_mapped'])} trained ID(s) without names:\n")
            
            new_mappings = dict(result['mapped_ids'])
            
            for face_id in sorted(result['trained_but_not_mapped']):
                print(f"ID {face_id} has training images but no name mapping.")
                name = input(f"  Enter name for ID {face_id} (or press Enter to skip): ").strip()
                
                if name:
                    new_mappings[face_id] = name
                    print(f"  ✅ Will map ID {face_id} → {name}")
                else:
                    print(f"  ⏭️ Skipped ID {face_id}")
            
            # Write updated mapping
            self._write_mapping(new_mappings)
            print("\n✅ id_mapping.txt updated!")
        
        # Warn about mapped but not trained
        if result['mapped_but_not_trained']:
            print(f"\n⚠️ Found {len(result['mapped_but_not_trained'])} mapped ID(s) without training data:")
            for face_id in sorted(result['mapped_but_not_trained']):
                name = result['mapped_ids'][face_id]
                print(f"   - ID {face_id}: {name}")
            print("\n💡 TIP: Train these faces or remove them from id_mapping.txt")
    
    def _write_mapping(self, mappings: Dict[int, str]):
        """Write mappings to file."""
        # Sort by ID, exclude 0 (Unknown)
        sorted_items = sorted((k, v) for k, v in mappings.items() if k != 0)
        
        with open(self.mapping_file, 'w') as f:
            for face_id, name in sorted_items:
                f.write(f"{face_id},{name}\n")


def main():
    """Run the ID mapping synchronization tool."""
    tool = IDMappingSync()
    
    # Parse command line arguments
    if '--check' in sys.argv:
        result = tool.report()
        sys.exit(0 if result['is_synced'] else 1)
    
    elif '--fix' in sys.argv:
        tool.report()
        print("\n")
        tool.interactive_fix()
    
    elif '--report' in sys.argv:
        tool.report()
    
    else:
        # Default: show report
        print("💡 ID Mapping Synchronization Tool\n")
        print("Usage:")
        print("  python tools/sync_id_mapping.py --check     # Check for issues")
        print("  python tools/sync_id_mapping.py --fix       # Interactive fix")
        print("  python tools/sync_id_mapping.py --report    # Show report\n")
        
        tool.report()


if __name__ == "__main__":
    main()


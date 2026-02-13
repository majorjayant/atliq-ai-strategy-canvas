#!/usr/bin/env python3
"""
Strategy Canvas Generator CLI

Usage:
    python3 generate_canvas.py input.txt output.json
    python3 generate_canvas.py --interactive
"""

import sys
import json
from pathlib import Path
from parser import parse_questionnaire

def generate_from_file(input_file, output_file):
    """Generate canvas config from input text file."""
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            raw_text = f.read()
        
        print(f"📖 Reading from: {input_file}")
        print(f"⚙️  Parsing questionnaire...")
        
        config = parse_questionnaire(raw_text)
        
        # Write output
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        # Print summary
        print(f"\n✅ Successfully generated canvas configuration!")
        print(f"📊 Summary:")
        print(f"   - Client: {config['clientName']}")
        print(f"   - Sections: {len(config['sections'])}")
        total_questions = sum(len(s['questions']) for s in config['sections'])
        print(f"   - Total Questions: {total_questions}")
        print(f"\n📝 Output saved to: {output_file}")
        print(f"\n💡 Next steps:")
        print(f"   1. Review the generated JSON")
        print(f"   2. Copy it to /app/backend/canvas_config.json")
        print(f"   3. Restart backend: sudo supervisorctl restart backend")
        print(f"   4. Your canvas will automatically render in the React app!")
        
        return config
        
    except FileNotFoundError:
        print(f"❌ Error: File '{input_file}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

def interactive_mode():
    """Interactive mode for pasting text directly."""
    print("\n🎨 Strategy Canvas Generator - Interactive Mode")
    print("=" * 60)
    print("Paste your raw questionnaire text below.")
    print("Press Ctrl+D (Unix) or Ctrl+Z (Windows) when done.\n")
    
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    
    raw_text = '\n'.join(lines)
    
    if not raw_text.strip():
        print("❌ No text provided. Exiting.")
        sys.exit(1)
    
    print("\n⚙️  Parsing...")
    config = parse_questionnaire(raw_text)
    
    # Print to stdout
    print("\n" + "=" * 60)
    print(json.dumps(config, indent=2, ensure_ascii=False))
    
    # Ask if they want to save
    print("\n" + "=" * 60)
    save = input("\nSave to file? (y/n): ").strip().lower()
    
    if save == 'y':
        filename = input("Enter filename (default: canvas_config.json): ").strip()
        if not filename:
            filename = 'canvas_config.json'
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Saved to {filename}")

def show_help():
    """Show usage help."""
    print("""
🎨 Strategy Canvas Generator
=============================

Usage:
  python3 generate_canvas.py <input_file> [output_file]
  python3 generate_canvas.py --interactive
  python3 generate_canvas.py --help

Examples:
  # Generate from file
  python3 generate_canvas.py questions.txt canvas_config.json
  
  # Interactive mode (paste text directly)
  python3 generate_canvas.py --interactive
  
  # Use with sample file
  python3 generate_canvas.py sample_questions.txt output.json

Input Format:
  Your text file should contain phases, questions, and reasoning in this format:
  
  Phase 1: Title Here
  Context: Description of this phase...
  
  1. Question Label: Question text here...
  
  Reasoning: Why this question matters...
  
  Phase 2: Next Phase Title
  ...

The parser will automatically:
  ✓ Detect phases and questions
  ✓ Infer component types (textarea, radio-card, multi-select)
  ✓ Map icons based on keywords
  ✓ Extract reasoning blocks
  ✓ Generate a complete JSON configuration

For more information, see README_PARSER.md
    """)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)
    
    if sys.argv[1] in ['--help', '-h', 'help']:
        show_help()
        sys.exit(0)
    
    if sys.argv[1] in ['--interactive', '-i']:
        interactive_mode()
        sys.exit(0)
    
    # File mode
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'canvas_config.json'
    
    generate_from_file(input_file, output_file)

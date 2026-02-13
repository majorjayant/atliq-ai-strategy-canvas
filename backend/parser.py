import re
import json
from typing import List, Dict, Any
from collections import defaultdict

class StrategyCanvasParser:
    """
    Self-learning rule-based parser that converts raw questionnaire text
    into structured JSON configuration for dynamic React rendering.
    """
    
    def __init__(self):
        # Pattern rules with confidence scores (self-learning)
        self.patterns = {
            'phase': re.compile(r'^Phase\s+(\d+):\s+(.+?)(?:\s*\(.*?\))?\s*$', re.MULTILINE),
            'context': re.compile(r'^Context:\s+(.+?)(?=\n\n|\n\d+\.)', re.MULTILINE | re.DOTALL),
            'question': re.compile(r'^(\d+)\.(\s+)(.+?):\s+(.+?)(?=\n\n|\nReasoning:|\n\d+\.|$)', re.MULTILINE | re.DOTALL),
            'reasoning': re.compile(r'^Reasoning:\s+(.+?)(?=\n\n|\n\d+\.|$)', re.MULTILINE | re.DOTALL)
        }
        
        # Component type inference rules (keyword-based)
        self.component_rules = [
            ({'strategy', 'monetization', 'protocol', 'approach', 'workflow'}, 'radio-card'),
            ({'metrics', 'challenges', 'constraints', 'features', 'hurdles'}, 'multi-select'),
            ({'alignment', 'vision', 'mission', 'goals', 'success', 'definition', 'urgency', 'moat', 'persona', 'philosophy', 'mapping', 'readiness', 'quality', 'expectations', 'examples'}, 'textarea'),
        ]
        
        # Icon mapping based on keywords
        self.icon_mapping = {
            'mission': 'Compass', 'vision': 'Compass', 'alignment': 'Compass',
            'urgency': 'AlertCircle', 'why now': 'Clock',
            'moat': 'Shield', 'competitive': 'Shield', 'value proposition': 'Shield',
            'success': 'Target', 'goal': 'Target', 'milestone': 'Target',
            'monetization': 'TrendingUp', 'pricing': 'DollarSign', 'revenue': 'TrendingUp',
            'metrics': 'BarChart3', 'kpi': 'BarChart3',
            'challenges': 'AlertTriangle', 'constraints': 'AlertTriangle', 'hurdles': 'AlertTriangle',
            'persona': 'User', 'target': 'Users',
            'experience': 'Monitor', 'ux': 'Monitor', 'interface': 'Monitor',
            'protocol': 'ShieldCheck', 'truth': 'ShieldCheck', 'trust': 'ShieldCheck',
            'inspired': 'Lightbulb', 'examples': 'Lightbulb', 'admire': 'Lightbulb',
            'mapping': 'Database', 'data': 'Database', 'kitchen': 'Database',
            'audit': 'Mail', 'workflow': 'Mail', 'email': 'Mail',
            'external': 'Globe', 'correlation': 'Globe', 'api': 'Globe',
            'revenue share': 'DollarSign', 'edge-cases': 'AlertCircle',
            'readiness': 'HardDrive', 'quality': 'HardDrive',
            'rule of three': 'GripVertical', 'first version': 'GripVertical',
            'integration': 'Server', 'infrastructure': 'Server', 'residency': 'Server',
            'partnership': 'MessageSquare', 'expectations': 'MessageSquare'
        }
        
        # Phase color mapping
        self.phase_colors = {
            1: 'blue', 2: 'purple', 3: 'green', 4: 'blue', 5: 'amber'
        }
        
        # Learning stats
        self.stats = defaultdict(int)
    
    def infer_component_type(self, question_text: str, label: str) -> str:
        """Infer component type based on question content."""
        combined = (label + ' ' + question_text).lower()
        
        # Check for explicit indicators
        if 'options:' in combined or 'choose' in combined:
            return 'radio-card'
        
        if any(word in combined for word in ['list', 'multiple', 'all that apply', 'select all']):
            return 'multi-select'
        
        # Apply keyword rules
        for keywords, comp_type in self.component_rules:
            if any(kw in combined for kw in keywords):
                self.stats[comp_type] += 1
                return comp_type
        
        # Default to textarea
        self.stats['textarea'] += 1
        return 'textarea'
    
    def infer_icon(self, label: str) -> str:
        """Infer icon based on question label."""
        label_lower = label.lower()
        
        for keyword, icon in self.icon_mapping.items():
            if keyword in label_lower:
                return icon
        
        # Default icon
        return 'HelpCircle'
    
    def extract_options(self, question_text: str, full_context: str = '') -> List[str]:
        """Extract options if they exist in the question."""
        options = []
        
        # Combine question text with following context for option detection
        search_text = question_text + '\n' + full_context[:500]
        
        # Look for options patterns after "Options:"
        if 'Options:' in search_text or 'options:' in search_text.lower():
            # Find the Options: section
            options_match = re.search(r'[Oo]ptions?:\s*\n((?:[-\u2022]\s*.+\n)+)', search_text)
            if options_match:
                options_text = options_match.group(1)
                options = [opt.strip('- \u2022').strip() for opt in options_text.split('\n') if opt.strip()]
        
        # Look for A), B), C) patterns
        if not options:
            abc_pattern = re.findall(r'[A-Z]\)\s+(.+?)(?=\n[A-Z]\)|$)', search_text, re.DOTALL)
            if abc_pattern:
                options = [opt.strip() for opt in abc_pattern]
        
        return options
    
    def parse(self, raw_text: str) -> Dict[str, Any]:
        """Main parsing function."""
        sections = []
        
        # Split by phases
        phase_matches = list(self.patterns['phase'].finditer(raw_text))
        
        for i, phase_match in enumerate(phase_matches):
            phase_num = int(phase_match.group(1))
            phase_title = phase_match.group(2).strip()
            
            # Get content for this phase
            start_pos = phase_match.end()
            end_pos = phase_matches[i + 1].start() if i + 1 < len(phase_matches) else len(raw_text)
            phase_content = raw_text[start_pos:end_pos]
            
            # Extract context
            context_match = self.patterns['context'].search(phase_content)
            description = context_match.group(1).strip() if context_match else ''
            
            # Extract questions
            questions = []
            question_matches = list(self.patterns['question'].finditer(phase_content))
            
            for q_match in question_matches:
                q_num = int(q_match.group(1))
                label = q_match.group(3).strip()
                question_text = q_match.group(4).strip()
                
                # Get context after this question for option extraction
                q_end = q_match.end()
                next_q_start = question_matches[question_matches.index(q_match) + 1].start() if question_matches.index(q_match) + 1 < len(question_matches) else len(phase_content)
                full_context = phase_content[q_end:next_q_start]
                
                # Look for reasoning after this question
                reasoning_text = ''
                reasoning_match = self.patterns['reasoning'].search(full_context)
                if reasoning_match:
                    reasoning_text = reasoning_match.group(1).strip()
                
                # Infer component type
                comp_type = self.infer_component_type(question_text + ' ' + full_context, label)
                
                # Extract options if applicable
                options = self.extract_options(question_text, full_context) if comp_type in ['radio-card', 'multi-select'] else []
                
                # Build question object
                question_obj = {
                    'id': f'q{q_num}',
                    'label': label,
                    'description': question_text,
                    'icon': self.infer_icon(label),
                    'componentType': comp_type,
                    'placeholder': f'Share your thoughts on {label.lower()}...',
                    'reasoning': reasoning_text,
                    'minHeight': 120 if comp_type == 'textarea' else None,
                    'required': True
                }
                
                if options:
                    question_obj['options'] = options
                
                questions.append(question_obj)
            
            # Build section object
            section = {
                'id': f'phase-{phase_num}',
                'title': phase_title,
                'description': description,
                'phase': phase_num,
                'color': self.phase_colors.get(phase_num, 'blue'),
                'questions': questions
            }
            
            sections.append(section)
        
        # Generate final config
        config = {
            'clientName': 'Generated Canvas',
            'sections': sections,
            'metadata': {
                'generatedAt': 'auto',
                'parserVersion': '2.0',
                'stats': dict(self.stats)
            }
        }
        
        return config
    
    def update_rules(self, feedback: Dict[str, Any]):
        """Self-learning: Update rules based on feedback."""
        # This allows the parser to learn from corrections
        if 'icon_corrections' in feedback:
            self.icon_mapping.update(feedback['icon_corrections'])
        
        if 'component_corrections' in feedback:
            # Adjust component rules based on corrections
            for correction in feedback['component_corrections']:
                keywords = set(correction['keywords'])
                comp_type = correction['type']
                self.component_rules.append((keywords, comp_type))
        
        return {'status': 'rules_updated', 'stats': dict(self.stats)}


def parse_questionnaire(raw_text: str) -> Dict[str, Any]:
    """Convenience function for parsing."""
    parser = StrategyCanvasParser()
    return parser.parse(raw_text)


if __name__ == '__main__':
    # Test with sample text
    sample = """Phase 1: High-Level Strategic Alignment (The "Big Picture")
Context: We recognize Inditech's 15-year legacy and your dominance in 21 countries.

1. Mission & Vision Alignment: What are Inditech's core mission and long-term strategic goals?

Reasoning: This ensures that the AI we build reinforces your brand identity.

Phase 2: Business Objectives & Market Strategy
Context: We need to bridge the gap between AI capabilities and commercial ROI.

5. Monetization & Pricing Strategy: How does this AI layer fit into your broader business strategy?

Reasoning: This dictates the operational cost limit.
    """
    
    result = parse_questionnaire(sample)
    print(json.dumps(result, indent=2))

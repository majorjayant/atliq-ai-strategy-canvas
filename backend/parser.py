import re
import json
import logging
from typing import List, Dict, Any, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)


class StrategyCanvasParser:
    """
    Self-learning parser that converts raw questionnaire text
    into structured JSON configuration for dynamic React rendering.
    
    Learning capabilities:
    - Stores component type corrections from user feedback
    - Learns new keyword-to-icon mappings
    - Adapts option extraction patterns from corrections
    - Persists learned rules to MongoDB for cross-session learning
    """
    
    def __init__(self, learned_rules: Optional[Dict] = None):
        # Phase pattern
        self.patterns = {
            'phase': re.compile(r'^Phase\s+(\d+):\s+(.+?)(?:\s*\(.*?\))?\s*$', re.MULTILINE),
            'context': re.compile(r'^Context:\s+(.+?)(?=\n\n|\n\d+\.)', re.MULTILINE | re.DOTALL),
            'question': re.compile(r'^(\d+)\.(\s+)(.+?):\s+(.+?)(?=\n\n|\nReasoning:|\n\d+\.|$)', re.MULTILINE | re.DOTALL),
            'reasoning': re.compile(r'^Reasoning:\s+(.+?)(?=\n\n|\n\d+\.|$)', re.MULTILINE | re.DOTALL),
            'options': re.compile(r'[Oo]ptions?:\s*\n((?:\s*[-\u2022*]\s*.+\n?)+)', re.MULTILINE),
        }
        
        # Base component type rules - keyword sets that suggest a type
        # IMPORTANT: These only apply when the text actually contains options
        self.component_rules_with_options = [
            ({'choose one', 'select one', 'pick one'}, 'radio-card'),
            ({'select all', 'all that apply', 'choose multiple', 'check all'}, 'multi-select'),
        ]
        
        # Keywords that SUGGEST a type but require options to be present
        self.suggestive_keywords = {
            'radio-card': {'strategy', 'monetization', 'protocol', 'approach', 'workflow', 'prefer', 'which one'},
            'multi-select': {'metrics', 'challenges', 'constraints', 'features', 'hurdles', 'factors', 'priorities'},
        }
        
        # Icon mapping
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
            'partnership': 'MessageSquare', 'expectations': 'MessageSquare',
        }
        
        # Phase color cycle
        self.phase_colors = ['blue', 'purple', 'green', 'amber', 'blue']
        
        # Parsing stats
        self.stats = defaultdict(int)
        
        # Apply learned rules if provided
        if learned_rules:
            self._apply_learned_rules(learned_rules)
    
    def _apply_learned_rules(self, rules: Dict):
        """Apply previously learned rules from MongoDB."""
        if 'icon_overrides' in rules:
            self.icon_mapping.update(rules['icon_overrides'])
        if 'component_overrides' in rules:
            for keyword, comp_type in rules['component_overrides'].items():
                # Add to suggestive keywords
                if comp_type in self.suggestive_keywords:
                    self.suggestive_keywords[comp_type].add(keyword)
    
    def extract_options(self, question_text: str, full_context: str = '') -> List[str]:
        """Extract options from question text and surrounding context."""
        options = []
        search_text = question_text + '\n' + full_context

        # Pattern 1: "Options:" followed by bullet list
        options_match = self.patterns['options'].search(search_text)
        if options_match:
            options_text = options_match.group(1)
            for line in options_text.split('\n'):
                cleaned = re.sub(r'^[\s\-\u2022*]+', '', line).strip()
                if cleaned:
                    options.append(cleaned)
        
        # Pattern 2: A), B), C) style
        if not options:
            abc_matches = re.findall(r'[A-Z]\)\s+(.+?)(?=\n[A-Z]\)|\n\n|$)', search_text, re.DOTALL)
            options = [m.strip() for m in abc_matches if m.strip()]
        
        # Pattern 3: numbered sub-items (a. b. c.)
        if not options:
            sub_matches = re.findall(r'[a-z]\.\s+(.+?)(?=\n[a-z]\.|\n\n|$)', search_text, re.DOTALL)
            options = [m.strip() for m in sub_matches if m.strip()]
        
        return options
    
    def infer_component_type(self, question_text: str, label: str, options: List[str]) -> str:
        """
        Infer component type. KEY RULE: only assign radio-card or multi-select
        when actual options are present. Otherwise always default to textarea.
        """
        combined = (label + ' ' + question_text).lower()
        
        # If we have options, determine if it's single or multi select
        if options:
            # Check for explicit multi-select indicators
            for keywords, comp_type in self.component_rules_with_options:
                if any(kw in combined for kw in keywords):
                    self.stats[comp_type] += 1
                    return comp_type
            
            # Check suggestive keywords
            for comp_type, kw_set in self.suggestive_keywords.items():
                if any(kw in combined for kw in kw_set):
                    self.stats[comp_type] += 1
                    return comp_type
            
            # Default with options: if 2-4 options -> radio, 5+ -> multi-select
            if len(options) <= 4:
                self.stats['radio-card'] += 1
                return 'radio-card'
            else:
                self.stats['multi-select'] += 1
                return 'multi-select'
        
        # No options -> always textarea
        self.stats['textarea'] += 1
        return 'textarea'
    
    def infer_icon(self, label: str) -> str:
        """Infer icon based on question label keywords."""
        label_lower = label.lower()
        for keyword, icon in self.icon_mapping.items():
            if keyword in label_lower:
                return icon
        return 'HelpCircle'
    
    def parse(self, raw_text: str) -> Dict[str, Any]:
        """Main parsing function."""
        sections = []
        
        # Split by phases
        phase_matches = list(self.patterns['phase'].finditer(raw_text))
        
        if not phase_matches:
            # Try to parse as a single section if no phase headers found
            sections.append(self._parse_flat(raw_text))
        else:
            for i, phase_match in enumerate(phase_matches):
                phase_num = int(phase_match.group(1))
                phase_title = phase_match.group(2).strip()
                
                start_pos = phase_match.end()
                end_pos = phase_matches[i + 1].start() if i + 1 < len(phase_matches) else len(raw_text)
                phase_content = raw_text[start_pos:end_pos]
                
                # Extract context
                context_match = self.patterns['context'].search(phase_content)
                description = context_match.group(1).strip() if context_match else ''
                
                # Extract questions
                questions = self._parse_questions(phase_content)
                
                color_idx = (phase_num - 1) % len(self.phase_colors)
                section = {
                    'id': f'phase-{phase_num}',
                    'title': phase_title,
                    'description': description,
                    'phase': phase_num,
                    'color': self.phase_colors[color_idx],
                    'questions': questions,
                }
                sections.append(section)
        
        config = {
            'clientName': 'Generated Canvas',
            'sections': sections,
            'metadata': {
                'generatedAt': 'auto',
                'parserVersion': '3.0',
                'stats': dict(self.stats),
            },
        }
        return config
    
    def _parse_flat(self, raw_text: str) -> Dict[str, Any]:
        """Parse text without phase headers as a single section."""
        questions = self._parse_questions(raw_text)
        return {
            'id': 'phase-1',
            'title': 'Questionnaire',
            'description': '',
            'phase': 1,
            'color': 'blue',
            'questions': questions,
        }
    
    def _parse_questions(self, content: str) -> List[Dict[str, Any]]:
        """Extract questions from content block."""
        questions = []
        question_matches = list(self.patterns['question'].finditer(content))
        
        for idx, q_match in enumerate(question_matches):
            q_num = int(q_match.group(1))
            label = q_match.group(3).strip()
            question_text = q_match.group(4).strip()
            
            # Get context between this question and the next
            q_end = q_match.end()
            next_start = question_matches[idx + 1].start() if idx + 1 < len(question_matches) else len(content)
            full_context = content[q_end:next_start]
            
            # Extract reasoning
            reasoning_text = ''
            reasoning_match = self.patterns['reasoning'].search(full_context)
            if reasoning_match:
                reasoning_text = reasoning_match.group(1).strip()
            
            # Extract options FIRST, then decide component type
            options = self.extract_options(question_text, full_context)
            comp_type = self.infer_component_type(question_text + ' ' + full_context, label, options)
            
            question_obj = {
                'id': f'q{q_num}',
                'label': label,
                'description': question_text,
                'icon': self.infer_icon(label),
                'componentType': comp_type,
                'placeholder': f'Share your thoughts on {label.lower()}...',
                'reasoning': reasoning_text,
                'minHeight': 120 if comp_type == 'textarea' else None,
                'required': True,
            }
            
            if options:
                question_obj['options'] = options
            
            questions.append(question_obj)
        
        return questions
    
    def generate_feedback(self, canvas_id: str, corrections: List[Dict]) -> Dict:
        """
        Process user corrections and return learned rules.
        
        corrections format:
        [
            {"question_id": "q5", "field": "componentType", "old": "radio-card", "new": "textarea"},
            {"question_id": "q6", "field": "icon", "old": "BarChart3", "new": "Target"},
        ]
        """
        learned = {
            'component_overrides': {},
            'icon_overrides': {},
        }
        
        for correction in corrections:
            field = correction.get('field')
            if field == 'componentType':
                # Learn from question label what type it should be
                label_keywords = correction.get('label', '').lower().split()
                new_type = correction['new']
                for kw in label_keywords:
                    if len(kw) > 3:  # Only meaningful words
                        learned['component_overrides'][kw] = new_type
            
            elif field == 'icon':
                label = correction.get('label', '').lower()
                if label:
                    learned['icon_overrides'][label] = correction['new']
        
        return learned


def parse_questionnaire(raw_text: str, learned_rules: Optional[Dict] = None) -> Dict[str, Any]:
    """Convenience function for parsing with optional learned rules."""
    parser = StrategyCanvasParser(learned_rules=learned_rules)
    return parser.parse(raw_text)


if __name__ == '__main__':
    sample = """Phase 1: High-Level Strategic Alignment (The "Big Picture")
Context: We recognize Inditech's 15-year legacy and your dominance in 21 countries.

1. Mission & Vision Alignment: What are Inditech's core mission and long-term strategic goals?

Reasoning: This ensures that the AI we build reinforces your brand identity.

Phase 2: Business Objectives & Market Strategy
Context: We need to bridge the gap between AI capabilities and commercial ROI.

5. Monetization & Pricing Strategy: How does this AI layer fit into your broader business strategy?

Options:
- Premium Tier for high-end clients
- Standard upgrade for all customers
- Freemium model with AI upsell

Reasoning: This dictates the operational cost limit.
    """
    
    result = parse_questionnaire(sample)
    print(json.dumps(result, indent=2))

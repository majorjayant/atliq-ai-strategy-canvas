import re
import json
import logging
from typing import List, Dict, Any, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)


class StrategyCanvasParser:
    """
    Self-learning parser v4.0 — Converts raw questionnaire text into structured
    JSON configuration with rich component type detection.

    Supported component types:
      textarea, radio-card, multi-select, tagify, slider, likert, dropdown, date-range

    Learning: Persists corrections to MongoDB, applies them to future parses.
    """

    def __init__(self, learned_rules: Optional[Dict] = None):
        # ── Phase / Question patterns ──
        self.patterns = {
            'phase': re.compile(
                r'^Phase\s+(\d+):\s+(.+?)(?:\s*\(.*?\))?\s*$', re.MULTILINE),
            'context': re.compile(
                r'^Context:\s+(.+?)(?=\n\n|\n\d+\.)', re.MULTILINE | re.DOTALL),
            'question': re.compile(
                r'^(\d+)\.\s*(.+?):\s+(.+?)(?=\n\n|\nReasoning:|\n\d+\.|$)',
                re.MULTILINE | re.DOTALL),
            'reasoning': re.compile(
                r'^Reasoning:\s+(.+?)(?=\n\n|\n\d+\.|$)', re.MULTILINE | re.DOTALL),
            'options': re.compile(
                r'[Oo]ptions?:\s*\n((?:\s*[-\u2022*]\s*.+\n?)+)', re.MULTILINE),
            'response_type': re.compile(
                r'Response\s*Type\s*:?\s*(.+?)(?=\n|$)', re.IGNORECASE),
        }

        # ── Response-type keyword mapping ──
        # Maps keywords found in question text / explicit response type to component types
        self.response_type_map = {
            # Explicit response type labels
            'tagify': 'tagify', 'tagify box': 'tagify', 'tags': 'tagify',
            'tags / chips': 'tagify', 'tags/chips': 'tagify', 'chips': 'tagify',
            'linear slider': 'slider', 'slider': 'slider', 'range slider': 'slider',
            'stepped slider': 'slider', 'ratio slider': 'slider',
            'numerical slider': 'slider', 'histogram slider': 'slider',
            'sensitivity slider': 'slider',
            'dual-handle slider': 'slider', 'dual handle slider': 'slider',
            'likert': 'likert', 'likert scale': 'likert', 'likert scale slider': 'likert',
            'date range': 'date-range', 'date range picker': 'date-range',
            'date range / duration picker': 'date-range', 'duration picker': 'date-range',
            'radio': 'radio-card', 'radio buttons': 'radio-card',
            'single selection': 'radio-card', 'single selection box': 'radio-card',
            'checkboxes': 'multi-select', 'checkbox': 'multi-select',
            'multiple selection': 'multi-select', 'multiple selection / checkboxes': 'multi-select',
            'multi-select': 'multi-select',
            'dropdown': 'dropdown', 'dropdown menu': 'dropdown', 'select': 'dropdown',
            'textarea': 'textarea', 'text': 'textarea', 'free text': 'textarea',
        }

        # ── Keyword hints for inference when no explicit type ──
        self.keyword_hints = {
            'tagify': ['list the', 'identify the', 'tag', 'label', 'attributes',
                       'emotional triggers', 'keywords', 'key words'],
            'slider': ['rate ', 'scale', 'threshold', 'tolerance', 'budget',
                        'how many', 'how much', 'average', 'maximum', 'minimum',
                        'frequency', 'minutes per day', 'projected'],
            'likert': ['rate your', 'sensitivity', 'rate the', 'on a scale'],
            'date-range': ['date', 'window', 'season', 'period', 'when do you',
                           'peak window', 'launch', 'select the window'],
            'dropdown': ['primary reason', 'primary age', 'what format', 'north star',
                         'how do you define', 'which ai insight'],
        }

        # ── Slider config presets based on keywords ──
        self.slider_presets = {
            'percentage': {'min': 0, 'max': 100, 'step': 1, 'unit': '%'},
            'fee': {'min': 0, 'max': 30, 'step': 0.5, 'unit': '%'},
            'minutes': {'min': 0, 'max': 120, 'step': 5, 'unit': ' min'},
            'elo': {'min': 0, 'max': 3000, 'step': 50, 'unit': ' ELO'},
            'dollar': {'min': 0, 'max': 1000000, 'step': 10000, 'unit': '$'},
            'sensitivity': {
                'min': 1, 'max': 5, 'step': 1, 'unit': '',
                'labels': {'1': 'Conservative', '5': 'Aggressive'}
            },
            'ratio': {
                'min': 0, 'max': 100, 'step': 10, 'unit': '%',
                'minLabel': '100% Human', 'maxLabel': '100% AI'
            },
        }

        # ── Icon mapping ──
        self.icon_mapping = {
            'mission': 'Compass', 'vision': 'Compass', 'alignment': 'Compass',
            'urgency': 'AlertCircle', 'why now': 'Clock', 'time': 'Clock',
            'moat': 'Shield', 'competitive': 'Shield', 'value proposition': 'Shield',
            'success': 'Target', 'goal': 'Target', 'milestone': 'Target',
            'metric': 'Target', 'north star': 'Target',
            'monetization': 'TrendingUp', 'pricing': 'DollarSign', 'revenue': 'TrendingUp',
            'price': 'DollarSign', 'cost': 'DollarSign', 'budget': 'DollarSign',
            'carbon': 'DollarSign',
            'metrics': 'BarChart3', 'kpi': 'BarChart3', 'score': 'BarChart3',
            'elo': 'BarChart3', 'rating': 'BarChart3', 'histogram': 'BarChart3',
            'challenges': 'AlertTriangle', 'constraints': 'AlertTriangle',
            'hurdles': 'AlertTriangle', 'risk': 'AlertTriangle', 'fraud': 'AlertTriangle',
            'churn': 'AlertTriangle', 'red flag': 'AlertTriangle',
            'persona': 'User', 'target': 'Users', 'demographic': 'Users',
            'fan': 'Users', 'community': 'Users', 'client': 'Users',
            'experience': 'Monitor', 'ux': 'Monitor', 'interface': 'Monitor',
            'platform': 'Monitor', 'app': 'Monitor',
            'protocol': 'ShieldCheck', 'truth': 'ShieldCheck', 'trust': 'ShieldCheck',
            'anti-cheat': 'ShieldCheck', 'security': 'ShieldCheck',
            'inspired': 'Lightbulb', 'examples': 'Lightbulb', 'admire': 'Lightbulb',
            'aha': 'Lightbulb', 'insight': 'Lightbulb',
            'mapping': 'Database', 'data': 'Database', 'kitchen': 'Database',
            'sensor': 'Database', 'biometric': 'Database', 'wearable': 'Database',
            'audit': 'FileText', 'workflow': 'FileText', 'reporting': 'FileText',
            'compliance': 'FileText', 'regulatory': 'FileText',
            'external': 'Globe', 'correlation': 'Globe', 'api': 'Globe',
            'maritime': 'Globe', 'fleet': 'Globe', 'vessel': 'Globe',
            'readiness': 'HardDrive', 'quality': 'HardDrive',
            'tech stack': 'Server', 'integration': 'Server', 'infrastructure': 'Server',
            'hardware': 'Server', 'engine': 'Server', 'interoperability': 'Server',
            'partnership': 'MessageSquare', 'expectations': 'MessageSquare',
            'charter': 'MessageSquare', 'contract': 'MessageSquare',
            'engagement': 'Heart', 'retention': 'Heart', 'loyalty': 'Heart',
            'adherence': 'Heart', 'wellness': 'Heart',
            'learning': 'BookOpen', 'curriculum': 'BookOpen', 'content': 'BookOpen',
            'masterclass': 'BookOpen', 'training': 'BookOpen',
            'opening': 'Swords', 'repertoire': 'Swords', 'tactical': 'Swords',
            'skill': 'Swords', 'puzzle': 'Swords',
            'fuel': 'Flame', 'emission': 'Flame', 'green': 'Leaf',
            'sustainability': 'Leaf', 'carbon price': 'Leaf',
            'coach': 'Headphones', 'session': 'Headphones',
            'philosophy': 'Brain', 'pillar': 'Brain', 'methodology': 'Brain',
            'privacy': 'Lock', 'confidential': 'Lock', 'sensitivity': 'Lock',
            'vibe': 'Sparkles', 'emotion': 'Sparkles', 'trigger': 'Sparkles',
            'market': 'Store', 'region': 'MapPin', 'expansion': 'MapPin',
            'saturation': 'MapPin', 'demand': 'TrendingUp',
            'seasonality': 'Calendar', 'peak': 'Calendar', 'window': 'Calendar',
            'lifecycle': 'Calendar', 'launch': 'Calendar',
            'acquisition': 'Magnet', 'channel': 'Megaphone',
            'paywall': 'Lock', 'premium': 'Crown',
            'speed': 'Gauge', 'optimization': 'Gauge', 'operational': 'Gauge',
        }

        # Phase color cycle
        self.phase_colors = ['blue', 'purple', 'green', 'amber', 'blue']

        self.stats = defaultdict(int)

        if learned_rules:
            self._apply_learned_rules(learned_rules)

    def _apply_learned_rules(self, rules: Dict):
        if 'icon_overrides' in rules:
            self.icon_mapping.update(rules['icon_overrides'])
        if 'component_overrides' in rules:
            for keyword, comp_type in rules['component_overrides'].items():
                self.response_type_map[keyword.lower()] = comp_type
        if 'slider_presets' in rules:
            self.slider_presets.update(rules['slider_presets'])

    # ────────────── Option & Type Extraction ──────────────

    def extract_options(self, text: str, context: str = '') -> List[str]:
        search = text + '\n' + context
        options = []

        # Pattern: "Options:" / bullet list
        m = self.patterns['options'].search(search)
        if m:
            for line in m.group(1).split('\n'):
                cleaned = re.sub(r'^[\s\-\u2022*]+', '', line).strip()
                if cleaned:
                    options.append(cleaned)

        # Pattern: (A), (B) or A), B)
        if not options:
            abc = re.findall(r'(?:^|\n)\s*\(?[A-Z]\)?\s+(.+?)(?=\n\s*\(?[A-Z]\)|\n\n|$)', search, re.DOTALL)
            options = [m.strip() for m in abc if m.strip()]

        return options

    def detect_explicit_response_type(self, text: str, context: str) -> Optional[str]:
        """Look for explicit 'Response Type: ...' annotations."""
        combined = text + '\n' + context
        m = self.patterns['response_type'].search(combined)
        if m:
            rt = m.group(1).strip().lower()
            rt = re.sub(r'\s*\(.*?\)\s*', ' ', rt).strip()
            # Try exact match first
            if rt in self.response_type_map:
                return self.response_type_map[rt]
            # Partial match
            for key, comp_type in self.response_type_map.items():
                if key in rt or rt in key:
                    return comp_type
        return None

    def infer_component_type(self, label: str, text: str, context: str,
                              options: List[str]) -> str:
        combined = (label + ' ' + text + ' ' + context).lower()

        # 1) Explicit response type annotation
        explicit = self.detect_explicit_response_type(text, context)
        if explicit:
            self.stats[explicit] += 1
            return explicit

        # 2) If we have options
        if options:
            # Decide multi vs single
            multi_cues = ['select all', 'all that apply', 'multiple', 'checkboxes', 'check all']
            if any(c in combined for c in multi_cues):
                self.stats['multi-select'] += 1
                return 'multi-select'
            dropdown_cues = ['dropdown', 'primary reason', 'primary age']
            if any(c in combined for c in dropdown_cues):
                self.stats['dropdown'] += 1
                return 'dropdown'
            if len(options) <= 5:
                self.stats['radio-card'] += 1
                return 'radio-card'
            self.stats['multi-select'] += 1
            return 'multi-select'

        # 3) Keyword-based inference (no options)
        for comp_type, keywords in self.keyword_hints.items():
            if any(kw in combined for kw in keywords):
                self.stats[comp_type] += 1
                return comp_type

        # 4) Default
        self.stats['textarea'] += 1
        return 'textarea'

    def infer_slider_config(self, label: str, text: str) -> Optional[Dict]:
        combined = (label + ' ' + text).lower()

        # Try to detect preset
        if any(w in combined for w in ['percentage', 'convenience fee', 'fee', 'tolerance']):
            if 'fee' in combined:
                return dict(self.slider_presets['fee'])
            return dict(self.slider_presets['percentage'])
        if any(w in combined for w in ['minutes', 'time', 'hours']):
            return dict(self.slider_presets['minutes'])
        if any(w in combined for w in ['elo', 'rating']):
            return dict(self.slider_presets['elo'])
        if any(w in combined for w in ['budget', 'cost', 'dollar', 'price', 'carbon tax']):
            return dict(self.slider_presets['dollar'])
        if any(w in combined for w in ['sensitivity', 'strictly', 'aggressive', 'conservative']):
            return dict(self.slider_presets['sensitivity'])
        if any(w in combined for w in ['ratio', 'vs.', 'versus', 'vs ']):
            return dict(self.slider_presets['ratio'])

        # Generic
        return {'min': 0, 'max': 100, 'step': 1, 'unit': ''}

    def infer_likert_config(self, label: str, text: str) -> Dict:
        combined = (label + ' ' + text).lower()
        if 'confidential' in combined or 'privacy' in combined:
            return {
                'min': 1, 'max': 5, 'step': 1,
                'labels': {'1': 'Public/Group', '5': 'Highly Confidential'}
            }
        return {
            'min': 1, 'max': 5, 'step': 1,
            'labels': {'1': 'Strongly Disagree', '5': 'Strongly Agree'}
        }

    def infer_icon(self, label: str) -> str:
        label_lower = label.lower()
        for keyword, icon in self.icon_mapping.items():
            if keyword in label_lower:
                return icon
        return 'HelpCircle'

    # ────────────── Main Parse ──────────────

    def parse(self, raw_text: str) -> Dict[str, Any]:
        sections = []
        phase_matches = list(self.patterns['phase'].finditer(raw_text))

        if not phase_matches:
            sections.append(self._parse_flat(raw_text))
        else:
            for i, pm in enumerate(phase_matches):
                phase_num = int(pm.group(1))
                phase_title = pm.group(2).strip()

                start = pm.end()
                end = phase_matches[i + 1].start() if i + 1 < len(phase_matches) else len(raw_text)
                content = raw_text[start:end]

                ctx_match = self.patterns['context'].search(content)
                description = ctx_match.group(1).strip() if ctx_match else ''

                questions = self._parse_questions(content)
                color_idx = (phase_num - 1) % len(self.phase_colors)

                sections.append({
                    'id': f'phase-{phase_num}',
                    'title': phase_title,
                    'description': description,
                    'phase': phase_num,
                    'color': self.phase_colors[color_idx],
                    'questions': questions,
                })

        return {
            'clientName': 'Generated Canvas',
            'sections': sections,
            'metadata': {
                'generatedAt': 'auto',
                'parserVersion': '4.0',
                'stats': dict(self.stats),
            },
        }

    def _parse_flat(self, raw_text: str) -> Dict[str, Any]:
        questions = self._parse_questions(raw_text)
        return {
            'id': 'phase-1', 'title': 'Questionnaire', 'description': '',
            'phase': 1, 'color': 'blue', 'questions': questions,
        }

    def _parse_questions(self, content: str) -> List[Dict[str, Any]]:
        questions = []
        qmatches = list(self.patterns['question'].finditer(content))

        for idx, qm in enumerate(qmatches):
            q_num = int(qm.group(1))
            label = qm.group(2).strip()
            question_text = qm.group(3).strip()

            q_end = qm.end()
            next_start = qmatches[idx + 1].start() if idx + 1 < len(qmatches) else len(content)
            context = content[q_end:next_start]

            # Reasoning
            rm = self.patterns['reasoning'].search(context)
            reasoning = rm.group(1).strip() if rm else ''

            # Options
            options = self.extract_options(question_text, context)

            # Component type
            comp_type = self.infer_component_type(label, question_text, context, options)

            q_obj = {
                'id': f'q{q_num}',
                'label': label,
                'description': question_text,
                'icon': self.infer_icon(label),
                'componentType': comp_type,
                'placeholder': f'Share your thoughts on {label.lower()}...',
                'reasoning': reasoning,
                'required': True,
            }

            if options:
                q_obj['options'] = options

            # Type-specific config
            if comp_type == 'slider':
                q_obj['sliderConfig'] = self.infer_slider_config(label, question_text)
            elif comp_type == 'likert':
                q_obj['sliderConfig'] = self.infer_likert_config(label, question_text)
            elif comp_type == 'textarea':
                q_obj['minHeight'] = 120
            elif comp_type == 'tagify' and not options:
                q_obj['placeholder'] = f'Type and press Enter to add {label.lower()}...'

            questions.append(q_obj)

        return questions

    # ────────────── Self-Learning ──────────────

    def generate_feedback(self, canvas_id: str, corrections: List[Dict]) -> Dict:
        learned = {'component_overrides': {}, 'icon_overrides': {}, 'slider_presets': {}}

        for c in corrections:
            field = c.get('field')
            if field == 'componentType':
                label_words = c.get('label', '').lower().split()
                new_type = c['new']
                for w in label_words:
                    if len(w) > 3:
                        learned['component_overrides'][w] = new_type
            elif field == 'icon':
                lbl = c.get('label', '').lower()
                if lbl:
                    learned['icon_overrides'][lbl] = c['new']
            elif field == 'sliderConfig':
                q_id = c.get('question_id', '')
                if q_id:
                    learned['slider_presets'][q_id] = c['new']

        return learned


def parse_questionnaire(raw_text: str, learned_rules: Optional[Dict] = None) -> Dict[str, Any]:
    parser = StrategyCanvasParser(learned_rules=learned_rules)
    return parser.parse(raw_text)


if __name__ == '__main__':
    sample = """Phase 1: Conversion Funnel
Context: Understanding your market dynamics.

1. Market Saturation: Which regions are you prioritizing for expansion?

Options:
- Tier-2
- Tier-3
- Rural

Reasoning: Regional focus shapes go-to-market strategy.

2. Price Elasticity: What is the maximum convenience fee threshold before drop-off?

Reasoning: This determines pricing ceiling.
"""
    result = parse_questionnaire(sample)
    print(json.dumps(result, indent=2))

import re
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

logger = logging.getLogger(__name__)


class StrategyCanvasParser:
    """
    Self-learning parser v7.0 — Robust multi-format block-based architecture.

    Handles: Structured (Gold Standard), Semi-structured (Hybrid/Bullets),
    Shorthand (Dev notes), Manifest (OBJ_N), Prose (Formal Email),
    Unstructured (Zoom Transcript), Executive Summary, Brainstorm, and more.
    """

    VALID_TYPES = {'textarea', 'radio-card', 'multi-select', 'tagify', 'slider', 'likert', 'dropdown', 'date-range'}

    def __init__(self, learned_rules: Optional[Dict] = None):
        self.nl_cues = {
            'radio-card': [
                'pick one', 'choose one', 'select one', 'which one',
                'single choice', 'one of the following',
            ],
            'multi-select': [
                'select all', 'all that apply', 'check all', 'which of the following',
                'check the boxes', 'check that apply', 'check all that',
            ],
            'tagify': [
                'list the', 'list some', 'drop some tags', 'throw some tags',
                'name the', 'name some', 'identify the', 'input tags',
                'tags for', 'some tags', 'tag-based',
                'tag', 'tags', 'chips', 'tagify',
            ],
            'slider': [
                'on a scale of 0', 'scale of 0', 'from 0 to',
                'how deep', 'how much', 'how many',
                'to what extent', 'percentage', 'budget',
                'threshold', 'tolerance', 'depth',
            ],
            'likert': [
                'rate your', 'rate the', 'rate from', 'on a scale of 1',
                'scale of 1', 'from 1 to', '1 to 5', '1-5',
                'maturity', 'score from', 'how mature', 'rate ',
                'on a likert', 'give us a 1 to 5',
            ],
            'date-range': [
                'date range', 'date-range', 'start date', 'end date',
                'when do you', 'when is the', 'target window', 'target duration',
                'delivery window', 'project window', 'timeline for',
                'deployment schedule', 'dates for', 'phase 1 dates',
                'start and end date', '[start]', '[start date]',
                'provide a date range', 'need a date range',
            ],
            'dropdown': [
                'choose from', 'select from', 'pick from', 'select the model',
                'preferred model', 'engagement model', 'engagement type',
                'choose one:', 'staff aug', 'staff augmentation',
                'want a managed', 'managed team',
            ],
        }

        self.slider_presets = {
            'percentage': {'min': 0, 'max': 100, 'step': 5, 'unit': '%'},
            'fee': {'min': 0, 'max': 30, 'step': 0.5, 'unit': '%'},
            'minutes': {'min': 0, 'max': 120, 'step': 5, 'unit': ' min'},
            'elo': {'min': 0, 'max': 3000, 'step': 50, 'unit': ' ELO'},
            'dollar': {'min': 0, 'max': 1000000, 'step': 10000, 'unit': '$'},
            'sensitivity': {'min': 1, 'max': 5, 'step': 1, 'unit': '',
                            'labels': {'1': 'Conservative', '5': 'Aggressive'}},
            'ratio': {'min': 0, 'max': 100, 'step': 10, 'unit': '%',
                      'minLabel': '0%', 'maxLabel': '100%'},
        }

        self.icon_mapping = {
            'mission': 'Compass', 'vision': 'Compass', 'alignment': 'Compass',
            'urgency': 'AlertCircle', 'why now': 'Clock', 'time': 'Clock',
            'moat': 'Shield', 'competitive': 'Shield',
            'success': 'Target', 'goal': 'Target', 'milestone': 'Target',
            'metric': 'Target', 'north star': 'Target',
            'monetization': 'TrendingUp', 'pricing': 'DollarSign',
            'revenue': 'TrendingUp', 'price': 'DollarSign', 'cost': 'DollarSign',
            'budget': 'DollarSign', 'carbon': 'DollarSign',
            'metrics': 'BarChart3', 'kpi': 'BarChart3', 'score': 'BarChart3',
            'elo': 'BarChart3', 'rating': 'BarChart3',
            'challenges': 'AlertTriangle', 'constraints': 'AlertTriangle',
            'hurdles': 'AlertTriangle', 'risk': 'AlertTriangle',
            'persona': 'User', 'target': 'Users', 'demographic': 'Users',
            'community': 'Users',
            'experience': 'Monitor', 'ux': 'Monitor', 'interface': 'Monitor',
            'platform': 'Monitor',
            'protocol': 'ShieldCheck', 'trust': 'ShieldCheck',
            'security': 'ShieldCheck', 'pii': 'ShieldCheck',
            'masking': 'ShieldCheck', 'encryption': 'ShieldCheck',
            'zero trust': 'ShieldCheck',
            'inspired': 'Lightbulb', 'examples': 'Lightbulb', 'insight': 'Lightbulb',
            'mapping': 'Database', 'data': 'Database', 'pipeline': 'Database',
            'warehouse': 'Database', 'streaming': 'Database',
            'audit': 'FileText', 'workflow': 'FileText', 'reporting': 'FileText',
            'compliance': 'FileText', 'regulatory': 'FileText',
            'external': 'Globe', 'api': 'Globe', 'integration': 'Globe',
            'pos': 'Globe', 'third-party': 'Globe', 'ecosystem': 'Globe',
            'tech stack': 'Server', 'infrastructure': 'Server', 'scale': 'Server',
            'load': 'Server', 'traffic': 'Server', 'scaling': 'Server',
            'engagement': 'Heart', 'retention': 'Heart', 'collaboration': 'Heart',
            'delivery': 'Truck', 'logistics': 'Truck', 'last mile': 'Truck',
            'tracking': 'Truck', 'route': 'Truck',
            'sustainability': 'Leaf', 'green': 'Leaf',
            'privacy': 'Lock', 'confidential': 'Lock',
            'market': 'Store', 'region': 'MapPin', 'expansion': 'MapPin',
            'seasonality': 'Calendar', 'peak': 'Calendar', 'window': 'Calendar',
            'timeline': 'Calendar', 'schedule': 'Calendar', 'roadmap': 'Calendar',
            'dates': 'Calendar', 'launch': 'Calendar',
            'speed': 'Gauge', 'optimization': 'Gauge', 'operational': 'Gauge',
            'deploy': 'Rocket', 'mvp': 'Rocket', 'release': 'Rocket',
            'feature': 'Layers', 'module': 'Layers', 'product': 'Layers',
            'learning': 'BookOpen', 'content': 'BookOpen', 'training': 'BookOpen',
        }

        self.phase_colors = ['blue', 'purple', 'green', 'amber', 'blue', 'purple', 'green']
        self.stats = defaultdict(int)

        if learned_rules:
            self._apply_learned_rules(learned_rules)

    def _apply_learned_rules(self, rules: Dict):
        if 'icon_overrides' in rules:
            self.icon_mapping.update(rules['icon_overrides'])
        if 'component_overrides' in rules:
            for keyword, comp_type in rules['component_overrides'].items():
                if comp_type not in self.nl_cues:
                    self.nl_cues[comp_type] = []
                self.nl_cues[comp_type].append(keyword.lower())
        if 'slider_presets' in rules:
            self.slider_presets.update(rules['slider_presets'])

    # ═══════════════════════════════════════════
    # PREPROCESSING
    # ═══════════════════════════════════════════

    def _preprocess(self, raw: str) -> str:
        text = raw.strip()
        # Strip wrapping quotes (some formats are wrapped in quotes)
        if (text.startswith('"') and text.endswith('"')) or (text.startswith("'") and text.endswith("'")):
            text = text[1:-1].strip()
        # Strip markdown bold/italic
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'\1', text)
        # Strip markdown headers but keep text
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        # Strip horizontal rules
        text = re.sub(r'^-{3,}\s*$', '', text, flags=re.MULTILINE)
        # Normalize dashes
        text = text.replace('\u2014', '--').replace('\u2013', '-')
        # Normalize quotes
        for lq, rq in [('\u201c', '"'), ('\u201d', '"'), ('\u2018', "'"), ('\u2019', "'")]:
            text = text.replace(lq, rq)
        # Normalize bullets
        text = re.sub(r'^\s*[\u2022\u2023\u25E6\u2043\u2219]\s+', '* ', text, flags=re.MULTILINE)
        return text

    # ═══════════════════════════════════════════
    # MAIN PARSE
    # ═══════════════════════════════════════════

    def parse(self, raw_text: str) -> Dict[str, Any]:
        text = self._preprocess(raw_text)

        # Check for OBJ manifest format first
        if re.search(r'OBJ_\d+\s*:', text):
            return self._parse_manifest_format(text)

        # Split into sections
        raw_sections = self._split_into_sections(text)

        sections = []
        global_q = 0

        for sec in raw_sections:
            questions, global_q = self._extract_questions(sec['content'], global_q)
            if not questions:
                continue
            ci = (sec['phase'] - 1) % len(self.phase_colors)
            sections.append({
                'id': f'phase-{sec["phase"]}',
                'title': sec['title'],
                'description': sec.get('description', ''),
                'phase': sec['phase'],
                'color': self.phase_colors[ci],
                'questions': questions,
            })

        # Fallback: if no sections produced questions, parse entire text flat
        if not sections:
            questions, _ = self._extract_questions(text, 0)
            if not questions:
                questions = self._parse_prose(text)
            if questions:
                sections = [{
                    'id': 'phase-1', 'title': 'Questionnaire', 'description': '',
                    'phase': 1, 'color': 'blue', 'questions': questions,
                }]

        return {
            'clientName': 'Generated Canvas',
            'sections': sections,
            'metadata': {
                'generatedAt': 'auto',
                'parserVersion': '7.0',
                'stats': dict(self.stats),
            },
        }

    # ═══════════════════════════════════════════
    # SECTION SPLITTING
    # ═══════════════════════════════════════════

    def _split_into_sections(self, text: str) -> List[Dict]:
        sections = []

        # Pattern A: "Phase N: Title"
        pat_a = re.compile(r'(?:^|\n)\s*Phase\s+(\d+)\s*:\s*(.+?)(?:\s*\(.*?\))?\s*(?:\n|$)', re.I)
        matches_a = list(pat_a.finditer(text))
        if matches_a:
            for i, m in enumerate(matches_a):
                start = m.end()
                end = matches_a[i + 1].start() if i + 1 < len(matches_a) else len(text)
                content = text[start:end].strip()
                desc = self._extract_context(content)
                sections.append({
                    'phase': int(m.group(1)),
                    'title': m.group(2).strip(),
                    'description': desc,
                    'content': content,
                })
            return sections

        # Pattern B: "Phase: Title" (without number)
        pat_b = re.compile(r'(?:^|\n)\s*Phase\s*:\s*(.+?)\s*(?:\n|$)', re.I)
        matches_b = list(pat_b.finditer(text))
        if matches_b:
            for i, m in enumerate(matches_b):
                start = m.end()
                end = matches_b[i + 1].start() if i + 1 < len(matches_b) else len(text)
                content = text[start:end].strip()
                desc = self._extract_context(content)
                sections.append({
                    'phase': i + 1,
                    'title': m.group(1).strip(),
                    'description': desc,
                    'content': content,
                })
            return sections

        # Pattern C: Header-like titles followed by numbered questions
        # e.g., "Infrastructure & Data (Phases 1-2)" or "Logistics & UX (Phases 3-4)"
        pat_c = re.compile(r'(?:^|\n)\s*([A-Z][A-Za-z &/,]+?)(?:\s*\(Phases?\s*[\d\-]+\))?\s*\n', re.M)
        matches_c = list(pat_c.finditer(text))
        if len(matches_c) >= 2:
            for i, m in enumerate(matches_c):
                start = m.end()
                end = matches_c[i + 1].start() if i + 1 < len(matches_c) else len(text)
                content = text[start:end].strip()
                if self._has_question_content(content):
                    sections.append({
                        'phase': i + 1,
                        'title': m.group(1).strip(),
                        'description': '',
                        'content': content,
                    })
            if sections:
                return sections

        # No phase headers found
        return [{'phase': 1, 'title': 'Questionnaire', 'description': '', 'content': text}]

    def _has_question_content(self, content: str) -> bool:
        return bool(re.search(r'\d+\.\s|\?|Question\s*:|The\s+Ask\s*:', content, re.I))

    def _extract_context(self, content: str) -> str:
        m = re.match(r'(?:Context\s*:\s*)(.+?)(?=\n\n|\n\d+\.|\n[A-Z])', content, re.I | re.S)
        return m.group(1).strip() if m else ''

    # ═══════════════════════════════════════════
    # QUESTION EXTRACTION (block-based)
    # ═══════════════════════════════════════════

    def _extract_questions(self, content: str, global_q: int) -> Tuple[List[Dict], int]:
        # First, merge options blocks with their headers
        content = self._merge_options_blocks(content)

        blocks = self._split_into_blocks(content)
        if not blocks:
            return [], global_q

        classified = []
        for b in blocks:
            kind = self._classify_block(b)
            classified.append({'text': b, 'kind': kind})

        question_groups = self._group_blocks(classified)

        questions = []
        for grp in question_groups:
            global_q += 1
            q = self._build_question(grp, global_q)
            if q:
                questions.append(q)

        return questions, global_q

    def _merge_options_blocks(self, content: str) -> str:
        """
        Merge 'Options (type):' headers with their bullet items when separated
        by blank lines. This is critical for the Gold Standard format where:

        Options (radio-card):

        * A) Option 1
        * B) Option 2

        needs to become a single block.
        """
        lines = content.split('\n')
        merged = []
        i = 0
        while i < len(lines):
            line = lines[i]
            # Check if this line is an Options/Suggestions header
            if re.match(r'\s*Options?\s*(?:\([^)]*\))?\s*:\s*$', line, re.I) or \
               re.match(r'\s*Suggestions?\s*:\s*$', line, re.I) or \
               re.match(r'\s*Scale\s*:\s*$', line, re.I) or \
               re.match(r'\s*Range\s*:\s*$', line, re.I) or \
               re.match(r'\s*Value\s*:\s*$', line, re.I):
                merged.append(line)
                # Skip blank lines and grab the following bullet/content lines
                i += 1
                while i < len(lines) and lines[i].strip() == '':
                    i += 1
                # Now grab bullet items or content until next blank line + non-bullet
                while i < len(lines):
                    ln = lines[i].strip()
                    if ln == '':
                        # Peek ahead: if next non-blank line is a bullet, keep going
                        j = i + 1
                        while j < len(lines) and lines[j].strip() == '':
                            j += 1
                        if j < len(lines) and re.match(r'[-*]\s', lines[j].strip()):
                            merged.append(lines[i])
                            i += 1
                            continue
                        break
                    elif re.match(r'[-*]\s', ln) or re.match(r'\[', ln) or re.match(r'\d+\s*[\(:]\s*\w', ln):
                        merged.append(lines[i])
                        i += 1
                    else:
                        break
                continue
            merged.append(line)
            i += 1
        return '\n'.join(merged)

    def _split_into_blocks(self, content: str) -> List[str]:
        """Split content into blocks, properly separating questions from metadata."""
        meta_labels_re = re.compile(
            r'^(?:Context|Reasoning|Type|Component|Options?|Scale|Range|Value|Suggestions?|Goal|Best for|The Problem|Why)\s*(?:\([^)]*\))?\s*:',
            re.I
        )

        q_anchor_re = re.compile(
            r'^(?:\d+\.\s+|Question\s*:|The\s+Ask\s*:)',
            re.I
        )

        # First split on double newlines
        raw_blocks = re.split(r'\n\s*\n', content)
        blocks = []

        for b in raw_blocks:
            b = b.strip()
            if not b:
                continue
            lines = [ln.strip() for ln in b.split('\n') if ln.strip()]

            if len(lines) <= 1:
                blocks.append(b)
                continue

            current_lines = []

            for ln in lines:
                is_q_anchor = bool(q_anchor_re.match(ln))
                is_label_q = False

                if not is_q_anchor and not meta_labels_re.match(ln) and not ln.startswith('*') and not ln.startswith('-'):
                    # Check for "Label: text" that's a question
                    cm = re.match(r'[A-Za-z][A-Za-z0-9 &/\-]{1,50}:\s+\S', ln)
                    if cm:
                        if current_lines and ('?' in ln or len(ln) > 30):
                            is_label_q = True

                    # ALL_CAPS label
                    if re.match(r'[A-Z][A-Z _]+:\s', ln) and current_lines:
                        is_label_q = True

                    # Lines with ? when there's already a block
                    if '?' in ln and len(ln) > 10 and current_lines:
                        is_label_q = True

                if (is_q_anchor or is_label_q) and current_lines:
                    blocks.append('\n'.join(current_lines))
                    current_lines = [ln]
                else:
                    current_lines.append(ln)

            if current_lines:
                blocks.append('\n'.join(current_lines))

        return blocks

    def _classify_block(self, block: str) -> str:
        first_line = block.split('\n')[0].strip()

        # Context block
        if re.match(r'Context\s*:', first_line, re.I):
            return 'meta_context'

        # Reasoning block
        if re.match(r'Reasoning\s*:', first_line, re.I):
            return 'meta_reason'

        # Type/Component block (standalone)
        if re.match(r'(?:Type|Component)\s*:\s*\S', first_line, re.I):
            return 'meta_type'

        # Options block (with or without type in parens)
        if re.match(r'Options?\s*(?:\([^)]*\))?\s*:', first_line, re.I):
            return 'meta_opts'

        # Scale/Range block
        if re.match(r'(?:Scale|Range)\s*:', first_line, re.I):
            return 'meta_scale'

        # Value block
        if re.match(r'Value\s*:', first_line, re.I):
            return 'meta_value'

        # Suggestions block
        if re.match(r'Suggestions?\s*:', first_line, re.I):
            return 'meta_suggestions'

        # Numbered question: "1. ..."
        if re.match(r'\d+\.\s+', first_line):
            return 'question'

        # "Question: ..." prefix
        if re.match(r'Question\s*:\s*', first_line, re.I):
            return 'question'

        # "The Ask: ..."
        if re.match(r'The\s+Ask\s*:', first_line, re.I):
            return 'question'

        # "Label: text" where text looks like a question or instruction
        colon_match = re.match(r'([A-Za-z][A-Za-z0-9 &/\-]{1,50}):\s+(.+)', first_line)
        if colon_match:
            label = colon_match.group(1).strip()
            rest = colon_match.group(2).strip()
            meta_labels = {'context', 'reasoning', 'type', 'component', 'options', 'option',
                           'scale', 'range', 'value', 'suggestions', 'suggestion', 'goal',
                           'best for', 'the problem', 'why'}
            if label.lower() in meta_labels:
                return 'noise'
            if '?' in rest or len(rest) > 10:
                return 'question'

        # Lines ending with ? are questions
        if '?' in block and len(block) < 300:
            return 'question'

        # ALL-CAPS label with content (brainstorm format)
        if re.match(r'[A-Z][A-Z _]+:', first_line):
            return 'question'

        return 'noise'

    def _group_blocks(self, classified: List[Dict]) -> List[Dict]:
        groups = []
        current = None

        for item in classified:
            if item['kind'] == 'question':
                if current:
                    groups.append(current)
                current = {
                    'question_text': item['text'],
                    'meta_type': None,
                    'meta_opts': None,
                    'meta_reason': None,
                    'meta_context': None,
                    'meta_suggestions': None,
                    'meta_scale': None,
                    'meta_value': None,
                }
            elif current and item['kind'].startswith('meta_'):
                key = item['kind']
                current[key] = item['text']

        if current:
            groups.append(current)

        return groups

    def _build_question(self, grp: Dict, q_num: int) -> Optional[Dict]:
        raw_q = grp['question_text']

        label, description = self._extract_label_desc(raw_q)
        if not label:
            return None

        # Build combined text for analysis (question + all metadata)
        combined = raw_q
        for key in ['meta_type', 'meta_opts', 'meta_reason', 'meta_suggestions', 'meta_scale', 'meta_value']:
            if grp.get(key):
                combined += '\n' + grp[key]

        # 1. Detect explicit component type
        comp_type = self._detect_explicit_type(combined)

        # 2. Extract options from the Options block specifically first, then from combined
        options = self._extract_options_from_meta(grp.get('meta_opts', ''))
        if not options:
            options = self._extract_options(combined)

        # 3. Extract tagify suggestions
        tagify_sugg = self._extract_tagify_suggestions(combined)

        # 4. Extract slider config
        slider_cfg = self._extract_inline_slider(combined)

        # 5. Extract likert config
        likert_cfg = self._extract_inline_likert(combined)

        # 6. If no explicit type, infer
        if not comp_type:
            if tagify_sugg:
                comp_type = 'tagify'
            elif slider_cfg:
                comp_type = 'slider'
            elif likert_cfg:
                comp_type = 'likert'
            elif options:
                comp_type = self._infer_type_with_options(combined.lower(), options)
            else:
                comp_type = self._infer_type_from_text(combined.lower())

        self.stats[comp_type] += 1

        # Extract reasoning
        reasoning = ''
        if grp.get('meta_reason'):
            reasoning = re.sub(r'^Reasoning\s*:\s*', '', grp['meta_reason'], flags=re.I).strip()
        else:
            r_m = re.search(r'Reasoning\s*:\s*(.+?)(?:\n\n|\Z)', combined, re.I | re.S)
            if r_m:
                reasoning = r_m.group(1).strip()

        q_obj = {
            'id': f'q{q_num}',
            'label': label,
            'description': description,
            'icon': self._infer_icon(label + ' ' + description),
            'componentType': comp_type,
            'placeholder': f'Share your thoughts on {label.lower()}...',
            'reasoning': reasoning,
            'required': True,
        }

        # Attach options (but not for types that don't use option lists)
        if tagify_sugg:
            q_obj['options'] = tagify_sugg
            q_obj['placeholder'] = f'Type and press Enter to add {label.lower()}...'
        elif options and comp_type not in ('slider', 'likert', 'date-range', 'textarea'):
            # Clean options: strip "Choose one:", "Options:", "Select:" prefixes and "or " prefix
            cleaned_opts = []
            for opt in options:
                opt = re.sub(r'^(?:Choose\s+one\s*:\s*|Options?\s*:\s*|Select\s*:\s*)', '', opt, flags=re.I).strip()
                opt = re.sub(r'^or\s+', '', opt, flags=re.I).strip()
                opt = opt.rstrip(')').strip() if opt.endswith(')') and '(' not in opt else opt
                if opt:
                    cleaned_opts.append(opt)
            if cleaned_opts:
                q_obj['options'] = cleaned_opts

        # Type-specific config
        if comp_type == 'slider':
            q_obj['sliderConfig'] = slider_cfg or self._infer_slider_config(label, description)
        elif comp_type == 'likert':
            q_obj['sliderConfig'] = likert_cfg or self._infer_likert_config(label, description)
        elif comp_type == 'textarea':
            q_obj['minHeight'] = 120
        elif comp_type == 'tagify' and not q_obj.get('options'):
            q_obj['placeholder'] = f'Type and press Enter to add {label.lower()}...'

        return q_obj

    # ═══════════════════════════════════════════
    # LABEL / DESCRIPTION EXTRACTION
    # ═══════════════════════════════════════════

    def _extract_label_desc(self, block: str) -> Tuple[str, str]:
        first_line = block.split('\n')[0].strip()

        # "N. Label: Description"
        m = re.match(r'(\d+)\.\s*(.+?):\s+(.+)', first_line)
        if m:
            return m.group(2).strip(), m.group(3).strip()

        # "N. Description?"
        m2 = re.match(r'(\d+)\.\s+(.+)', first_line)
        if m2:
            text = m2.group(2).strip()
            return self._label_from_text(text), text

        # "Question: text"
        m3 = re.match(r'Question\s*:\s*(.+)', first_line, re.I)
        if m3:
            text = m3.group(1).strip()
            return self._label_from_text(text), text

        # "The Ask: text"
        m4 = re.match(r'The\s+Ask\s*:\s*(.+)', first_line, re.I)
        if m4:
            text = m4.group(1).strip()
            return self._label_from_text(text), text

        # "Label: Description" (most common non-numbered format)
        m5 = re.match(r'([A-Za-z][A-Za-z0-9 &/\-]{1,50}):\s+(.+)', first_line)
        if m5:
            return m5.group(1).strip(), m5.group(2).strip()

        # "ALL_CAPS: content" (brainstorm)
        m6 = re.match(r'([A-Z][A-Z _]+):\s*(.*)', first_line)
        if m6:
            label = m6.group(1).strip().title()
            desc = m6.group(2).strip() if m6.group(2) else label
            return label, desc or label

        # "Label? " (bare question ending with ?)
        if '?' in first_line:
            # Try "Label: question?" pattern across full line
            cm = re.match(r'(.+?):\s+(.+\?)', first_line)
            if cm:
                return cm.group(1).strip(), cm.group(2).strip()
            text = first_line.rstrip('?').strip()
            return self._label_from_text(first_line), first_line.strip()

        # Fallback
        return self._label_from_text(first_line), first_line.strip()

    def _label_from_text(self, text: str) -> str:
        clean = text.rstrip('?').strip()
        if len(clean) <= 40:
            return clean
        # Extract meaningful words, excluding filler/stop words
        skip = {'so', 'uh', 'like', 'basically', 'also', 'and', 'the', 'a', 'an',
                'we', 'you', 'they', 'is', 'are', 'were', 'was', 'do', 'does',
                'for', 'on', 'in', 'to', 'of', 'with', 'how', 'what', 'which',
                "we're", "you're", 'your', 'our', 'it', 'that', 'this', 'be',
                'if', 'or', 'but', 'not', 'just', 'all', 'about', 'those',
                'guys', 'even', 'still', 'some', 'them', 'us', 'let',
                'need', 'want', 'know', 'think', 'deal', 'first', 'off',
                'have', 'has', 'had', 'can', 'could', 'would', 'should',
                'honestly', 'regarding', 'currently', 'right', 'now',
                'whether', "it's", 'its'}
        words = clean.split()
        meaningful = [w for w in words if w.lower().strip('.,;:!?') not in skip and len(w) > 1][:5]
        result = ' '.join(meaningful).strip('.,;:!? ')
        return result.title() if result else clean[:40]

    # ═══════════════════════════════════════════
    # TYPE DETECTION
    # ═══════════════════════════════════════════

    def _detect_explicit_type(self, text: str) -> Optional[str]:
        # "Type: X" or "Component: X"
        m1 = re.search(r'(?:Type|Component)\s*:\s*(\S[\S ]*?)(?:\n|$)', text, re.I)
        if m1:
            mapped = self._map_type_string(m1.group(1).strip())
            if mapped:
                return mapped

        # "Options (radio-card):" — type in parentheses after Options
        m2 = re.search(r'Options?\s*\(([^)]+)\)', text, re.I)
        if m2:
            mapped = self._map_type_string(m2.group(1).strip())
            if mapped:
                return mapped

        # "(Use radio-cards for: ...)" or "(radio-card)"
        m3 = re.search(r'\((?:Use\s+)?([a-z][\w-]+?)(?:\s+for|\s*\))', text, re.I)
        if m3:
            candidate = m3.group(1).strip()
            # Exclude common false positives
            if candidate.lower() not in {'e.g', 'eg', 'i.e', 'ie', 'for', 'like', 'such', 'also'}:
                mapped = self._map_type_string(candidate)
                if mapped:
                    return mapped

        # "(Radio: ...)" "(Multi: ...)" "(Likert: ...)"
        m4 = re.search(r'\((\w+)\s*:', text)
        if m4:
            candidate = m4.group(1).strip()
            if candidate.lower() not in {'e.g', 'eg', 'i.e', 'ie', 'e', 'phases'}:
                mapped = self._map_type_string(candidate)
                if mapped:
                    return mapped

        # ": radio-card [opts]" or ": Slider 0-100"
        m5 = re.search(r':\s*(radio[- ]?card|multi[- ]?select|tagify|slider|likert|date[- ]?range|dropdown)\b', text, re.I)
        if m5:
            mapped = self._map_type_string(m5.group(1).strip())
            if mapped:
                return mapped

        # Standalone type word anywhere in text (but be careful not to match inside sentences)
        # Only match when it's clearly a type reference, not part of a description
        type_word_re = re.compile(
            r'(?:^|\s|[(\[,])(radio[- ]?card|multi[- ]?select|tagify|slider|likert|date[- ]?range|dropdown)(?:\s|[)\].,;:]|$)',
            re.I
        )
        m6 = type_word_re.search(text)
        if m6:
            mapped = self._map_type_string(m6.group(1).strip())
            if mapped:
                return mapped

        return None

    def _map_type_string(self, raw: str) -> Optional[str]:
        r = raw.lower().strip().rstrip('s')
        direct = {
            'radio-card': 'radio-card', 'radio': 'radio-card', 'radio card': 'radio-card',
            'radio-button': 'radio-card', 'radio button': 'radio-card',
            'multi-select': 'multi-select', 'multi': 'multi-select', 'multi select': 'multi-select',
            'multiselect': 'multi-select', 'checkbox': 'multi-select', 'checkboxe': 'multi-select',
            'tagify': 'tagify', 'tag': 'tagify', 'tag-input': 'tagify',
            'chip': 'tagify', 'tag input': 'tagify',
            'slider': 'slider', 'range-slider': 'slider', 'range slider': 'slider',
            'slide': 'slider',
            'likert': 'likert', 'likert-scale': 'likert', 'likert scale': 'likert',
            'date-range': 'date-range', 'date range': 'date-range', 'daterange': 'date-range',
            'date-range-picker': 'date-range',
            'dropdown': 'dropdown', 'dropdown-menu': 'dropdown',
            'textarea': 'textarea', 'text': 'textarea', 'free-text': 'textarea',
        }
        if r in direct:
            return direct[r]
        for key, val in direct.items():
            if key in r or r in key:
                return val
        return None

    def _infer_type_with_options(self, text: str, options: List[str]) -> str:
        multi_cues = ['select all', 'all that apply', 'check all', 'check the boxes', 'check that apply']
        if any(c in text for c in multi_cues):
            return 'multi-select'
        dropdown_cues = ['dropdown', 'select from', 'choose from', 'choose one']
        if any(c in text for c in dropdown_cues):
            return 'dropdown'
        if len(options) <= 6:
            return 'radio-card'
        return 'multi-select'

    def _infer_type_from_text(self, text: str) -> str:
        # Order matters: check specific types first, then general ones
        # likert must come before date-range because "from 1 to 5" can match date patterns
        for comp_type in ['likert', 'slider', 'date-range', 'tagify', 'dropdown', 'multi-select', 'radio-card']:
            for cue in self.nl_cues.get(comp_type, []):
                if cue in text:
                    return comp_type
        return 'textarea'

    # ═══════════════════════════════════════════
    # OPTIONS EXTRACTION
    # ═══════════════════════════════════════════

    def _extract_options_from_meta(self, meta_opts_text: str) -> List[str]:
        """Extract options specifically from a classified meta_opts block."""
        if not meta_opts_text:
            return []

        lines = meta_opts_text.split('\n')

        # First line is the "Options (type):" header, rest are items
        first_line = lines[0].strip()

        # Get content after "Options...:" on first line (if any inline content)
        inline_m = re.match(r'Options?\s*(?:\([^)]*\))?\s*:\s*(.+)', first_line, re.I)
        inline_content = inline_m.group(1).strip() if inline_m else ''

        # Collect bullet items from remaining lines
        bullet_items = []
        for line in lines[1:]:
            stripped = line.strip()
            if not stripped:
                continue
            # Bullet items: "- text", "* text", "* A) text"
            bm = re.match(r'^[-*]\s+(.+)', stripped)
            if bm:
                item = bm.group(1).strip()
                # Strip "A) " prefix
                item = re.sub(r'^\(?[A-Z]\)\s*', '', item)
                if item:
                    bullet_items.append(item)
            # Also handle lines starting with "A) ", "B) " directly
            elif re.match(r'^\(?[A-Z]\)\s+', stripped):
                item = re.sub(r'^\(?[A-Z]\)\s*', '', stripped).strip()
                if item:
                    bullet_items.append(item)

        if bullet_items:
            return bullet_items

        # If no bullet items, try inline content
        if inline_content:
            return self._parse_inline_options(inline_content)

        return []

    def _parse_inline_options(self, val: str) -> List[str]:
        """Parse inline options from a single line of text."""
        # Skip slider range notation
        if re.search(r'\d+\s*\(', val) or re.search(r'\[(?:Start|Select|End)', val, re.I):
            return []

        # Try "A) B) C)" pattern
        abc = re.findall(r'(?:^|\s)\(?([A-Z])\)\s*([^A-Z\n(]+?)(?=\s*\(?[A-Z]\)|$)', val, re.M)
        if abc:
            opts = [opt_text.strip().rstrip(',.') for _, opt_text in abc if opt_text.strip()]
            if opts:
                return opts

        # Comma-separated
        items = re.split(r',\s*', val.rstrip('.'))
        items = [i.strip() for i in items if i.strip()]
        if len(items) >= 2:
            return items

        return []

    def _extract_options(self, text: str) -> List[str]:
        """Extract options from various formats within combined text."""
        options = []

        # 1. "Options (type):" followed by bullet list (possibly after blank lines)
        m = re.search(r'Options?\s*(?:\([^)]*\))?\s*:\s*\n((?:\s*[-*]\s*.+\n?)+)', text, re.I)
        if m:
            for line in m.group(1).split('\n'):
                cleaned = re.sub(r'^[\s\-*]+', '', line).strip()
                cleaned = re.sub(r'^\(?[A-Z]\)\s*', '', cleaned)
                if cleaned:
                    options.append(cleaned)
            if options:
                return options

        # 2. "Options (type): val1, val2" single line
        m3 = re.search(r'Options?\s*(?:\([^)]*\))?\s*:\s*([^\n]+)', text, re.I)
        if m3:
            val = m3.group(1).strip()
            result = self._parse_inline_options(val)
            if result:
                return result

        # 3. Bracket array: [val1, val2, val3] but NOT [Suggestions:] or [0: label]
        for bracket_m in re.finditer(r'\[([^\]]+)\]', text):
            inner = bracket_m.group(1)
            # Skip slider ranges: [0: label] or [Start Date]
            if re.search(r'\d+\s*:', inner) or re.search(r'start|end|select|suggestions?', inner, re.I):
                continue
            items = [x.strip().strip('"\'') for x in inner.split(',') if x.strip()]
            if len(items) >= 2:
                return items

        # 4. Parenthesized options: (val1, val2, val3)
        # But exclude (e.g., ...) and (Phases ...) patterns
        for paren_m in re.finditer(r'\(([^)]*(?:,|/)[^)]*)\)', text):
            inner = paren_m.group(1)
            # Skip "e.g., ..." patterns
            if re.match(r'e\.g\.', inner, re.I):
                continue
            # Skip if it looks like a description, not options
            if len(inner) > 200:
                continue
            sep = '/' if '/' in inner else ','
            items = [x.strip().strip('"\'') for x in inner.split(sep) if x.strip()]
            # Clean "or" from last item
            if items and items[-1].lower().startswith('or '):
                items[-1] = items[-1][3:].strip()
            if len(items) >= 2:
                return items

        # 5. "A) B) C) D)" pattern inline
        abc_options = re.findall(r'\(?([A-Z])\)\s*([^A-Z\n(]+?)(?=\s*\(?[A-Z]\)|\n|$)', text, re.M)
        if abc_options:
            for letter, opt_text in abc_options:
                cleaned = opt_text.strip().rstrip(',.')
                if cleaned and len(cleaned) > 1:
                    options.append(cleaned)
            if options:
                return options

        # 6. Slash-separated after colon: "... / Staff Aug / Fixed Project"
        slash_m = re.search(r'(?::|one:)\s*([A-Z][^.?]+/[^.?]+)', text)
        if slash_m:
            items = [x.strip() for x in slash_m.group(1).split('/') if x.strip()]
            if len(items) >= 2:
                return items

        # 7. "Select:" followed by items
        select_m = re.search(r'Select\s*:\s*([^\n]+)', text, re.I)
        if select_m:
            val = select_m.group(1).strip()
            sep = '/' if '/' in val else ','
            items = [x.strip() for x in val.split(sep) if x.strip()]
            if len(items) >= 2:
                return items

        return options

    def _extract_tagify_suggestions(self, text: str) -> List[str]:
        # [Suggestions: "item1", "item2"]
        m = re.search(r'\[Suggestions?\s*:\s*(.+?)\]', text, re.I)
        if m:
            inner = m.group(1)
            items = re.findall(r'"([^"]+)"', inner)
            if items:
                return items
            return [x.strip().strip('"\'') for x in inner.split(',') if x.strip()]

        # (Suggestions: item1, item2, item3) — parenthesized suggestions
        m_paren = re.search(r'\(Suggestions?\s*:\s*(.+?)\)', text, re.I)
        if m_paren:
            inner = m_paren.group(1)
            items = re.findall(r'"([^"]+)"', inner)
            if items:
                return items
            items = [x.strip().strip('"\'').strip('.') for x in inner.split(',') if x.strip()]
            if items:
                return items

        # "Suggestions: item1, item2" (standalone block or inline)
        m2 = re.search(r'Suggestions?\s*:\s*(.+?)(?:\n\n|\n(?=[A-Z])|\Z)', text, re.I | re.S)
        if m2:
            inner = m2.group(1).strip()
            items = re.findall(r'"([^"]+)"', inner)
            if items:
                return items
            items = [x.strip().strip('"\'').strip('.') for x in inner.split(',') if x.strip()]
            if len(items) >= 2:
                return items

        # Bullet list items under tagify context
        if re.search(r'tagify', text, re.I):
            bullets = re.findall(r'^\s*[*\-]\s+(.+)$', text, re.M)
            if bullets:
                for b in bullets:
                    sugg_in_bullet = re.search(r'\[Suggestions?\s*:\s*(.+?)\]', b, re.I)
                    if sugg_in_bullet:
                        inner = sugg_in_bullet.group(1)
                        items = re.findall(r'"([^"]+)"', inner)
                        if items:
                            return items

        # Inline "e.g., X, Y, Z" in tagify context
        if re.search(r'tagify|tags?|chips?', text, re.I):
            eg = re.search(r'(?:e\.g\.,?|like)\s+(.+?)(?:\)|\n|$)', text, re.I)
            if eg:
                items = re.split(r',\s*(?:or\s+)?|\s+or\s+', eg.group(1))
                items = [x.strip().strip('"\'').strip('.') for x in items if len(x.strip()) > 1]
                if items:
                    return items

        return []

    # ═══════════════════════════════════════════
    # SLIDER / LIKERT CONFIG
    # ═══════════════════════════════════════════

    def _extract_inline_slider(self, text: str) -> Optional[Dict]:
        # [N: Label] -- [M: Label]
        m = re.search(
            r'\[(\d+)\s*:\s*([^\]]+)\]\s*[-—]+\s*(?:\[(\d+)\s*:\s*([^\]]+)\]\s*[-—]+\s*)?\[(\d+)\s*:\s*([^\]]+)\]',
            text)
        if m:
            mn, mx = int(m.group(1)), int(m.group(5))
            cfg = {'min': mn, 'max': mx, 'step': max(1, (mx - mn) // 10), 'unit': ''}
            labels = {str(mn): m.group(2).strip(), str(mx): m.group(6).strip()}
            if m.group(3):
                mid = int(m.group(3))
                labels[str(mid)] = m.group(4).strip()
                cfg['step'] = mid - mn if mid > mn else cfg['step']
            cfg['labels'] = labels
            return cfg

        # "N to M" or "N-M" in slider context
        if re.search(r'slider|scale of 0|from 0|depth|extent', text, re.I):
            rm = re.search(r'(\d+)\s*(?:to|-)\s*(\d+)', text)
            if rm:
                mn, mx = int(rm.group(1)), int(rm.group(2))
                if mx > mn and mx - mn > 5:
                    return {'min': mn, 'max': mx, 'step': max(1, (mx - mn) // 10), 'unit': ''}

        # "0 <-----> 100" pattern
        arrow = re.search(r'(\d+)\s*<[-=]+>\s*(\d+)', text)
        if arrow:
            mn, mx = int(arrow.group(1)), int(arrow.group(2))
            return {'min': mn, 'max': mx, 'step': max(1, (mx - mn) // 10), 'unit': ''}

        return None

    def _extract_inline_likert(self, text: str) -> Optional[Dict]:
        # "1 (Label) -- 2 -- 3 (Label) -- 4 -- 5 (Label)"
        # Find all "N (Label)" or just "N" separated by --
        labeled_points = re.findall(r'(\d)\s*(?:\(([^)]*)\))?', text)
        if labeled_points and len(labeled_points) >= 3:
            # Check if they form a sequential scale (1,2,3,4,5 etc.)
            nums = [int(n) for n, _ in labeled_points]
            if nums == list(range(nums[0], nums[-1] + 1)) and nums[-1] - nums[0] <= 10:
                labels = {}
                for n, lbl in labeled_points:
                    if lbl and lbl.strip():
                        labels[n] = lbl.strip()
                if labels:
                    return {'min': nums[0], 'max': nums[-1], 'step': 1, 'labels': labels}

        # "Scale: 1 (Label) -- 5 (Label)"
        if re.search(r'likert|scale|rate|maturity|score', text, re.I):
            rm = re.search(r'(\d)\s*(?:to|-)\s*(\d)', text)
            if rm:
                mn, mx = int(rm.group(1)), int(rm.group(2))
                if mx - mn <= 10:
                    labels = {}
                    lo = re.search(str(mn) + r'\s*[:\-=]?\s*\(?([A-Za-z/\s]+)\)?', text)
                    hi = re.search(str(mx) + r'\s*[:\-=]?\s*\(?([A-Za-z/\s]+)\)?', text)
                    if lo:
                        labels[str(mn)] = lo.group(1).strip()
                    if hi:
                        labels[str(mx)] = hi.group(1).strip()
                    return {'min': mn, 'max': mx, 'step': 1, 'labels': labels}

        return None

    def _infer_slider_config(self, label: str, text: str) -> Dict:
        c = (label + ' ' + text).lower()
        if 'fee' in c:
            return dict(self.slider_presets['fee'])
        if any(w in c for w in ['percentage', '%']):
            return dict(self.slider_presets['percentage'])
        if any(w in c for w in ['minutes', 'min', 'hours']):
            return dict(self.slider_presets['minutes'])
        if any(w in c for w in ['elo', 'rating']):
            return dict(self.slider_presets['elo'])
        if any(w in c for w in ['budget', 'cost', 'dollar', 'price']):
            return dict(self.slider_presets['dollar'])
        if any(w in c for w in ['sensitivity', 'aggressive']):
            return dict(self.slider_presets['sensitivity'])
        if any(w in c for w in ['ratio', 'vs.']):
            return dict(self.slider_presets['ratio'])
        return {'min': 0, 'max': 100, 'step': 1, 'unit': ''}

    def _infer_likert_config(self, label: str, text: str) -> Dict:
        c = (label + ' ' + text).lower()
        if 'maturity' in c or 'mature' in c or 'manual' in c:
            return {'min': 1, 'max': 5, 'step': 1,
                    'labels': {'1': 'Basic/Manual', '5': 'Fully Automated'}}
        if 'confidential' in c or 'privacy' in c:
            return {'min': 1, 'max': 5, 'step': 1,
                    'labels': {'1': 'Public', '5': 'Highly Confidential'}}
        return {'min': 1, 'max': 5, 'step': 1,
                'labels': {'1': 'Strongly Disagree', '5': 'Strongly Agree'}}

    def _infer_icon(self, text: str) -> str:
        t = text.lower()
        for keyword, icon in self.icon_mapping.items():
            if keyword in t:
                return icon
        return 'HelpCircle'

    # ═══════════════════════════════════════════
    # MANIFEST FORMAT (OBJ_N)
    # ═══════════════════════════════════════════

    def _parse_manifest_format(self, text: str) -> Dict[str, Any]:
        questions = []
        for m in re.finditer(r'OBJ_(\d+)\s*:\s*\{(.+?)\}', text, re.S):
            q_num = int(m.group(1))
            body = m.group(2)
            q_text = self._field(body, 'Q') or f'Question {q_num}'
            comp_raw = self._field(body, 'TYPE')
            opts_raw = self._field_array(body, 'OPTS') or self._field_array(body, 'RECO')
            min_v = self._field(body, 'MIN')
            max_v = self._field(body, 'MAX')
            range_v = self._field(body, 'RANGE')

            comp_type = self._map_type_string(comp_raw) if comp_raw else 'textarea'
            options = opts_raw or []

            q = {
                'id': f'q{q_num}', 'label': q_text, 'description': q_text,
                'icon': self._infer_icon(q_text), 'componentType': comp_type,
                'placeholder': 'Share your thoughts...', 'reasoning': '', 'required': True,
            }
            if options:
                q['options'] = options
            if comp_type == 'slider':
                cfg = {'min': 0, 'max': 100, 'step': 1, 'unit': ''}
                if min_v:
                    try:
                        cfg['min'] = int(min_v)
                    except ValueError:
                        pass
                if max_v:
                    try:
                        cfg['max'] = int(max_v)
                    except ValueError:
                        pass
                q['sliderConfig'] = cfg
            elif comp_type == 'likert':
                cfg = {'min': 1, 'max': 5, 'step': 1, 'labels': {'1': 'Low', '5': 'High'}}
                if range_v and '-' in range_v:
                    parts = range_v.split('-')
                    try:
                        cfg['min'] = int(parts[0].strip())
                        cfg['max'] = int(parts[1].strip())
                    except ValueError:
                        pass
                q['sliderConfig'] = cfg
            elif comp_type == 'textarea':
                q['minHeight'] = 120
            questions.append(q)
            self.stats[comp_type] += 1

        return {
            'clientName': 'Generated Canvas',
            'sections': [{'id': 'phase-1', 'title': 'Questionnaire', 'description': '',
                          'phase': 1, 'color': 'blue', 'questions': questions}],
            'metadata': {'generatedAt': 'auto', 'parserVersion': '7.0', 'stats': dict(self.stats)},
        }

    def _field(self, body: str, name: str) -> Optional[str]:
        m = re.search(rf'{name}\s*:\s*"([^"]+)"', body, re.I)
        if m:
            return m.group(1).strip()
        m2 = re.search(rf'{name}\s*:\s*([^,\}}\]\[]+)', body, re.I)
        if m2:
            val = m2.group(1).strip().strip('"')
            return val if val else None
        return None

    def _field_array(self, body: str, name: str) -> Optional[List[str]]:
        m = re.search(rf'{name}\s*:\s*\[([^\]]+)\]', body, re.I)
        if m:
            items = re.findall(r'"([^"]+)"', m.group(1))
            if items:
                return items
            return [x.strip().strip('"\'') for x in m.group(1).split(',') if x.strip()]
        return None

    # ═══════════════════════════════════════════
    # PROSE PARSING (unstructured text)
    # ═══════════════════════════════════════════

    def _parse_prose(self, text: str) -> List[Dict]:
        """Extract questions from unstructured prose/conversation."""
        questions = []

        # Clean filler words globally (keep "like" — used as a suggestion cue)
        clean_text = re.sub(r'\b(?:uh|um|basically)\b,?\s*', '', text, flags=re.I)
        clean_text = re.sub(r'\s+', ' ', clean_text).strip()

        # Split on sentence boundaries, and also on "and" connecting distinct requests
        # First split on standard sentence boundaries
        raw_chunks = re.split(r'(?<=[.!])\s+(?=[A-Z])|(?<=\?)\s+', clean_text)
        # Then split long compound sentences on " and " when both halves contain action cues
        chunks = []
        for rc in raw_chunks:
            if ' and ' in rc and len(rc) > 80:
                parts = rc.split(' and ', 1)
                action_cues = ['rate ', 'provide ', 'give us', 'let us know', 'tell us', 'need a', 'scale of']
                if any(c in parts[0].lower() for c in action_cues) and any(c in parts[1].lower() for c in action_cues):
                    chunks.append(parts[0].strip())
                    chunks.append(parts[1].strip())
                    continue
            chunks.append(rc)

        q_num = 0
        seen = set()

        for chunk in chunks:
            chunk = chunk.strip()
            if not chunk or len(chunk) < 15:
                continue

            has_q = '?' in chunk
            has_instr = any(p in chunk.lower() for p in [
                'give us', 'let us know', 'tell us', 'we need to know',
                'on a scale', 'rate ', 'provide a', 'provide the',
                'throw some', 'drop some', 'list some',
                'we need a date', 'we need a', 'need a date range',
            ])

            if not has_q and not has_instr:
                continue

            # Dedup
            sig = chunk[:40].lower()
            if sig in seen:
                continue
            seen.add(sig)

            q_num += 1
            label = self._prose_label(chunk)
            comp_type = self._detect_explicit_type(chunk) or self._infer_type_from_text(chunk.lower())
            options = []

            # Try to find inline options from "X or Y" patterns (simple binary)
            or_m = re.search(
                r'(?:is it|whether|are (?:you|we)|using|talking)\s+(?:just\s+)?(.+?)\s+or\s+(?:is it\s+)?(?:just\s+)?(.+?)(?:\?|,|\.|$)',
                chunk, re.I
            )
            if or_m:
                opt1 = or_m.group(1).strip().rstrip(',')
                opt2 = or_m.group(2).strip().rstrip('?.,')
                if len(opt1) < 50 and len(opt2) < 50:
                    options = [opt1, opt2]

            # Try "X, Y, or Z" comma lists
            if not options:
                list_m = re.search(r'(?:whether|is it|between)\s+(?:the\s+)?(.+?)(?:\?|$)', chunk, re.I)
                if list_m:
                    candidate = list_m.group(1)
                    items = re.split(r',\s*(?:or\s+)?|\s+or\s+', candidate)
                    items = [x.strip().rstrip('?.') for x in items if 1 < len(x.strip()) < 40]
                    if len(items) >= 2:
                        options = items

            if options and comp_type == 'textarea':
                comp_type = 'radio-card'

            self.stats[comp_type] += 1

            q = {
                'id': f'q{q_num}', 'label': label, 'description': chunk,
                'icon': self._infer_icon(label + ' ' + chunk),
                'componentType': comp_type,
                'placeholder': 'Share your thoughts...', 'reasoning': '', 'required': True,
            }
            if options and comp_type not in ('slider', 'likert', 'date-range'):
                q['options'] = options
            if comp_type == 'slider':
                q['sliderConfig'] = self._infer_slider_config(label, chunk)
            elif comp_type == 'likert':
                q['sliderConfig'] = self._infer_likert_config(label, chunk)
            elif comp_type == 'textarea':
                q['minHeight'] = 120
            elif comp_type == 'tagify':
                # Extract suggestions from "like X or Y" or "e.g., X, Y"
                eg = re.search(r'(?:like|e\.g\.,?|such as)\s+(.+?)(?:\.|$)', chunk, re.I)
                if eg:
                    items = re.split(r',\s*(?:or\s+)?|\s+or\s+', eg.group(1))
                    noise = {'whatever', 'anything', 'something', 'stuff', 'etc'}
                    items = [x.strip().rstrip('?.') for x in items if len(x.strip()) > 1 and x.strip().lower() not in noise]
                    if items:
                        q['options'] = items
            questions.append(q)

        return questions

    def _prose_label(self, text: str) -> str:
        """Generate a clean, meaningful label from prose text."""
        clean = text.rstrip('?').strip()

        # If there's a clear topic pattern: "about X" or "regarding X"
        topic_m = re.search(r'(?:about|regarding|on|for)\s+(?:the\s+)?(?:your\s+)?(.+?)(?:\?|,|\.|\s*[-—]|$)', clean, re.I)
        if topic_m:
            topic = topic_m.group(1).strip()
            if 5 < len(topic) < 50:
                return topic.title()

        # Try to extract the subject being asked about
        subject_m = re.search(r'(?:how|what|which|where|when)\s+(?:do you|does your|is your|are your|is the)\s+(.+?)(?:\?|$)', clean, re.I)
        if subject_m:
            subj = subject_m.group(1).strip().rstrip('?')
            if len(subj) < 50:
                return subj.title()

        # Fall back to keyword extraction
        return self._label_from_text(clean)

    # ── Self-Learning ──

    def generate_feedback(self, canvas_id: str, corrections: List[Dict]) -> Dict:
        learned = {'component_overrides': {}, 'icon_overrides': {}, 'slider_presets': {}}
        for c in corrections:
            field = c.get('field')
            if field == 'componentType':
                for w in c.get('label', '').lower().split():
                    if len(w) > 3:
                        learned['component_overrides'][w] = c['new']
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

import re
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

logger = logging.getLogger(__name__)


class StrategyCanvasParser:
    """
    Self-learning parser v5.0 — Handles ANY text format:
      - Structured (Phase/Context/Question/Options/Reasoning)
      - Semi-structured (markdown headers, bold, bullets)
      - Unstructured (prose, conversation, transcripts)
      - Shorthand (dev notes, key-value, manifest)
      - Hybrid (mix of all above)

    Supported component types:
      textarea, radio-card, multi-select, tagify, slider, likert, dropdown, date-range
    """

    def __init__(self, learned_rules: Optional[Dict] = None):
        # ── Explicit type annotations the user might write ──
        self.explicit_type_patterns = [
            # "Options (radio-card):", "Options (multi-select):"
            (re.compile(r'\(?(?:radio[- ]?card|radio[- ]?buttons?|single[- ]?select(?:ion)?|radio)\)?', re.I), 'radio-card'),
            (re.compile(r'\(?(?:multi[- ]?select|checkboxes?|check[- ]?all|multiple[- ]?select(?:ion)?)\)?', re.I), 'multi-select'),
            (re.compile(r'\(?(?:tagify|tags?(?:\s*/\s*chips)?|chips?|tag[- ]?input)\)?', re.I), 'tagify'),
            (re.compile(r'\(?(?:slider|range[- ]?slider|linear[- ]?slider|stepped[- ]?slider|numerical[- ]?slider)\)?', re.I), 'slider'),
            (re.compile(r'\(?(?:likert|likert[- ]?scale)\)?', re.I), 'likert'),
            (re.compile(r'\(?(?:date[- ]?range|date[- ]?range[- ]?picker|duration[- ]?picker)\)?', re.I), 'date-range'),
            (re.compile(r'\(?(?:dropdown|dropdown[- ]?menu|select[- ]?menu)\)?', re.I), 'dropdown'),
            (re.compile(r'\(?(?:textarea|text[- ]?area|free[- ]?text|open[- ]?text)\)?', re.I), 'textarea'),
        ]

        # ── Natural language cues for component inference ──
        self.nl_cues = {
            'radio-card': [
                'pick one', 'choose one', 'select one', 'is it', 'which one',
                'single choice', 'one of the following',
            ],
            'multi-select': [
                'select all', 'all that apply', 'check all', 'which of the following',
                'check the boxes', 'multiple', 'check that apply',
            ],
            'tagify': [
                'list the', 'list some', 'tag', 'tags', 'chips',
                'drop some tags', 'throw some tags', 'name the', 'name some',
                'identify the', 'specify', 'input tags', 'suggest',
                'keywords', 'key words', 'wishlist', 'wish list',
                'features you want', 'modules you want', 'requirements',
            ],
            'slider': [
                'on a scale of 0', 'scale of 0', 'from 0 to',
                'depth', 'how deep', 'how much', 'how many',
                'to what extent', 'percentage', 'budget', 'cost',
                'projected', 'average', 'maximum', 'minimum',
                'threshold', 'tolerance',
            ],
            'likert': [
                'rate your', 'rate the', 'rate from', 'on a scale of 1',
                'scale of 1', 'from 1 to', '1 to 5', '1-5',
                'maturity', 'score from', 'how mature',
            ],
            'date-range': [
                'date range', 'date-range', 'start date', 'end date',
                'when do you', 'when is', 'target window', 'target duration',
                'delivery window', 'project window', 'timeline for',
                'deployment schedule', 'dates for', 'phase 1 dates',
                'give us a date',
            ],
            'dropdown': [
                'choose from', 'select from', 'pick from', 'select the model',
                'preferred model', 'engagement model', 'engagement type',
                'choose one:', 'select one:',
            ],
        }

        # ── Slider config presets ──
        self.slider_presets = {
            'percentage': {'min': 0, 'max': 100, 'step': 5, 'unit': '%'},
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
                'minLabel': '0%', 'maxLabel': '100%'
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
            'elo': 'BarChart3', 'rating': 'BarChart3',
            'challenges': 'AlertTriangle', 'constraints': 'AlertTriangle',
            'hurdles': 'AlertTriangle', 'risk': 'AlertTriangle', 'fraud': 'AlertTriangle',
            'churn': 'AlertTriangle', 'red flag': 'AlertTriangle',
            'persona': 'User', 'target': 'Users', 'demographic': 'Users',
            'fan': 'Users', 'community': 'Users', 'client': 'Users',
            'experience': 'Monitor', 'ux': 'Monitor', 'interface': 'Monitor',
            'platform': 'Monitor', 'app': 'Monitor',
            'protocol': 'ShieldCheck', 'truth': 'ShieldCheck', 'trust': 'ShieldCheck',
            'anti-cheat': 'ShieldCheck', 'security': 'ShieldCheck', 'pii': 'ShieldCheck',
            'masking': 'ShieldCheck', 'encryption': 'ShieldCheck', 'zero trust': 'ShieldCheck',
            'inspired': 'Lightbulb', 'examples': 'Lightbulb', 'admire': 'Lightbulb',
            'aha': 'Lightbulb', 'insight': 'Lightbulb',
            'mapping': 'Database', 'data': 'Database', 'pipeline': 'Database',
            'warehouse': 'Database', 'streaming': 'Database',
            'audit': 'FileText', 'workflow': 'FileText', 'reporting': 'FileText',
            'compliance': 'FileText', 'regulatory': 'FileText',
            'external': 'Globe', 'api': 'Globe', 'integration': 'Globe',
            'pos': 'Globe', 'third-party': 'Globe', 'ecosystem': 'Globe',
            'readiness': 'HardDrive', 'quality': 'HardDrive',
            'tech stack': 'Server', 'infrastructure': 'Server', 'scale': 'Server',
            'hardware': 'Server', 'engine': 'Server', 'load': 'Server',
            'traffic': 'Server', 'scaling': 'Server', 'auto-scaling': 'Server',
            'partnership': 'MessageSquare', 'expectations': 'MessageSquare',
            'charter': 'MessageSquare', 'contract': 'MessageSquare',
            'engagement': 'Heart', 'retention': 'Heart', 'loyalty': 'Heart',
            'collaboration': 'Heart', 'model': 'Heart',
            'learning': 'BookOpen', 'curriculum': 'BookOpen', 'content': 'BookOpen',
            'masterclass': 'BookOpen', 'training': 'BookOpen',
            'delivery': 'Truck', 'logistics': 'Truck', 'last mile': 'Truck',
            'tracking': 'Truck', 'route': 'Truck',
            'fuel': 'Flame', 'emission': 'Flame', 'green': 'Leaf',
            'sustainability': 'Leaf',
            'privacy': 'Lock', 'confidential': 'Lock', 'sensitivity': 'Lock',
            'market': 'Store', 'region': 'MapPin', 'expansion': 'MapPin',
            'demand': 'TrendingUp',
            'seasonality': 'Calendar', 'peak': 'Calendar', 'window': 'Calendar',
            'lifecycle': 'Calendar', 'launch': 'Calendar', 'timeline': 'Calendar',
            'schedule': 'Calendar', 'roadmap': 'Calendar', 'dates': 'Calendar',
            'speed': 'Gauge', 'optimization': 'Gauge', 'operational': 'Gauge',
            'deploy': 'Rocket', 'mvp': 'Rocket', 'release': 'Rocket',
            'feature': 'Layers', 'module': 'Layers', 'product': 'Layers',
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
                # Add to nl_cues
                if comp_type not in self.nl_cues:
                    self.nl_cues[comp_type] = []
                self.nl_cues[comp_type].append(keyword.lower())
        if 'slider_presets' in rules:
            self.slider_presets.update(rules['slider_presets'])

    # ═══════════════════════════════════════════════════════
    #  PRE-PROCESSING
    # ═══════════════════════════════════════════════════════

    def _preprocess(self, raw: str) -> str:
        """Normalize markdown, bold markers, smart quotes, and whitespace."""
        text = raw.strip()
        # Remove markdown bold/italic
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        # Remove markdown header hashes but keep the text
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        # Normalize dashes
        text = text.replace('\u2014', '--').replace('\u2013', '-')
        # Normalize smart quotes
        text = text.replace('\u201c', '"').replace('\u201d', '"')
        text = text.replace('\u2018', "'").replace('\u2019', "'")
        # Normalize bullet markers
        text = re.sub(r'^\s*[\u2022\u2023\u25E6\u2043\u2219]\s+', '- ', text, flags=re.MULTILINE)
        return text

    # ═══════════════════════════════════════════════════════
    #  FORMAT DETECTION
    # ═══════════════════════════════════════════════════════

    def _detect_format(self, text: str) -> str:
        """Detect which format the text is in."""
        # OBJ_N format
        if re.search(r'OBJ_\d+\s*:', text):
            return 'manifest'

        # Structured: "Phase N:" or "Phase: Title"
        if re.search(r'(?:^|\n)\s*Phase\s+\d+\s*:', text, re.I):
            return 'structured'

        # Semi-structured: has numbered questions with component hints
        if re.search(r'(?:^|\n)\s*\d+\.\s+', text) and re.search(r'(?:Type|Component|Options)\s*[\(:]', text, re.I):
            return 'semi-structured'

        # Numbered questions at all
        if re.search(r'(?:^|\n)\s*\d+\.\s+', text):
            return 'numbered'

        # Prose / conversational
        if len(text) > 200 and text.count('?') >= 2:
            return 'prose'

        # Shorthand
        if re.search(r'(?:Radio|Multi|Slider|Likert|Tagify|Dropdown|Date)', text, re.I):
            return 'shorthand'

        return 'generic'

    # ═══════════════════════════════════════════════════════
    #  SECTION / PHASE DETECTION
    # ═══════════════════════════════════════════════════════

    def _extract_sections(self, text: str) -> List[Dict]:
        """Extract phase/section boundaries from text. Returns list of {title, description, content, phase_num}."""
        sections = []

        # Pattern 1: "Phase N: Title"
        phase_pat = re.compile(r'(?:^|\n)\s*Phase\s+(\d+)\s*:\s*(.+?)(?:\s*\(.*?\))?\s*(?:\n|$)', re.I)
        matches = list(phase_pat.finditer(text))

        if matches:
            for i, m in enumerate(matches):
                start = m.end()
                end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
                content = text[start:end].strip()
                # Extract context/description
                desc = ''
                ctx_m = re.match(r'(?:Context\s*:\s*)(.+?)(?=\n\n|\n\d+\.|\n[A-Z])', content, re.I | re.S)
                if ctx_m:
                    desc = ctx_m.group(1).strip()
                sections.append({
                    'phase_num': int(m.group(1)),
                    'title': m.group(2).strip(),
                    'description': desc,
                    'content': content,
                })
            return sections

        # Pattern 2: Section-like headers on their own line with only a title (no question text)
        # Must be standalone lines that clearly serve as headers, not "Label: question text" lines
        header_pat = re.compile(
            r'^(?:Phase\s*:\s*)?([A-Z][A-Za-z &,/\-]{5,60})\s*$',
            re.M
        )
        header_matches = list(header_pat.finditer(text))
        # Filter: must not contain question words, colons followed by lots of text, etc.
        valid_headers = []
        for hm in header_matches:
            title = hm.group(1).strip()
            # Reject if it looks like a question or instruction
            if '?' in title or title.endswith('.') or title.endswith(','):
                continue
            # Reject if line after it is empty (probably not a section header)
            pos = hm.end()
            remaining = text[pos:pos+200].strip()
            # Must be followed by some content
            if not remaining:
                continue
            valid_headers.append(hm)

        if len(valid_headers) >= 2:
            for i, hm in enumerate(valid_headers):
                start = hm.end()
                end = valid_headers[i + 1].start() if i + 1 < len(valid_headers) else len(text)
                content = text[start:end].strip()
                sections.append({
                    'phase_num': i + 1,
                    'title': hm.group(1).strip(),
                    'description': '',
                    'content': content,
                })
            return sections

        # No sections found — single section
        return [{'phase_num': 1, 'title': 'Questionnaire', 'description': '', 'content': text}]

    # ═══════════════════════════════════════════════════════
    #  QUESTION EXTRACTION
    # ═══════════════════════════════════════════════════════

    def _extract_questions_from_section(self, content: str, global_q_counter: int) -> Tuple[List[Dict], int]:
        """Extract questions from section content. Returns (questions, updated_counter)."""
        fmt = self._detect_format(content)

        if fmt == 'manifest':
            return self._parse_manifest(content, global_q_counter)

        if fmt == 'prose':
            return self._parse_prose(content, global_q_counter)

        # For structured, semi-structured, numbered, shorthand, generic
        return self._parse_numbered(content, global_q_counter)

    def _parse_numbered(self, content: str, counter: int) -> Tuple[List[Dict], int]:
        """Parse content with numbered questions (most common format)."""
        questions = []

        # Match numbered items: "1.", "2.", "**1.", etc.
        q_pattern = re.compile(
            r'(?:^|\n)\s*(\d+)\.\s+(.+?)(?=\n\s*\d+\.\s|\nOBJ_|\Z)',
            re.S
        )

        for m in q_pattern.finditer(content):
            q_num = int(m.group(1))
            q_block = m.group(2).strip()
            q_obj = self._parse_question_block(q_block, q_num)
            if q_obj:
                questions.append(q_obj)

        # If no numbered questions found, try bullet-based or line-based
        if not questions:
            questions, counter = self._parse_freeform_lines(content, counter)
        else:
            counter = max(counter, max(q['_num'] for q in questions) if questions else counter)

        # Clean up internal _num field and assign proper IDs
        for q in questions:
            q.pop('_num', None)

        return questions, counter

    def _parse_manifest(self, content: str, counter: int) -> Tuple[List[Dict], int]:
        """Parse OBJ_N: {...} format."""
        questions = []
        obj_pat = re.compile(r'OBJ_(\d+)\s*:\s*\{(.+?)\}', re.S)
        for m in obj_pat.finditer(content):
            q_num = int(m.group(1))
            body = m.group(2)
            # Extract fields
            q_text = self._extract_field(body, 'Q')
            comp_type = self._extract_field(body, 'TYPE')
            opts_raw = self._extract_field(body, 'OPTS') or self._extract_field(body, 'RECO')
            min_val = self._extract_field(body, 'MIN')
            max_val = self._extract_field(body, 'MAX')
            range_raw = self._extract_field(body, 'RANGE')

            # Parse options from JSON-like array
            options = self._parse_inline_array(opts_raw) if opts_raw else []

            # Map component type
            mapped_type = self._map_explicit_type(comp_type) if comp_type else 'textarea'

            q_obj = {
                'id': f'q{q_num}',
                'label': q_text or f'Question {q_num}',
                'description': q_text or '',
                'icon': self.infer_icon(q_text or ''),
                'componentType': mapped_type,
                'placeholder': f'Share your thoughts...',
                'reasoning': '',
                'required': True,
            }

            if options:
                q_obj['options'] = options

            if mapped_type == 'slider':
                cfg = {'min': 0, 'max': 100, 'step': 1, 'unit': ''}
                if min_val:
                    try: cfg['min'] = int(min_val)
                    except: pass
                if max_val:
                    try: cfg['max'] = int(max_val)
                    except: pass
                q_obj['sliderConfig'] = cfg
            elif mapped_type == 'likert':
                cfg = {'min': 1, 'max': 5, 'step': 1, 'labels': {'1': 'Low', '5': 'High'}}
                if range_raw:
                    parts = range_raw.split('-')
                    if len(parts) == 2:
                        try:
                            cfg['min'] = int(parts[0].strip())
                            cfg['max'] = int(parts[1].strip())
                        except: pass
                q_obj['sliderConfig'] = cfg
            elif mapped_type == 'textarea':
                q_obj['minHeight'] = 120

            questions.append(q_obj)
            counter = max(counter, q_num)

        return questions, counter

    def _parse_prose(self, content: str, counter: int) -> Tuple[List[Dict], int]:
        """Extract questions from unstructured prose/conversation."""
        questions = []
        seen_topics = set()

        # Split on sentence boundaries
        sentences = re.split(r'(?<=[.!?])\s+', content)

        # Group related sentences into question blocks
        blocks = []
        current_block = []

        for sent in sentences:
            sent = sent.strip()
            if not sent:
                continue

            has_question = '?' in sent
            has_instruction = any(p in sent.lower() for p in [
                'give us', 'let us know', 'tell us', 'we need to know',
                'we also need', 'we want to know', 'on a scale', 'rate ',
            ])

            if has_question or has_instruction:
                if current_block:
                    blocks.append(' '.join(current_block))
                    current_block = []
                current_block.append(sent)
            elif current_block:
                current_block.append(sent)

        if current_block:
            blocks.append(' '.join(current_block))

        for block_text in blocks:
            # Deduplicate by checking key topic words
            topic_words = set(w.lower() for w in re.findall(r'\b[a-z]{4,}\b', block_text.lower())
                            if w not in {'that', 'this', 'with', 'from', 'they', 'your',
                                        'have', 'been', 'were', 'also', 'like', 'just',
                                        'basically', 'still', 'doing', 'about', 'some'})
            sig = frozenset(list(topic_words)[:5])
            if sig in seen_topics:
                continue
            seen_topics.add(sig)

            counter += 1
            label = self._extract_label_from_sentence(block_text)
            comp_type = self._infer_type_from_text(block_text, '')
            options = self._extract_inline_options(block_text)

            # Also check for "X or Y" patterns as radio options
            if not options:
                or_match = re.findall(r'\b(\w[\w\s-]{2,20})\b', block_text)

            q_obj = {
                'id': f'q{counter}',
                'label': label,
                'description': block_text.strip(),
                'icon': self.infer_icon(label),
                'componentType': comp_type,
                'placeholder': f'Share your thoughts...',
                'reasoning': '',
                'required': True,
            }

            if options:
                q_obj['options'] = options
                if comp_type == 'textarea':
                    q_obj['componentType'] = 'radio-card' if len(options) <= 5 else 'multi-select'

            self._apply_type_config(q_obj)
            questions.append(q_obj)

        return questions, counter

    def _parse_freeform_lines(self, content: str, counter: int) -> Tuple[List[Dict], int]:
        """Parse non-numbered lines that look like questions (Label: text format or question lines)."""
        questions = []
        lines = content.strip().split('\n')

        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if not line or len(line) < 5:
                i += 1
                continue

            # Check if this line is a "Label: question/instruction" pattern
            colon_match = re.match(r'^([A-Za-z][A-Za-z &/\-]{1,50}):\s+(.+)', line)
            has_question_mark = '?' in line
            has_colon_label = colon_match is not None

            if has_colon_label or has_question_mark:
                # Gather context (following lines until next question)
                context_lines = []
                j = i + 1
                while j < len(lines):
                    next_line = lines[j].strip()
                    if not next_line:
                        j += 1
                        continue
                    # Check if next line is a new question (has colon label or question mark)
                    if re.match(r'^[A-Za-z][A-Za-z &/\-]{1,50}:\s+', next_line):
                        break
                    if re.match(r'^\d+\.', next_line):
                        break
                    context_lines.append(next_line)
                    j += 1

                context = '\n'.join(context_lines)
                counter += 1

                if has_colon_label:
                    label = colon_match.group(1).strip()
                    desc = colon_match.group(2).strip()
                else:
                    label = self._extract_label_from_sentence(line)
                    desc = line.rstrip('?').strip()

                combined = line + ' ' + context
                # First try explicit type detection
                comp_type = self._detect_explicit_type(combined)
                if not comp_type:
                    # Then check for options to decide type
                    options = self._extract_options_from_block(combined)
                    if options:
                        comp_type = self._infer_type_with_options(combined.lower(), options)
                    else:
                        comp_type = self._infer_type_from_text(combined, context)
                else:
                    options = self._extract_options_from_block(combined)

                # Also try to extract inline options from the line itself
                if not options:
                    options = self._extract_inline_options(combined)
                    # Check for bracket-style inline options: [Item1, Item2, Item3]
                    bracket_match = re.search(r'\[([^\]]+)\]', combined)
                    if bracket_match:
                        inner = bracket_match.group(1)
                        if not re.search(r'\d+\s*:', inner):  # Not a slider range
                            items = [x.strip().strip('"\'') for x in inner.split(',') if x.strip()]
                            if len(items) >= 2:
                                options = items

                # Inline parenthesized options: "(Auto-scale, Static, Serverless)"
                if not options:
                    paren_match = re.search(r'\((?:for:\s*)?([^)]+,\s*[^)]+)\)', combined)
                    if paren_match:
                        items = [x.strip() for x in paren_match.group(1).split(',') if x.strip()]
                        if len(items) >= 2:
                            options = items

                # If we found options but type was textarea, upgrade
                if options and comp_type == 'textarea':
                    comp_type = self._infer_type_with_options(combined.lower(), options)

                self.stats[comp_type] += 1

                q_obj = {
                    'id': f'q{counter}',
                    'label': label,
                    'description': desc,
                    'icon': self.infer_icon(label + ' ' + desc),
                    'componentType': comp_type,
                    'placeholder': f'Share your thoughts on {label.lower()}...',
                    'reasoning': '',
                    'required': True,
                }

                if options:
                    q_obj['options'] = options

                # Extract tagify suggestions
                tagify_sugg = self._extract_tagify_suggestions(combined)
                if tagify_sugg:
                    q_obj['options'] = tagify_sugg
                    if comp_type == 'textarea':
                        q_obj['componentType'] = 'tagify'
                        comp_type = 'tagify'

                # Extract slider config
                if comp_type == 'slider':
                    slider_cfg = self._extract_inline_slider(combined)
                    q_obj['sliderConfig'] = slider_cfg or self._infer_slider_config(label, desc)

                self._apply_type_config(q_obj)
                questions.append(q_obj)
                i = j
            else:
                i += 1

        return questions, counter

    # ═══════════════════════════════════════════════════════
    #  QUESTION BLOCK PARSING (single numbered question)
    # ═══════════════════════════════════════════════════════

    def _parse_question_block(self, block: str, q_num: int) -> Optional[Dict]:
        """Parse a single question block (everything after 'N. ')."""
        if not block.strip():
            return None

        lines = block.strip().split('\n')
        first_line = lines[0].strip()

        # Extract label and description from first line
        label, description = self._split_label_desc(first_line)

        # Gather the rest as context
        rest = '\n'.join(lines[1:]) if len(lines) > 1 else ''

        # Extract reasoning
        reasoning = ''
        r_match = re.search(r'Reasoning\s*:\s*(.+?)(?=\n\n|\n\d+\.|\Z)', rest, re.I | re.S)
        if r_match:
            reasoning = r_match.group(1).strip()

        # Extract explicit component type
        comp_type = self._detect_explicit_type(block)

        # Extract options
        options = self._extract_options_from_block(block)

        # Extract slider range if inline
        slider_cfg = self._extract_inline_slider(block)

        # Extract likert config if inline
        likert_cfg = self._extract_inline_likert(block)

        # Extract tagify suggestions
        tagify_suggestions = self._extract_tagify_suggestions(block)

        # If no explicit type, infer from text + options
        if not comp_type:
            combined_text = block.lower()
            if tagify_suggestions:
                comp_type = 'tagify'
            elif slider_cfg:
                comp_type = 'slider'
            elif likert_cfg:
                comp_type = 'likert'
            elif options:
                comp_type = self._infer_type_with_options(combined_text, options)
            else:
                comp_type = self._infer_type_from_text(combined_text, rest)

        self.stats[comp_type] += 1

        q_obj = {
            'id': f'q{q_num}',
            '_num': q_num,
            'label': label,
            'description': description,
            'icon': self.infer_icon(label + ' ' + description),
            'componentType': comp_type,
            'placeholder': f'Share your thoughts on {label.lower()}...',
            'reasoning': reasoning,
            'required': True,
        }

        # Options
        if tagify_suggestions:
            q_obj['options'] = tagify_suggestions
            q_obj['placeholder'] = f'Type and press Enter to add {label.lower()}...'
        elif options:
            q_obj['options'] = options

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

    # ═══════════════════════════════════════════════════════
    #  TYPE DETECTION HELPERS
    # ═══════════════════════════════════════════════════════

    def _detect_explicit_type(self, text: str) -> Optional[str]:
        """Detect explicitly stated component type in the text."""
        # Pattern: "Type: radio-card", "Component: slider", "Options (radio-card):"
        type_patterns = [
            re.compile(r'(?:Type|Component)\s*:\s*(\S+)', re.I),
            re.compile(r'Options?\s*\(([^)]+)\)\s*:', re.I),
            re.compile(r'\((?:Use\s+)?([a-z][a-z\-]+)\)', re.I),
        ]

        for pat in type_patterns:
            m = pat.search(text)
            if m:
                raw = m.group(1).strip()
                mapped = self._map_explicit_type(raw)
                if mapped:
                    return mapped

        # Also check for "Response Type: ..."
        rt_match = re.search(r'Response\s*Type\s*:?\s*(.+?)(?:\n|$)', text, re.I)
        if rt_match:
            raw = rt_match.group(1).strip()
            mapped = self._map_explicit_type(raw)
            if mapped:
                return mapped

        # Check for standalone component type names in the text
        # e.g., "Radio-card [...]", "Slider 0-100", "Likert 1-5", "Date-range [...]"
        standalone_pat = re.compile(
            r'\b(radio[- ]?card|multi[- ]?select|tagify|slider|likert|date[- ]?range|dropdown)\b',
            re.I
        )
        m = standalone_pat.search(text)
        if m:
            mapped = self._map_explicit_type(m.group(1))
            if mapped:
                return mapped

        return None

    def _map_explicit_type(self, raw: str) -> Optional[str]:
        """Map a raw type string to a known component type."""
        raw_lower = raw.lower().strip()

        # Direct match
        direct_map = {
            'radio-card': 'radio-card', 'radio': 'radio-card', 'radio-buttons': 'radio-card',
            'radio card': 'radio-card', 'radio buttons': 'radio-card',
            'single-select': 'radio-card', 'single select': 'radio-card',
            'multi-select': 'multi-select', 'multi select': 'multi-select',
            'multiselect': 'multi-select', 'checkboxes': 'multi-select',
            'checkbox': 'multi-select', 'multiple': 'multi-select',
            'tagify': 'tagify', 'tags': 'tagify', 'tag-input': 'tagify',
            'tag input': 'tagify', 'chips': 'tagify',
            'slider': 'slider', 'range-slider': 'slider', 'range slider': 'slider',
            'likert': 'likert', 'likert-scale': 'likert', 'likert scale': 'likert',
            'date-range': 'date-range', 'date range': 'date-range', 'daterange': 'date-range',
            'date-range-picker': 'date-range', 'date range picker': 'date-range',
            'dropdown': 'dropdown', 'select': 'dropdown', 'dropdown-menu': 'dropdown',
            'textarea': 'textarea', 'text': 'textarea', 'free-text': 'textarea',
        }
        if raw_lower in direct_map:
            return direct_map[raw_lower]

        # Pattern match
        for pat, comp_type in self.explicit_type_patterns:
            if pat.search(raw):
                return comp_type

        return None

    def _infer_type_with_options(self, text: str, options: List[str]) -> str:
        """When we have options, decide the component type."""
        text_lower = text.lower()

        # Check for explicit multi-select cues
        multi_cues = ['select all', 'all that apply', 'multiple', 'check all',
                      'multi-select', 'checkboxes', 'check the boxes']
        if any(c in text_lower for c in multi_cues):
            return 'multi-select'

        # Check for dropdown cues
        dropdown_cues = ['dropdown', 'select from a dropdown', 'choose from a list']
        if any(c in text_lower for c in dropdown_cues):
            return 'dropdown'

        # Check for tagify cues
        tagify_cues = ['tagify', 'tags', 'tag', 'chips']
        if any(c in text_lower for c in tagify_cues):
            return 'tagify'

        # Default: radio-card for <= 6 options, multi-select for > 6
        if len(options) <= 6:
            return 'radio-card'
        return 'multi-select'

    def _infer_type_from_text(self, text: str, context: str) -> str:
        """Infer component type from natural language when no options present."""
        combined = (text + ' ' + context).lower()

        # Check each NL cue category (order matters — more specific first)
        for comp_type in ['date-range', 'likert', 'slider', 'tagify', 'dropdown', 'multi-select', 'radio-card']:
            cues = self.nl_cues.get(comp_type, [])
            if any(cue in combined for cue in cues):
                return comp_type

        return 'textarea'

    # ═══════════════════════════════════════════════════════
    #  OPTIONS EXTRACTION
    # ═══════════════════════════════════════════════════════

    def _extract_options_from_block(self, block: str) -> List[str]:
        """Extract options from various formats."""
        options = []

        # 1. "Options (type):" or "Options:" followed by bullets
        opt_match = re.search(
            r'Options?\s*(?:\([^)]*\))?\s*:\s*\n((?:\s*[-*\u2022]\s*.+\n?)+)',
            block, re.I
        )
        if opt_match:
            for line in opt_match.group(1).split('\n'):
                cleaned = re.sub(r'^[\s\-*\u2022]+', '', line).strip()
                # Remove leading "A)" or "(A)" prefix
                cleaned = re.sub(r'^\(?[A-Z]\)\s*', '', cleaned)
                if cleaned:
                    options.append(cleaned)
            return options

        # 2. "Options (type):" followed by "* A) text" style
        opt_match2 = re.search(
            r'Options?\s*(?:\([^)]*\))?\s*:\s*\n((?:\s*\*\s*.+\n?)+)',
            block, re.I
        )
        if opt_match2:
            for line in opt_match2.group(1).split('\n'):
                cleaned = re.sub(r'^\s*\*\s*', '', line).strip()
                cleaned = re.sub(r'^\(?[A-Z]\)\s*', '', cleaned)
                if cleaned:
                    options.append(cleaned)
            return options

        # 3. Inline A) B) C) D) pattern
        abc_options = re.findall(
            r'(?:^|\s)\(?([A-Z])\)\s*([^A-Z\n(]+?)(?=\s*\(?[A-Z]\)|\n|$)',
            block, re.M
        )
        if abc_options:
            for letter, text in abc_options:
                cleaned = text.strip().rstrip(',.')
                if cleaned and len(cleaned) > 1:
                    options.append(cleaned)
            if options:
                return options

        # 4. Comma-separated after colon pattern: "Options: Item1, Item2, Item3"
        comma_match = re.search(
            r'Options?\s*(?:\([^)]*\))?\s*:\s*([^\n]+)',
            block, re.I
        )
        if comma_match:
            items = comma_match.group(1).split(',')
            for item in items:
                cleaned = item.strip().strip('.')
                if cleaned and len(cleaned) > 1:
                    options.append(cleaned)
            if len(options) >= 2:
                return options

        # 5. Bracket-separated: [Auto-scaling, Static, Serverless, Manual]
        bracket_match = re.search(r'\[([^\]]+)\]', block)
        if bracket_match:
            inner = bracket_match.group(1)
            # Check if it's a slider range pattern like "0: No Integration"
            if re.search(r'\d+\s*:', inner):
                return []  # This is a slider range, not options
            items = inner.split(',')
            for item in items:
                cleaned = item.strip().strip('"\'')
                if cleaned and len(cleaned) > 1:
                    options.append(cleaned)
            if len(options) >= 2:
                return options

        return options

    def _extract_inline_options(self, text: str) -> List[str]:
        """Extract options from inline text (prose format)."""
        options = []

        # "is it X or Y" pattern
        or_match = re.search(r'(?:is it|whether)\s+(.+?)\s+or\s+(.+?)(?:\?|,|$)', text, re.I)
        if or_match:
            options.append(or_match.group(1).strip())
            options.append(or_match.group(2).strip())
            return options

        # "like X, Y, or Z" pattern
        like_match = re.search(r'(?:like|such as|e\.g\.,?)\s+(.+?)(?:\?|$)', text, re.I)
        if like_match:
            items_text = like_match.group(1)
            items = re.split(r',\s*(?:or\s+)?|\s+or\s+', items_text)
            for item in items:
                cleaned = item.strip().strip('"\'')
                if cleaned and len(cleaned) > 1:
                    options.append(cleaned)

        return options

    def _extract_tagify_suggestions(self, block: str) -> List[str]:
        """Extract tagify suggestions from [Suggestions: "a", "b"] or similar."""
        suggestions = []

        # [Suggestions: "item1", "item2"]
        sugg_match = re.search(r'\[Suggestions?\s*:\s*(.+?)\]', block, re.I)
        if sugg_match:
            inner = sugg_match.group(1)
            items = re.findall(r'"([^"]+)"', inner)
            if items:
                return items
            # Try comma-separated without quotes
            items = inner.split(',')
            for item in items:
                cleaned = item.strip().strip('"\'')
                if cleaned:
                    suggestions.append(cleaned)
            return suggestions

        # "e.g., X, Y, Z" pattern with tagify context
        if re.search(r'tagify|tags?|chips?', block, re.I):
            eg_match = re.search(r'(?:e\.g\.,?|suggestions?:?|like)\s+(.+?)(?:\n|\)|$)', block, re.I)
            if eg_match:
                inner = eg_match.group(1)
                items = re.split(r',\s*(?:or\s+)?', inner)
                for item in items:
                    cleaned = item.strip().strip('"\'').strip('.')
                    if cleaned and len(cleaned) > 1:
                        suggestions.append(cleaned)

        return suggestions

    # ═══════════════════════════════════════════════════════
    #  SLIDER & LIKERT CONFIG EXTRACTION
    # ═══════════════════════════════════════════════════════

    def _extract_inline_slider(self, block: str) -> Optional[Dict]:
        """Extract slider config from inline notation like [0: Label] -- [100: Label]."""
        # Pattern: [N: Label] -- [M: Label]
        range_match = re.search(
            r'\[(\d+)\s*:\s*([^\]]+)\]\s*[-—]+\s*(?:\[(\d+)\s*:\s*([^\]]+)\]\s*[-—]+\s*)?\[(\d+)\s*:\s*([^\]]+)\]',
            block
        )
        if range_match:
            min_val = int(range_match.group(1))
            max_val = int(range_match.group(5))
            cfg = {'min': min_val, 'max': max_val, 'step': 1, 'unit': ''}
            labels = {}
            labels[str(min_val)] = range_match.group(2).strip()
            labels[str(max_val)] = range_match.group(6).strip()
            if range_match.group(3):
                mid_val = int(range_match.group(3))
                labels[str(mid_val)] = range_match.group(4).strip()
                cfg['step'] = mid_val - min_val if mid_val > min_val else 1
            if labels:
                cfg['labels'] = labels
            return cfg

        # Pattern: "0 to 100", "from 0 to 100"
        simple_range = re.search(r'(?:from\s+)?(\d+)\s+(?:to|-)\s+(\d+)', block)
        if simple_range and re.search(r'slider|scale|range|depth|extent', block, re.I):
            min_val = int(simple_range.group(1))
            max_val = int(simple_range.group(2))
            step = max(1, (max_val - min_val) // 10)
            return {'min': min_val, 'max': max_val, 'step': step, 'unit': ''}

        return None

    def _extract_inline_likert(self, block: str) -> Optional[Dict]:
        """Extract likert config from inline notation like '1 (Manual) -- 5 (Automated)'."""
        # Pattern: 1 (Label) -- 2 -- 3 (Label) -- 4 -- 5 (Label)
        likert_match = re.search(
            r'(\d)\s*\(([^)]+)\)\s*[-—]+\s*(?:\d\s*[-—]+\s*)*(\d)\s*(?:\(([^)]+)\))?',
            block
        )
        if likert_match:
            min_val = int(likert_match.group(1))
            min_label = likert_match.group(2).strip()
            max_val = int(likert_match.group(3))
            max_label = likert_match.group(4).strip() if likert_match.group(4) else ''
            return {
                'min': min_val, 'max': max_val, 'step': 1,
                'labels': {str(min_val): min_label, str(max_val): max_label} if max_label else {str(min_val): min_label}
            }

        # Simpler pattern: "1 to 5" or "1-5" with likert context
        if re.search(r'likert|scale|rate|maturity|score', block, re.I):
            range_match = re.search(r'(\d)\s*(?:to|-)\s*(\d)', block)
            if range_match:
                min_val = int(range_match.group(1))
                max_val = int(range_match.group(2))
                labels = {}
                # Try to find label context
                low_match = re.search(r'(?:' + str(min_val) + r')\s*[-:=]?\s*\(?([A-Za-z/ ]+)\)?', block)
                high_match = re.search(r'(?:' + str(max_val) + r')\s*[-:=]?\s*\(?([A-Za-z/ ]+)\)?', block)
                if low_match:
                    labels[str(min_val)] = low_match.group(1).strip()
                if high_match:
                    labels[str(max_val)] = high_match.group(1).strip()
                return {'min': min_val, 'max': max_val, 'step': 1, 'labels': labels}

        return None

    def _infer_slider_config(self, label: str, text: str) -> Dict:
        combined = (label + ' ' + text).lower()
        if any(w in combined for w in ['percentage', 'convenience fee', 'fee', 'tolerance']):
            if 'fee' in combined:
                return dict(self.slider_presets['fee'])
            return dict(self.slider_presets['percentage'])
        if any(w in combined for w in ['minutes', 'time per', 'hours']):
            return dict(self.slider_presets['minutes'])
        if any(w in combined for w in ['elo', 'rating']):
            return dict(self.slider_presets['elo'])
        if any(w in combined for w in ['budget', 'cost', 'dollar', 'price', 'carbon tax']):
            return dict(self.slider_presets['dollar'])
        if any(w in combined for w in ['sensitivity', 'aggressive', 'conservative']):
            return dict(self.slider_presets['sensitivity'])
        if any(w in combined for w in ['ratio', 'vs.', 'versus', 'vs ']):
            return dict(self.slider_presets['ratio'])
        return {'min': 0, 'max': 100, 'step': 1, 'unit': ''}

    def _infer_likert_config(self, label: str, text: str) -> Dict:
        combined = (label + ' ' + text).lower()
        if 'confidential' in combined or 'privacy' in combined:
            return {'min': 1, 'max': 5, 'step': 1,
                    'labels': {'1': 'Public/Group', '5': 'Highly Confidential'}}
        if 'maturity' in combined or 'mature' in combined:
            return {'min': 1, 'max': 5, 'step': 1,
                    'labels': {'1': 'Basic/Manual', '5': 'Fully Automated'}}
        return {'min': 1, 'max': 5, 'step': 1,
                'labels': {'1': 'Strongly Disagree', '5': 'Strongly Agree'}}

    # ═══════════════════════════════════════════════════════
    #  UTILITY HELPERS
    # ═══════════════════════════════════════════════════════

    def _split_label_desc(self, line: str) -> Tuple[str, str]:
        """Split 'Label: Description' or just use first meaningful words as label."""
        # Remove leading/trailing question marks and whitespace
        line = line.strip().rstrip('?').strip()

        # Try "Label: Description" split
        colon_match = re.match(r'^([^:?]{3,60}):\s+(.+)', line)
        if colon_match:
            return colon_match.group(1).strip(), colon_match.group(2).strip()

        # No colon — use first ~5 words as label
        words = line.split()
        if len(words) <= 5:
            return line, line
        label = ' '.join(words[:5])
        return label, line

    def _extract_label_from_sentence(self, sent: str) -> str:
        """Extract a short label from a sentence."""
        # Remove filler words and question marks
        cleaned = sent.strip().rstrip('?').strip()
        # If it has a colon, use the part before
        if ':' in cleaned:
            parts = cleaned.split(':', 1)
            label = parts[0].strip()
            if len(label) > 3 and len(label) < 60:
                return label
        # Use first 5 meaningful words
        words = cleaned.split()
        skip = {'so', 'uh', 'like', 'basically', 'also', 'and', 'the', 'a', 'an',
                'we', 'you', 'they', 'is', 'are', 'were', 'was', 'do', 'does',
                'for', 'on', 'in', 'to', 'of', 'with', "we're", "you're"}
        meaningful = [w for w in words if w.lower().strip(',') not in skip]
        label = ' '.join(meaningful[:5])
        return label if label else cleaned[:40]

    def _extract_field(self, body: str, field_name: str) -> Optional[str]:
        """Extract a field value from OBJ-style body."""
        # Try array extraction first (OPTS: [...])
        m2 = re.search(rf'{field_name}\s*:\s*\[([^\]]+)\]', body, re.I)
        if m2:
            return m2.group(1).strip()
        # Then try simple value
        m = re.search(rf'{field_name}\s*:\s*"([^"]+)"', body, re.I)
        if m:
            return m.group(1).strip()
        # Unquoted value
        m3 = re.search(rf'{field_name}\s*:\s*([^,\}}\]]+)', body, re.I)
        if m3:
            val = m3.group(1).strip().strip('"')
            if val:
                return val
        return None

    def _parse_inline_array(self, raw: str) -> List[str]:
        """Parse ["item1", "item2"] or item1, item2."""
        items = re.findall(r'"([^"]+)"', raw)
        if items:
            return items
        return [x.strip().strip('"\'') for x in raw.split(',') if x.strip()]

    def _apply_type_config(self, q_obj: Dict):
        """Apply type-specific configuration to a question object."""
        comp_type = q_obj['componentType']
        if comp_type == 'slider' and 'sliderConfig' not in q_obj:
            q_obj['sliderConfig'] = self._infer_slider_config(q_obj['label'], q_obj['description'])
        elif comp_type == 'likert' and 'sliderConfig' not in q_obj:
            q_obj['sliderConfig'] = self._infer_likert_config(q_obj['label'], q_obj['description'])
        elif comp_type == 'textarea':
            q_obj['minHeight'] = 120
        elif comp_type == 'tagify' and not q_obj.get('options'):
            q_obj['placeholder'] = f'Type and press Enter to add {q_obj["label"].lower()}...'

    def infer_icon(self, label: str) -> str:
        label_lower = label.lower()
        for keyword, icon in self.icon_mapping.items():
            if keyword in label_lower:
                return icon
        return 'HelpCircle'

    # ═══════════════════════════════════════════════════════
    #  MAIN PARSE
    # ═══════════════════════════════════════════════════════

    def parse(self, raw_text: str) -> Dict[str, Any]:
        text = self._preprocess(raw_text)
        sections_raw = self._extract_sections(text)

        sections = []
        global_q_counter = 0

        for sec in sections_raw:
            questions, global_q_counter = self._extract_questions_from_section(
                sec['content'], global_q_counter
            )

            if not questions:
                continue

            color_idx = (sec['phase_num'] - 1) % len(self.phase_colors)
            sections.append({
                'id': f'phase-{sec["phase_num"]}',
                'title': sec['title'],
                'description': sec['description'],
                'phase': sec['phase_num'],
                'color': self.phase_colors[color_idx],
                'questions': questions,
            })

        # If no sections produced questions, try parsing the whole text as flat
        if not sections:
            questions, _ = self._parse_numbered(text, 0)
            if not questions:
                questions, _ = self._parse_prose(text, 0)
            if not questions:
                questions, _ = self._parse_freeform_lines(text, 0)

            if questions:
                sections = [{
                    'id': 'phase-1',
                    'title': 'Questionnaire',
                    'description': '',
                    'phase': 1,
                    'color': 'blue',
                    'questions': questions,
                }]

        return {
            'clientName': 'Generated Canvas',
            'sections': sections,
            'metadata': {
                'generatedAt': 'auto',
                'parserVersion': '5.0',
                'stats': dict(self.stats),
            },
        }

    # ── Self-Learning ──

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
    import sys
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            text = f.read()
    else:
        text = """Phase 1: Conversion Funnel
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
    result = parse_questionnaire(text)
    print(json.dumps(result, indent=2))

"""
Parser v6.0 Tests
Tests for the block-based parser architecture handling 10+ text formats:
- Structured (Phase N: Title), Phase: Title (no number), Question: prefix
- Explicit type annotations (Type: slider, Component: radio-card)
- Options (multi-select): inline/bullet list
- Shorthand (Label: Type [options])
- Dev shorthand (Label? (Type: opts))
- Brainstorm (ALL_CAPS: content)
- Manifest (OBJ_N: {Q, TYPE, OPTS})
- Natural language hints (drop tags, rate 1-5, target window)
- Inline slider ([0: Label] -- [100: Label])
- Inline likert (1 (Manual) -- 5 (Automated))
- Tagify suggestions ([Suggestions: "a", "b"])
- Slash-separated options (a / b / c)
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# ═══════════════════════════════════════════════════════════════════════
# PHASE DETECTION TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestPhaseDetection:
    """Test parsing of Phase headers with and without numbers"""
    
    def test_phase_with_number_format(self):
        """Parser correctly detects 'Phase N: Title' format"""
        text = """Phase 1: Discovery
Context: Understanding the market.

1. What is your target market?

Phase 2: Strategy
Context: Building the plan.

2. What is your go-to-market strategy?

Phase 3: Execution
Context: Implementing the plan.

3. What are your key milestones?
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_PhaseNumber"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        sections = data["config"]["sections"]
        assert len(sections) == 3, f"Expected 3 sections, got {len(sections)}"
        assert sections[0]["title"] == "Discovery"
        assert sections[1]["title"] == "Strategy"
        assert sections[2]["title"] == "Execution"
        print("✓ Phase N: Title format correctly parsed into 3 sections")
    
    def test_phase_without_number_format(self):
        """Parser correctly detects 'Phase: Title' format (no number)"""
        text = """Phase: Vision
Context: Setting direction.

1. What is your company vision?

Phase: Mission
Context: Core purpose.

2. What is your core mission?
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_PhaseNoNumber"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        sections = data["config"]["sections"]
        assert len(sections) >= 2, f"Expected at least 2 sections, got {len(sections)}"
        assert sections[0]["title"] == "Vision"
        assert sections[1]["title"] == "Mission"
        print("✓ Phase: Title (no number) format correctly parsed")


# ═══════════════════════════════════════════════════════════════════════
# QUESTION PREFIX FORMAT TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestQuestionPrefixFormat:
    """Test 'Question:' prefix detection"""
    
    def test_question_prefix_format(self):
        """Parser detects 'Question: text' format"""
        text = """Phase 1: Test
Context: Testing.

Question: What is your primary goal?

Reasoning: Understanding goals.

Question: How will you measure success?

Reasoning: Metrics matter.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_QuestionPrefix"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        questions = data["config"]["sections"][0]["questions"]
        assert len(questions) >= 2, f"Expected at least 2 questions, got {len(questions)}"
        print(f"✓ Question: prefix format correctly extracted {len(questions)} questions")


# ═══════════════════════════════════════════════════════════════════════
# EXPLICIT TYPE ANNOTATION TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestExplicitTypeAnnotations:
    """Test explicit component type detection: Type: X, Component: X, Options (type):"""
    
    def test_type_annotation_slider(self):
        """Parser detects 'Type: slider' annotation"""
        text = """Phase 1: Test
1. Budget Allocation: What is your budget range?

Type: slider

Reasoning: Budget is important.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_TypeSlider"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "slider", f"Expected slider, got {q['componentType']}"
        print("✓ Type: slider annotation correctly detected")
    
    def test_component_annotation_radio_card(self):
        """Parser detects 'Component: radio-card' annotation"""
        text = """Phase 1: Test
1. Pricing Model: Which pricing tier fits?

Component: radio-card

Options:
- Basic
- Pro
- Enterprise

Reasoning: Pricing structure.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_ComponentRadio"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "radio-card", f"Expected radio-card, got {q['componentType']}"
        assert "options" in q
        assert len(q["options"]) == 3
        print("✓ Component: radio-card annotation correctly detected")
    
    def test_options_parenthesis_type_multiselect(self):
        """Parser detects 'Options (multi-select):' format"""
        text = """Phase 1: Test
1. Features: Which features do you need?

Options (multi-select):
- Dashboard
- Analytics
- API
- Mobile App

Reasoning: Feature prioritization.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_OptionsMulti"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "multi-select", f"Expected multi-select, got {q['componentType']}"
        assert "options" in q
        assert len(q["options"]) == 4
        print("✓ Options (multi-select): annotation correctly detected")
    
    def test_options_parenthesis_type_radio(self):
        """Parser detects 'Options (radio-card):' format"""
        text = """Phase 1: Test
1. Model: Choose your engagement model.

Options (radio-card):
- Staff Augmentation
- Fixed Price
- Managed Services

Reasoning: Engagement model.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_OptionsRadio"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "radio-card", f"Expected radio-card, got {q['componentType']}"
        assert "options" in q
        assert len(q["options"]) == 3
        print("✓ Options (radio-card): annotation correctly detected")
    
    def test_type_annotation_tagify(self):
        """Parser detects 'Type: tagify' annotation"""
        text = """Phase 1: Test
1. Tags: Enter relevant keywords.

Type: tagify

Suggestions: AI, ML, Data

Reasoning: Tagging for search.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_TypeTagify"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "tagify", f"Expected tagify, got {q['componentType']}"
        print("✓ Type: tagify annotation correctly detected")
    
    def test_type_annotation_likert(self):
        """Parser detects 'Type: likert' annotation"""
        text = """Phase 1: Test
1. Maturity: Rate your process maturity.

Type: likert

Reasoning: Maturity assessment.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_TypeLikert"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "likert", f"Expected likert, got {q['componentType']}"
        print("✓ Type: likert annotation correctly detected")
    
    def test_type_annotation_date_range(self):
        """Parser detects 'Type: date-range' annotation"""
        text = """Phase 1: Test
1. Timeline: Select your project timeline.

Type: date-range

Reasoning: Scheduling.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_TypeDateRange"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "date-range", f"Expected date-range, got {q['componentType']}"
        print("✓ Type: date-range annotation correctly detected")
    
    def test_type_annotation_dropdown(self):
        """Parser detects 'Type: dropdown' annotation with options"""
        text = """Phase 1: Test
1. Region: Select your target region.

Type: dropdown

Options:
- North America
- Europe
- Asia Pacific
- Latin America

Reasoning: Market focus.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_TypeDropdown"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "dropdown", f"Expected dropdown, got {q['componentType']}"
        assert "options" in q
        assert len(q["options"]) == 4
        print("✓ Type: dropdown annotation correctly detected")


# ═══════════════════════════════════════════════════════════════════════
# SHORTHAND FORMAT TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestShorthandFormat:
    """Test 'Label: Type [options]' shorthand format"""
    
    def test_shorthand_radio_card(self):
        """Parser detects 'Label: radio-card [A, B, C]' shorthand"""
        text = """Phase 1: Test
1. Priority: radio-card [Low, Medium, High, Critical]
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_ShorthandRadio"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "radio-card", f"Expected radio-card, got {q['componentType']}"
        print(f"✓ Shorthand radio-card format detected: {q['componentType']}")
    
    def test_shorthand_slider(self):
        """Parser detects 'Label: slider 0-100' shorthand"""
        text = """Phase 1: Test
1. Confidence: slider 0-100
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_ShorthandSlider"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "slider", f"Expected slider, got {q['componentType']}"
        print("✓ Shorthand slider format detected")
    
    def test_shorthand_tagify(self):
        """Parser detects 'Label: tagify' shorthand"""
        text = """Phase 1: Test
1. Keywords: tagify [AI, ML, Cloud]
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_ShorthandTagify"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "tagify", f"Expected tagify, got {q['componentType']}"
        print("✓ Shorthand tagify format detected")


# ═══════════════════════════════════════════════════════════════════════
# DEV SHORTHAND FORMAT TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestDevShorthandFormat:
    """Test 'Label? (Type: opts)' dev shorthand format"""
    
    def test_dev_shorthand_radio(self):
        """Parser detects 'Label? (Radio: A/B/C)' dev format"""
        text = """Phase 1: Test
1. What tier? (Radio: Basic/Pro/Enterprise)
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_DevShorthandRadio"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "radio-card", f"Expected radio-card, got {q['componentType']}"
        print("✓ Dev shorthand (Radio: ...) format detected")
    
    def test_dev_shorthand_multi(self):
        """Parser detects 'Label? (Multi: A/B/C)' dev format"""
        text = """Phase 1: Test
1. Which features? (Multi: API/SDK/Webhooks)
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_DevShorthandMulti"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "multi-select", f"Expected multi-select, got {q['componentType']}"
        print("✓ Dev shorthand (Multi: ...) format detected")


# ═══════════════════════════════════════════════════════════════════════
# BRAINSTORM FORMAT TESTS (ALL_CAPS)
# ═══════════════════════════════════════════════════════════════════════

class TestBrainstormFormat:
    """Test 'ALL_CAPS: content' brainstorm format"""
    
    def test_brainstorm_all_caps_format(self):
        """Parser detects 'VISION: What is...' brainstorm format"""
        text = """Phase 1: Brainstorm

VISION: What is your long-term vision?

MISSION: Define your core mission statement.

STRATEGY: Outline your strategic approach.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Brainstorm"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        questions = data["config"]["sections"][0]["questions"]
        assert len(questions) >= 3, f"Expected at least 3 questions, got {len(questions)}"
        print(f"✓ ALL_CAPS brainstorm format detected: {len(questions)} questions")


# ═══════════════════════════════════════════════════════════════════════
# MANIFEST FORMAT TESTS (OBJ_N)
# ═══════════════════════════════════════════════════════════════════════

class TestManifestFormat:
    """Test 'OBJ_N: {Q, TYPE, OPTS}' manifest format"""
    
    def test_manifest_format_all_types(self):
        """Parser correctly extracts OBJ manifest with all 7 component types"""
        text = """
OBJ_1: {Q: "What is your vision?", TYPE: "textarea"}
OBJ_2: {Q: "Choose priority", TYPE: "radio-card", OPTS: ["Low", "Medium", "High"]}
OBJ_3: {Q: "Select features", TYPE: "multi-select", OPTS: ["API", "SDK", "Webhooks"]}
OBJ_4: {Q: "Add tags", TYPE: "tagify", OPTS: ["AI", "ML"]}
OBJ_5: {Q: "Rate budget", TYPE: "slider", MIN: 0, MAX: 100}
OBJ_6: {Q: "Rate maturity", TYPE: "likert", RANGE: "1-5"}
OBJ_7: {Q: "Select timeline", TYPE: "date-range"}
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Manifest"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        questions = data["config"]["sections"][0]["questions"]
        assert len(questions) == 7, f"Expected 7 questions, got {len(questions)}"
        
        # Verify all 7 types
        types = [q["componentType"] for q in questions]
        assert "textarea" in types
        assert "radio-card" in types
        assert "multi-select" in types
        assert "tagify" in types
        assert "slider" in types
        assert "likert" in types
        assert "date-range" in types
        
        print(f"✓ OBJ manifest format: all 7 component types detected - {types}")


# ═══════════════════════════════════════════════════════════════════════
# NATURAL LANGUAGE HINT TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestNaturalLanguageHints:
    """Test natural language cues for component type detection"""
    
    def test_nl_hint_tagify_drop_tags(self):
        """Parser detects tagify from 'drop some tags' hint"""
        text = """Phase 1: Test
1. Keywords: Drop some tags for your focus areas.

Reasoning: Tagging helps categorize.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_NLTagify"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "tagify", f"Expected tagify, got {q['componentType']}"
        print("✓ NL hint 'drop some tags' detected tagify")
    
    def test_nl_hint_likert_rate_1_5(self):
        """Parser detects likert from 'rate from 1 to 5' hint"""
        text = """Phase 1: Test
1. Maturity: Rate from 1 to 5 your process maturity.

Reasoning: Maturity assessment.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_NLLikert"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "likert", f"Expected likert, got {q['componentType']}"
        print("✓ NL hint 'rate from 1 to 5' detected likert")
    
    def test_nl_hint_date_range_target_window(self):
        """Parser detects date-range from 'target window' hint"""
        text = """Phase 1: Test
1. Timeline: Define your target window for delivery.

Reasoning: Scheduling.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_NLDateRange"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "date-range", f"Expected date-range, got {q['componentType']}"
        print("✓ NL hint 'target window' detected date-range")
    
    def test_nl_hint_slider_scale_of_0(self):
        """Parser detects slider from 'on a scale of 0' hint"""
        text = """Phase 1: Test
1. Integration Depth: On a scale of 0 to 100, how deep is the integration?

Reasoning: Integration depth matters.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_NLSlider"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "slider", f"Expected slider, got {q['componentType']}"
        print("✓ NL hint 'scale of 0' detected slider")
    
    def test_nl_hint_multiselect_check_all(self):
        """Parser detects multi-select from 'check all that apply' hint"""
        text = """Phase 1: Test
1. Features: Check all that apply.

Options:
- API
- SDK
- Webhooks
- Mobile

Reasoning: Feature selection.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_NLMultiSelect"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "multi-select", f"Expected multi-select, got {q['componentType']}"
        print("✓ NL hint 'check all that apply' detected multi-select")


# ═══════════════════════════════════════════════════════════════════════
# INLINE SLIDER CONFIG TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestInlineSliderConfig:
    """Test inline slider configuration extraction"""
    
    def test_inline_slider_bracket_range(self):
        """Parser extracts '[0: Label] -- [100: Label]' slider config"""
        text = """Phase 1: Test
1. Integration Level: [0: No Integration] -- [50: Partial] -- [100: Full Custom]

Reasoning: Integration depth.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_InlineSlider"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "slider", f"Expected slider, got {q['componentType']}"
        assert "sliderConfig" in q
        cfg = q["sliderConfig"]
        assert cfg["min"] == 0
        assert cfg["max"] == 100
        assert "labels" in cfg
        print(f"✓ Inline slider config extracted: {cfg}")


# ═══════════════════════════════════════════════════════════════════════
# INLINE LIKERT CONFIG TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestInlineLikertConfig:
    """Test inline likert configuration extraction"""
    
    def test_inline_likert_labels(self):
        """Parser extracts '1 (Manual) -- 5 (Automated)' likert config"""
        text = """Phase 1: Test
1. Automation Level: Rate your automation level.

Scale: 1 (Manual) -- 5 (Automated)

Reasoning: Automation assessment.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_InlineLikert"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "likert", f"Expected likert, got {q['componentType']}"
        print(f"✓ Inline likert detected with config: {q.get('sliderConfig', {})}")


# ═══════════════════════════════════════════════════════════════════════
# TAGIFY SUGGESTIONS TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestTagifySuggestions:
    """Test tagify suggestion extraction"""
    
    def test_tagify_suggestions_bracket_format(self):
        """Parser extracts '[Suggestions: "a", "b", "c"]' for tagify"""
        text = """Phase 1: Test
1. Keywords: Add relevant keywords.

Type: tagify

[Suggestions: "AI", "Machine Learning", "Cloud", "DevOps"]

Reasoning: Keyword tagging.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_TagifySuggestions"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "tagify", f"Expected tagify, got {q['componentType']}"
        assert "options" in q
        assert len(q["options"]) >= 3, f"Expected at least 3 suggestions, got {q['options']}"
        print(f"✓ Tagify suggestions extracted: {q['options']}")


# ═══════════════════════════════════════════════════════════════════════
# OPTIONS EXTRACTION TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestOptionsExtraction:
    """Test various option extraction formats"""
    
    def test_options_bullet_list(self):
        """Parser extracts options from bullet list"""
        text = """Phase 1: Test
1. Priority: Choose your priority.

Options:
- Low
- Medium
- High
- Critical

Reasoning: Priority selection.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_OptionsBullet"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert "options" in q
        assert len(q["options"]) == 4
        assert "Low" in q["options"]
        assert "High" in q["options"]
        print(f"✓ Bullet list options extracted: {q['options']}")
    
    def test_options_comma_separated_inline(self):
        """Parser extracts comma-separated options on same line as Options:"""
        text = """Phase 1: Test
1. Region: Select region.

Options: North America, Europe, Asia Pacific, LATAM.

Reasoning: Regional focus.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_OptionsComma"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert "options" in q
        assert len(q["options"]) >= 3, f"Expected at least 3 options, got {q['options']}"
        print(f"✓ Comma-separated options extracted: {q['options']}")
    
    def test_options_slash_separated_parentheses(self):
        """Parser extracts slash-separated options (a / b / c)"""
        text = """Phase 1: Test
1. Model: Choose model (Staff Aug / Fixed Price / Managed Services).

Reasoning: Engagement model.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_OptionsSlash"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert "options" in q
        assert len(q["options"]) >= 2, f"Expected at least 2 options, got {q['options']}"
        print(f"✓ Slash-separated options extracted: {q['options']}")


# ═══════════════════════════════════════════════════════════════════════
# STRUCTURED 7-PHASE TEXT TEST
# ═══════════════════════════════════════════════════════════════════════

class TestStructured7PhaseText:
    """Test comprehensive 7-phase structured text with all component types"""
    
    def test_7_phase_all_component_types(self):
        """Parse structured text with 7 phases, each with a different component type"""
        text = """Phase 1: Vision
Context: Understanding vision.

1. Company Vision: What is your long-term vision?

Reasoning: Vision drives strategy.

Phase 2: Features
Context: Feature selection.

2. Key Features: Check all that apply.

Options (multi-select):
- API Integration
- Analytics Dashboard
- Mobile App
- AI/ML Features

Reasoning: Feature prioritization.

Phase 3: Tagging
Context: Categorization.

3. Keywords: Drop some tags for your focus areas.

Reasoning: Tag-based organization.

Phase 4: Budget
Context: Financial planning.

4. Budget: [0: Minimal] -- [50: Moderate] -- [100: Unlimited]

Type: slider

Reasoning: Budget allocation.

Phase 5: Maturity
Context: Process assessment.

5. Maturity Level: Rate from 1 to 5.

Type: likert

Reasoning: Maturity tracking.

Phase 6: Timeline
Context: Scheduling.

6. Project Timeline: Select your target window.

Type: date-range

Reasoning: Timeline planning.

Phase 7: Engagement
Context: Partnership model.

7. Engagement Model: Select from dropdown.

Type: dropdown

Options:
- Staff Augmentation
- Fixed Price
- Managed Services
- Hybrid Model

Reasoning: Engagement structure.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_7PhaseAllTypes"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        sections = data["config"]["sections"]
        assert len(sections) == 7, f"Expected 7 sections, got {len(sections)}"
        
        # Collect all questions across sections
        all_questions = []
        for section in sections:
            all_questions.extend(section["questions"])
        
        types = [q["componentType"] for q in all_questions]
        print(f"Component types found: {types}")
        
        # Verify we have multiple types (at least 4 different)
        unique_types = set(types)
        assert len(unique_types) >= 4, f"Expected at least 4 unique types, got {unique_types}"
        
        print(f"✓ 7-phase structured text: {len(all_questions)} questions, types: {unique_types}")


# ═══════════════════════════════════════════════════════════════════════
# DEPLOY AND VERIFY TESTS
# ═══════════════════════════════════════════════════════════════════════

class TestDeployParsedConfig:
    """Test deploying parsed config creates accessible canvas"""
    
    def test_deploy_parsed_canvas(self):
        """Parse, deploy, and verify canvas is accessible"""
        text = """Phase 1: Quick Test
Context: Testing deploy.

1. Test Question: What is your answer?

Type: textarea

Reasoning: Simple test.
"""
        # Parse
        parse_response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Deploy_Canvas"
        })
        assert parse_response.status_code == 200
        config = parse_response.json()["config"]
        
        # Deploy
        deploy_response = requests.post(f"{BASE_URL}/api/canvas/deploy", json=config)
        assert deploy_response.status_code == 200
        assert deploy_response.json()["success"] == True
        canvas_id = deploy_response.json()["canvas_id"]
        
        try:
            # Verify canvas is accessible
            get_response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
            assert get_response.status_code == 200
            data = get_response.json()
            assert data["client_name"] == "TEST_Deploy_Canvas"
            assert data["question_count"] >= 1
            print(f"✓ Parsed canvas deployed and accessible: {canvas_id}")
        finally:
            # Cleanup
            requests.delete(f"{BASE_URL}/api/canvases/{canvas_id}")
            print("✓ Test canvas cleaned up")


# ═══════════════════════════════════════════════════════════════════════
# EXISTING CANVASES VERIFICATION
# ═══════════════════════════════════════════════════════════════════════

class TestExistingCanvasesAccessible:
    """Verify all 5 pre-loaded canvases are still accessible"""
    
    def test_all_5_canvases_accessible(self):
        """All 5 existing canvases return 200 with correct structure"""
        canvas_ids = [
            "5b615e65-a2c8-406e-bf74-1ed92ffe9958",  # Inditech
            "960b1145-c272-45ca-b71e-61060aec02e6",  # DesiTicketWala
            "6e592e45-1475-4dbf-9bef-4cfec537d990",  # Wellness
            "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15",  # Seabridge
            "0e9abad4-556e-4b43-a973-fdfaa2ffff5d",  # ChessGuru
        ]
        
        for canvas_id in canvas_ids:
            response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
            assert response.status_code == 200, f"Canvas {canvas_id} not accessible"
            data = response.json()
            assert "id" in data
            assert "client_name" in data
            assert "config" in data
            assert data["question_count"] >= 1
            assert data["section_count"] >= 1
            print(f"✓ Canvas accessible: {data['client_name']}")


# ═══════════════════════════════════════════════════════════════════════
# CANVASES LIST ENDPOINT TEST
# ═══════════════════════════════════════════════════════════════════════

class TestCanvasesListEndpoint:
    """Test GET /api/canvases returns proper stats"""
    
    def test_canvases_list_has_stats(self):
        """GET /api/canvases returns question_count and section_count"""
        response = requests.get(f"{BASE_URL}/api/canvases")
        assert response.status_code == 200
        canvases = response.json()
        assert isinstance(canvases, list)
        assert len(canvases) >= 5, f"Expected at least 5 canvases, got {len(canvases)}"
        
        for canvas in canvases[:5]:
            assert "question_count" in canvas
            assert "section_count" in canvas
            assert canvas["question_count"] >= 1
            assert canvas["section_count"] >= 1
        
        print(f"✓ GET /api/canvases returns {len(canvases)} canvases with stats")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
